#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BBOT TUI - Управление процессами
Асинхронный запуск и обработка потоков stdout/stderr
"""

import asyncio
from datetime import datetime


class ProcessManager:
    """Менеджер процессов BBOT"""
    
    def __init__(self, app):
        self.app = app
        self.process = None
    
    async def run_scan(self, cmd: str):
        """Асинхронный запуск BBOT"""
        terminal = self.app.query_one("#terminal")
        
        try:
            # Формируем правильную команду для WSL
            # Убираем 'bbot' из команды так как добавляем его отдельно
            cmd_fixed = cmd.replace('bbot ', '').replace('bbot', '')
            
            # Удаляем нерабочие флаги
            cmd_fixed = cmd_fixed.replace('--random-agent', '').replace('--cf-bypass', '').replace('--stealth', '')
            
            # Убираем лишние пробелы
            cmd_fixed = ' '.join(cmd_fixed.split())
            
            # Формируем финальную команду для WSL
            # Для теста используем простую команду с базовыми модулями
            if '-m' not in cmd_fixed:
                cmd_fixed += " -m httpx"
            
            # Заменяем путь к файлу целей для WSL
            if 'targets.txt' in cmd_fixed and '/mnt/c/' not in cmd_fixed:
                cmd_fixed = cmd_fixed.replace('targets.txt', '/mnt/c/Users/ihor/Desktop/bott/bbot_gui_restored/botnew/targets.txt')
            
            # Проверяем нет ли уже -json в команде
            if '-json' not in cmd_fixed:
                cmd_with_json = f"wsl ~/bbot-env/bin/bbot {cmd_fixed} -json -o /mnt/c/Users/ihor/Desktop/bott/bbot_gui_restored/botnew/bbot_scan_results.json"
            else:
                cmd_with_json = f"wsl ~/bbot-env/bin/bbot {cmd_fixed} -o /mnt/c/Users/ihor/Desktop/bott/bbot_gui_restored/botnew/bbot_scan_results.json"
            
            # Показываем команду в терминале и сохраняем в лог
            terminal.write(f"[yellow]WSL команда:[/] {cmd_with_json}")
            terminal.write("[dim]Используется WSL для обхода проблем с Windows-совместимостью[/]")
            
            # Сохраняем команду в файл лога
            with open('bbot_run.log', 'a', encoding='utf-8') as f:
                f.write(f"\n=== Сканирование {datetime.now()} ===\n")
                f.write(f"Команда: {cmd_with_json}\n")
            
            # Запускаем процесс
            self.process = await asyncio.create_subprocess_shell(
                cmd_with_json,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            
            msg = "[green]Сканирование запущено...[/]"
            terminal.write(msg)
            self.app.terminal_log.append(msg)
            
            # Запускаем чтение stdout и stderr параллельно
            stdout_task = asyncio.create_task(self._read_stream(self.process.stdout, terminal, 'OUTPUT'))
            stderr_task = asyncio.create_task(self._read_stream(self.process.stderr, terminal, 'ERROR'))
            
            # Ждем завершения обоих потоков
            await asyncio.gather(stdout_task, stderr_task)
            
            # Ожидаем завершения процесса
            await self.process.wait()
            
            exit_code = self.process.returncode
            if exit_code == 0:
                msg = f"[bold green]Сканирование завершено успешно! Код: {exit_code}[/]"
            else:
                msg = f"[bold red]Сканирование завершено с ошибкой! Код: {exit_code}[/]"
            
            terminal.write(msg)
            self.app.terminal_log.append(msg)
            
        except Exception as e:
            msg = f"[bold red]Ошибка сканирования: {e}[/]"
            terminal.write(msg)
            self.app.terminal_log.append(msg)
        finally:
            # Включаем кнопку запуска
            try:
                run_btn = self.app.query_one("#run_btn")
                run_btn.disabled = False
            except:
                pass
            
            if self.app.progress_bar:
                self.app.progress_bar.visible = False
            self.process = None
            
            # Загружаем результаты
            await self.app.load_latest_scan_results()
    
    async def _read_stream(self, stream, terminal, stream_type: str):
        """Чтение потока вывода"""
        while True:
            line = await stream.readline()
            if not line:
                break
            
            line_str = line.decode('utf-8', errors='replace').strip()
            if line_str:
                if stream_type == 'OUTPUT':
                    terminal.write(f"[dim]{line_str}[/]")
                    self.app.terminal_log.append(f"[dim]{line_str}[/]")
                    self._extract_targets(line_str)
                    self._add_result('OUTPUT', line_str)
                    
                    # Обновляем UI каждые 10 строк
                    if len(self.app.scan_results) % 10 == 0:
                        self.app.update_results_display()
                else:
                    terminal.write(f"[bold red]{line_str}[/]")
                    self.app.terminal_log.append(f"[bold red]{line_str}[/]")
                    self._add_result('ERROR', line_str)
                
                # Даем UI обновиться
                await asyncio.sleep(0)
    
    def _extract_targets(self, line: str):
        """Извлечение целей из вывода"""
        # Простая логика - можно расширить
        if "DNS_NAME" in line or "org" in line or "com" in line:
            self.app.live_targets.add(line.strip())
    
    def _add_result(self, result_type: str, data: str):
        """Добавление результата с ограничением лога"""
        self.app.scan_results.append({
            'type': result_type,
            'data': data,
            'timestamp': datetime.now().isoformat()
        })
        
        # Ограничение размера лога
        max_lines = 5000  # Из const.py
        if len(self.app.scan_results) > max_lines:
            self.app.scan_results = self.app.scan_results[-max_lines:]
    
    async def stop(self):
        """Остановка процесса"""
        if self.process and self.process.returncode is None:
            self.process.terminate()
            await self.process.wait()
