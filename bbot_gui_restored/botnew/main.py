#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BBOT TUI - Main Entry Point
Объединяет все модули: const, logic, process_manager, ui_components
"""

import asyncio
import os
import json
from datetime import datetime

from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Button, Input, Checkbox, Label, TextArea, RichLog, ProgressBar
from textual.containers import Vertical, Horizontal, VerticalScroll
from textual.widgets import TabbedContent, TabPane
from textual.binding import Binding

# Импорт модулей
from const import (
    ALL_MODULES, ALL_PRESETS, ALL_FLAGS, 
    CRYPTO_HUNT_MODULES, CRYPTO_MACROS,
    ASSET_RECON_MODULES, MAX_LOG_LINES
)
from logic import MacroManager, build_command
from process_manager import ProcessManager
from ui_components import CSS


class BBOTNew(App):
    CSS = CSS
    TITLE = "BBOT TUI - Новый интерфейс"

    BINDINGS = [
        ("q", "quit", "Выход"),
        ("f1", "show_targets", "Цели"),
        ("f2", "show_modules", "Модули"),
        ("f3", "show_flags", "Флаги"),
        ("f4", "show_deps", "Deps"),
        ("f5", "show_api", "API"),
        ("f6", "show_output", "Вывод"),
        ("f7", "show_bypass", "Обход"),
        ("f8", "show_assets", "Активы"),
        ("f9", "show_results", "Результаты"),
        ("f10", "run_scan", "Запуск"),
        ("ctrl+c", "emergency_stop", "Стоп"),
        ("a", "toggle_add_only_mode", "Только добавление"),
    ]

    def __init__(self):
        super().__init__()
        self.scan_results = []
        self.live_targets = set()
        self.process = None
        self.scan_start_time = None
        self.terminal_log = []
        self.progress_bar = None
        
        # Менеджеры
        self.macro_manager = MacroManager(self)
        self.process_manager = ProcessManager(self)
        
        # Режим "только добавление"
        self.add_only_mode = False
        self.initial_module_states = {}
        self.initial_flag_states = {}
        self.initial_preset_states = {}

    def compose(self) -> ComposeResult:
        yield Header()
        
        with TabbedContent(initial="targets", id="main_tabs"):
            # Вкладка целей
            with TabPane("🎯 ЦЕЛИ", id="targets"):
                yield Label("ЦЕЛИ СКАНИРОВАНИЯ", classes="page-title")
                yield Label("Ручной ввод (по одной на строку):")
                yield TextArea(id="targets_area")
                yield Label("Файл с целями:")
                yield Input(placeholder="targets.txt", id="targets_file")
                yield Label("Проверка файла:", id="file_status")
                yield Label("", id="file_check_result")
                yield Label("Whitelist (-w):")
                yield Input(placeholder="whitelist.txt", id="whitelist")
                yield Label("Blacklist (-b):")
                yield Input(placeholder="blacklist.txt", id="blacklist")
                yield Label("Имя скана (-n):")
                yield Input(placeholder="my_scan", id="scan_name")
                yield Checkbox("Строгий скоуп (--strict-scope)", id="strict_scope")
                yield Checkbox("Разрешить deadly (--allow-deadly)", id="allow_deadly")
                yield Checkbox("Принудительный запуск (--force)", id="force")
                yield Checkbox("Пропустить подтверждения (-y)", id="yes")
                yield Checkbox("Быстрый режим (--fast-mode)", id="fast_mode")
                yield Checkbox("Тестовый запуск (--dry-run)", id="dry_run")
                
            # Вкладка модулей
            with TabPane("🔧 МОДУЛИ", id="modules"):
                yield Label("ВЫБОР МОДУЛЕЙ", classes="page-title")
                yield Checkbox("🔒 Режим 'только добавление'", id="add_only_mode")
                yield Label("[yellow]Можно только добавлять модули, но нельзя отключить выбранные[/]")
                with Horizontal():
                    with VerticalScroll():
                        yield Label("Пресеты:", classes="section-title")
                        for preset in ALL_PRESETS:
                            yield Checkbox(preset, id=f"preset_{preset}")
                        
                        yield Label("Активные модули (A-L):", classes="section-title")
                        for mod in ALL_MODULES[:48]:
                            yield Checkbox(mod, id=f"mod_{mod}")
                        
                        yield Label("Исключенные модули (A-L):", classes="section-title")
                        for mod in ALL_MODULES[:48]:
                            yield Checkbox(mod, id=f"exclude_mod_{mod}")
                    
                    with VerticalScroll():
                        yield Label("Активные модули (M-Z):", classes="section-title")
                        for mod in ALL_MODULES[48:]:
                            yield Checkbox(mod, id=f"mod_{mod}")
                        
                        yield Label("Исключенные модули (M-Z):", classes="section-title")
                        for mod in ALL_MODULES[48:]:
                            yield Checkbox(mod, id=f"exclude_mod_{mod}")
            
            # Вкладка флагов
            with TabPane("🚩 ФЛАГИ", id="flags"):
                yield Label("УПРАВЛЕНИЕ ФЛАГАМИ", classes="page-title")
                with Horizontal():
                    with VerticalScroll():
                        yield Label("Активные флаги:", classes="section-title")
                        for flag in ALL_FLAGS[:11]:
                            yield Checkbox(flag, id=f"flag_{flag}")
                            
                        yield Label("Требуемые флаги (-rf):", classes="section-title")
                        for flag in ALL_FLAGS[:11]:
                            yield Checkbox(flag, id=f"require_flag_{flag}")
                            
                        yield Label("Исключенные флаги (-ef):", classes="section-title")
                        for flag in ALL_FLAGS[:11]:
                            yield Checkbox(flag, id=f"exclude_flag_{flag}")
                    
                    with VerticalScroll():
                        yield Label("Активные флаги:", classes="section-title")
                        for flag in ALL_FLAGS[11:]:
                            yield Checkbox(flag, id=f"flag_{flag}")
                            
                        yield Label("Требуемые флаги (-rf):", classes="section-title")
                        for flag in ALL_FLAGS[11:]:
                            yield Checkbox(flag, id=f"require_flag_{flag}")
                            
                        yield Label("Исключенные флаги (-ef):", classes="section-title")
                        for flag in ALL_FLAGS[11:]:
                            yield Checkbox(flag, id=f"exclude_flag_{flag}")
            
            # Вкладка DEPS
            with TabPane("⚙️ DEPS", id="deps"):
                yield Label("ЗАВИСИМОСТИ И СКОРОСТЬ", classes="page-title")
                with VerticalScroll():
                    yield Label("ЗАВИСИМОСТИ:", classes="section-title")
                    yield Checkbox("Не устанавливать зависимости (--no-deps)", id="no_deps")
                    yield Checkbox("Принудительно установить зависимости (--force-deps)", id="force_deps")
                    yield Checkbox("Установить все зависимости (--install-all-deps)", id="install_all_deps")
                    yield Checkbox("Повторить установку зависимостей (--retry-deps)", id="retry_deps")
                    yield Checkbox("Игнорировать ошибки зависимостей (--ignore-failed-deps)", id="ignore_failed_deps")
                    yield Button("УСТАНОВИТЬ DEPS", id="install_deps_btn")
                    
                    yield Label("ГЛУБИНА И СКОРОСТЬ:", classes="section-title")
                    yield Label("Глубина сканирования:")
                    yield Input(placeholder="3", id="scan_depth")
                    yield Label("Максимальная глубина:")
                    yield Input(placeholder="5", id="max_depth")
                    yield Checkbox("Рекурсивное сканирование (--recursive)", id="recursive")
            
            # Вкладка API
            with TabPane("🔐 API", id="api"):
                yield Label("API КЛЮЧИ", classes="page-title")
                with VerticalScroll():
                    yield Input(placeholder="Shodan API Key", id="shodan_api")
                    yield Input(placeholder="VirusTotal API Key", id="virustotal_api")
                    yield Input(placeholder="Hunter.io API Key", id="hunter_api")
            
            # Вкладка вывода
            with TabPane("📤 ВЫВОД", id="output_tab"):
                yield Label("НАСТРОЙКИ ВЫВОДА", classes="page-title")
                with VerticalScroll():
                    yield Label("Папка результатов:")
                    yield Input(placeholder="./bbot_results", id="output")
                    yield Checkbox("JSON вывод (-json)", id="json")
                    yield Checkbox("Только результаты (-silent)", id="silent")
                    yield Checkbox("Подробный (-v)", id="verbose")
                    yield Checkbox("Отладка (-d)", id="debug")
            
            # Вкладка обхода
            with TabPane("🛡️ ОБХОД", id="bypass"):
                yield Label("ОБХОД БЛОКИРОВОК", classes="page-title")
                with VerticalScroll():
                    yield Checkbox("Использовать Tor (--tor)", id="tor")
                    yield Checkbox("Случайный User-Agent (--random-agent)", id="random_agent")
                    yield Checkbox("Обход Cloudflare (--cf-bypass)", id="cf_bypass")
                    yield Checkbox("Stealth режим (--stealth)", id="stealth")
                    yield Label("SOCKS5 прокси:")
                    yield Input(placeholder="socks5://127.0.0.1:1080", id="socks_proxy")
                    yield Label("HTTP прокси:")
                    yield Input(placeholder="http://127.0.0.1:8080", id="proxy")
            
            # Вкладка активов
            with TabPane("🔓 ЗАБРОШЕННЫЕ АКТИВЫ", id="assets"):
                yield Label("ПОИСК ЗАБРОШЕННЫХ АКТИВОВ", classes="page-title")
                with VerticalScroll():
                    yield Button("ОБЛАЧНЫЕ ХРАНИЛИЩА", id="enable_cloud_storages")
                    yield Button("ПОИСК УТЕЧЕК", id="enable_code_leaks")
                    yield Button("FULL ASSET RECON", id="enable_all_assets")
                    yield Button("СБРОСИТЬ", id="reset_assets")
            
            # Вкладка Crypto-Hunt
            with TabPane("💰 CRYPTO-HUNT", id="crypto_hunt"):
                yield Label("МАКРОСЫ ПОИСКА КРИПТОАКТИВОВ", classes="page-title")
                with VerticalScroll():
                    yield Label("МАКРОСЫ:", classes="section-title")
                    yield Button("DEEP BLOCKCHAIN", id="macro_deep_blockchain")
                    yield Button("CLOUD LEAK FINDER", id="macro_cloud_leak")
                    yield Button("ANTI-FRAUD STEALTH", id="macro_anti_fraud")
                    yield Button("API KEYS", id="macro_api_keys")
                    yield Button("ЗАПУСТИТЬ ВСЕ", id="start_crypto_hunt")
                    yield Button("СБРОСИТЬ", id="reset_crypto_hunt")
            
            # Вкладка результатов
            with TabPane("📊 РЕЗУЛЬТАТЫ", id="results"):
                yield Label("РЕЗУЛЬТАТЫ СКАНИРОВАНИЯ", classes="page-title")
                yield Label("Найдено целей: 0", id="targets_count")
                yield Label("Всего результатов: 0", id="results_count")
                yield ProgressBar(total=100, id="progress_bar", show_eta=True)
                yield TextArea(id="results_output", language="text")
        
        # Верхние кнопки
        with Horizontal():
            yield Label("START", id="run_btn", classes="action-button")
            yield Label("STOP", id="stop_btn", classes="action-button")
            yield Label("CLEAR", id="clear_btn", classes="action-button")
            yield Label("HELP", id="help_btn", classes="action-button")
        
        # Нижние кнопки
        with Horizontal():
            yield Label("COPY", id="copy_btn", classes="action-button")
            yield Label("EXPORT JSON", id="export_json", classes="action-button")
            yield Label("SAVE LOG", id="save_log", classes="action-button")
            yield Label("REFRESH", id="refresh_results", classes="action-button")
        
        yield RichLog(id="terminal")
        yield Footer()

    def on_mount(self):
        terminal = self.query_one("#terminal")
        terminal.write("[bold green]BBOT TUI запущен![/]")
        terminal.write("[dim]F1-цели | F2-модули | F3-флаги | F8-активы | F9-результаты | F10-запуск[/]")
        
        # Убеждаемся что кнопка ЗАПУСК активна
        try:
            run_btn = self.query_one("#run_btn")
            run_btn.disabled = False
        except:
            pass
        self.terminal_log.append("[bold green]BBOT TUI запущен![/]")
        self.save_initial_states()

    def save_initial_states(self):
        """Сохранение начального состояния чекбоксов"""
        for preset in ALL_PRESETS:
            try:
                checkbox = self.query_one(f"#preset_{preset}")
                self.initial_preset_states[preset] = checkbox.value
            except:
                pass
        
        for mod in ALL_MODULES:
            try:
                checkbox = self.query_one(f"#mod_{mod}")
                self.initial_module_states[f"mod_{mod}"] = checkbox.value
            except:
                pass
        
        for flag in ALL_FLAGS:
            try:
                checkbox = self.query_one(f"#flag_{flag}")
                self.initial_flag_states[f"flag_{flag}"] = checkbox.value
            except:
                pass

    # Навигация
    def action_show_targets(self):
        self.query_one("#main_tabs").active = "targets"

    def action_show_modules(self):
        self.query_one("#main_tabs").active = "modules"

    def action_show_flags(self):
        self.query_one("#main_tabs").active = "flags"

    def action_show_assets(self):
        self.query_one("#main_tabs").active = "assets"

    def action_show_results(self):
        self.query_one("#main_tabs").active = "results"
        self.update_results_display()

    def action_show_bypass(self):
        self.query_one("#main_tabs").active = "bypass"

    def action_toggle_add_only_mode(self):
        """Переключение режима 'только добавление'"""
        try:
            checkbox = self.query_one("#add_only_mode")
            checkbox.value = not checkbox.value
            self.add_only_mode = checkbox.value
            terminal = self.query_one("#terminal")
            if self.add_only_mode:
                terminal.write("[bold yellow]🔒 Режим 'только добавление' ВКЛЮЧЕН[/]")
            else:
                terminal.write("[bold green]🔓 Режим 'только добавление' ВЫКЛЮЧЕН[/]")
        except Exception as e:
            terminal = self.query_one("#terminal")
            terminal.write(f"[red]Ошибка: {e}[/]")

    def on_checkbox_changed(self, event: Checkbox.Changed):
        """Обработчик изменения чекбокса"""
        checkbox_id = event.checkbox.id
        
        # Режим "только добавление"
        if self.add_only_mode and checkbox_id:
            is_module = checkbox_id.startswith("mod_")
            is_flag = checkbox_id.startswith("flag_")
            is_preset = checkbox_id.startswith("preset_")
            
            if is_module or is_flag or is_preset:
                if is_module:
                    initial = self.initial_module_states.get(checkbox_id, False)
                elif is_flag:
                    initial = self.initial_flag_states.get(checkbox_id, False)
                else:
                    preset = checkbox_id.replace("preset_", "")
                    initial = self.initial_preset_states.get(preset, False)
                
                if initial and not event.checkbox.value:
                    event.checkbox.value = True
                    terminal = self.query_one("#terminal")
                    terminal.write(f"[yellow]Нельзя отключить '{checkbox_id}'![/]")
        
        # Обновление режима add_only_mode
        if checkbox_id == "add_only_mode":
            self.add_only_mode = event.checkbox.value

    def on_click(self, event):
        """Обработчик кликов"""
        if hasattr(event, 'widget') and event.widget.id:
            widget_id = event.widget.id
            terminal = self.query_one("#terminal")
            
            if widget_id == "run_btn":
                self.action_run_scan()
            elif widget_id == "stop_btn":
                self.action_stop_scan()
            elif widget_id == "clear_btn":
                self.terminal_log.clear()
                terminal.clear()
                terminal.write("[bold green]Терминал очищен[/]")
            elif widget_id == "help_btn":
                self.show_help()
            elif widget_id == "copy_btn":
                self.export_json()
            elif widget_id == "export_json":
                self.export_json()
            elif widget_id == "save_log":
                self.save_log_to_file()
            elif widget_id == "refresh_results":
                self.update_results_display()

    def on_button_pressed(self, event: Button.Pressed):
        """Обработчик кнопок"""
        button_id = event.button.id
        terminal = self.query_one("#terminal")
        
        # Макросы Crypto-Hunt
        if button_id == "start_crypto_hunt":
            self.macro_manager.apply_macro("crypto_hunt")
        elif button_id == "macro_deep_blockchain":
            self.macro_manager.apply_macro("deep_blockchain")
        elif button_id == "macro_cloud_leak":
            self.macro_manager.apply_macro("cloud_leak")
        elif button_id == "macro_anti_fraud":
            self.macro_manager.apply_macro("anti_fraud")
        elif button_id == "macro_api_keys":
            self.macro_manager.apply_macro("api_keys")
        elif button_id == "reset_crypto_hunt":
            for mod in CRYPTO_HUNT_MODULES:
                try:
                    self.query_one(f"#mod_{mod}").value = False
                except:
                    pass
            terminal.write("[bold red]Crypto-Hunt сброшен[/]")
        
        # Asset Recon
        elif button_id == "enable_cloud_storages":
            self.macro_manager.apply_asset_recon("cloud_storages")
        elif button_id == "enable_code_leaks":
            self.macro_manager.apply_asset_recon("code_leaks")
        elif button_id == "enable_all_assets":
            self.macro_manager.apply_asset_recon("all")
        elif button_id == "reset_assets":
            for mod in ALL_MODULES:
                try:
                    self.query_one(f"#mod_{mod}").value = False
                except:
                    pass
            terminal.write("[bold red]Модули сброшены[/]")
        
        # Действия
        elif button_id == "export_json":
            self.export_json()
        elif button_id == "save_log":
            self.save_log_to_file()
        elif button_id == "clear_btn":
            self.terminal_log.clear()
            terminal.clear()
            terminal.write("[bold green]Терминал очищен[/]")
        elif button_id == "help_btn":
            self.show_help()
        elif button_id == "stop_btn":
            self.action_stop_scan()
        elif button_id == "run_btn":
            self.action_run_scan()

    def action_run_scan(self):
        """Запуск сканирования"""
        if self.process and self.process.returncode is None:
            terminal = self.query_one("#terminal")
            terminal.write("[yellow]Сканирование уже запущено![/]")
            return
        
        cmd = build_command(self)
        
        if cmd.startswith("ERROR:"):
            terminal = self.query_one("#terminal")
            terminal.write(f"[bold red]{cmd}[/]")
            return
        
        # Проверка --install-all-deps
        try:
            if self.query_one("#install_all_deps").value:
                terminal = self.query_one("#terminal")
                terminal.write("[yellow]Установка зависимостей...[/]")
                loop = asyncio.get_event_loop()
                loop.run_until_complete(self.install_dependencies())
        except:
            pass
        
        # Исправление пути для Windows
        if os.name == 'nt':
            cmd = cmd.replace('/mnt/c', 'C:')
        
        terminal = self.query_one("#terminal")
        terminal.write(f"[bold #58a6ff]Запуск:[/] {cmd}")
        
        self.scan_results.clear()
        self.live_targets.clear()
        self.scan_start_time = datetime.now()
        
        run_btn = self.query_one("#run_btn")
        run_btn.disabled = True
        
        self.progress_bar = self.query_one("#progress_bar")
        self.progress_bar.visible = True
        self.progress_bar.update(total=100, progress=0)
        
        self.query_one("#main_tabs").active = "results"
        asyncio.create_task(self.process_manager.run_scan(cmd))

    def action_emergency_stop(self):
        """Экстренная остановка"""
        asyncio.create_task(self.process_manager.stop())
    
    def action_stop_scan(self):
        """Остановка сканирования"""
        terminal = self.query_one("#terminal")
        terminal.write("[yellow]Остановка сканирования...[/]")
        asyncio.create_task(self.process_manager.stop())
        
        # Активируем кнопку ЗАПУСК снова
        try:
            run_btn = self.query_one("#run_btn")
            run_btn.disabled = False
        except:
            pass

    def update_results_display(self):
        """Обновление отображения результатов"""
        try:
            self.query_one("#targets_count").update(f"Найдено целей: {len(self.live_targets)}")
            self.query_one("#results_count").update(f"Всего результатов: {len(self.scan_results)}")
            
            if self.scan_start_time:
                delta = datetime.now() - self.scan_start_time
                hours = delta.seconds // 3600
                minutes = (delta.seconds % 3600) // 60
                seconds = delta.seconds % 60
                self.query_one("#scan_time").update(f"Время сканирования: {hours:02d}:{minutes:02d}:{seconds:02d}")
            
            output = self.query_one("#results_output")
            output.text = "\n".join([r['data'][:200] for r in self.scan_results[-100:]])
        except:
            pass

    def export_json(self):
        """Экспорт в JSON"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            json_file = f"bbot_export_{timestamp}.json"
            
            export_data = {
                "export_time": datetime.now().isoformat(),
                "targets": list(self.live_targets),
                "results": self.scan_results,
                "stats": {
                    "total_targets": len(self.live_targets),
                    "total_results": len(self.scan_results)
                }
            }
            
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            terminal = self.query_one("#terminal")
            terminal.write(f"[bold #58a6ff]📄 Экспорт: {json_file}[/]")
        except Exception as e:
            terminal = self.query_one("#terminal")
            terminal.write(f"[red]Ошибка экспорта: {e}[/]")

    async def install_dependencies(self):
        """Установка зависимостей"""
        # Заглушка - можно добавить реальную установку
        pass
    
    def save_log_to_file(self):
        """Сохранение лога в файл"""
        try:
            terminal = self.query_one("#terminal")
            log_content = "\n".join(self.terminal_log)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            log_file = f"bbot_log_{timestamp}.txt"
            
            with open(log_file, 'w', encoding='utf-8') as f:
                f.write(log_content)
            
            terminal.write(f"[bold #58a6ff]Лог сохранён: {log_file}[/]")
        except Exception as e:
            terminal = self.query_one("#terminal")
            terminal.write(f"[red]Ошибка сохранения лога: {e}[/]")

    async def load_latest_scan_results(self):
        """Загрузка результатов"""
        pass

    def save_auto_log(self):
        """Автосохранение лога"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            log_file = f"bbot_log_{timestamp}.txt"
            with open(log_file, 'w', encoding='utf-8') as f:
                f.write("\n".join(self.terminal_log[-1000:]))
        except:
            pass

    def show_help(self):
        """Справка"""
        terminal = self.query_one("#terminal")
        terminal.write("[bold #58a6ff]📚 СПРАВКА[/]")
        terminal.write("F1-цели | F2-модули | F3-флаги | F8-активы | F9-результаты | F10-запуск")
        terminal.write("A - переключить режим 'только добавление'")


if __name__ == "__main__":
    app = BBOTNew()
    app.run()
