#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BBOT TUI - Логика и макросы
Содержит MacroManager и функции сборки команд
"""

import os
from const import (
    ALL_MODULES, ALL_PRESETS, ALL_FLAGS, 
    CRYPTO_HUNT_MODULES, CRYPTO_MACROS,
    ASSET_RECON_MODULES
)


class MacroManager:
    """Менеджер макросов для быстрой настройки BBOT"""
    
    def __init__(self, app):
        self.app = app
    
    def apply_macro(self, macro_name: str) -> str:
        """Применение макроса. Возвращает описание."""
        terminal = self.app.query_one("#terminal")
        
        if macro_name == "deep_blockchain":
            return self._apply_deep_blockchain(terminal)
        elif macro_name == "cloud_leak":
            return self._apply_cloud_leak(terminal)
        elif macro_name == "anti_fraud":
            return self._apply_anti_fraud(terminal)
        elif macro_name == "api_keys":
            return self._apply_api_keys(terminal)
        elif macro_name == "crypto_hunt":
            return self._apply_crypto_hunt(terminal)
        else:
            return f"Неизвестный макрос: {macro_name}"
    
    def _apply_deep_blockchain(self, terminal) -> str:
        """Deep Blockchain Extraction - поиск сид-фраз и кошельков"""
        target_mods = CRYPTO_MACROS["deep_blockchain"]
        
        for mod in ALL_MODULES:
            try:
                checkbox = self.app.query_one(f"#mod_{mod}")
                checkbox.value = (mod in target_mods)
            except:
                pass
        
        # Устанавливаем глубокий поиск
        try:
            self.app.query_one("#scan_depth").value = "3"
            self.app.query_one("#max_depth").value = "5"
        except:
            pass
        
        msg = "[bold cyan]DEEP BLOCKCHAIN EXTRACTION активирован![/]"
        terminal.write(msg)
        terminal.write(f"[dim]Модули: {', '.join(target_mods)}[/]")
        terminal.write("[dim]Поиск: сид-фразы, кошельки, .wallet, .key файлы[/]")
        self.app.terminal_log.append(msg)
        return "Deep Blockchain"
    
    def _apply_cloud_leak(self, terminal) -> str:
        """Cloud Leak Finder - поиск в облачных хранилищах"""
        target_mods = CRYPTO_MACROS["cloud_leak"]
        
        for mod in ALL_MODULES:
            try:
                checkbox = self.app.query_one(f"#mod_{mod}")
                checkbox.value = (mod in target_mods)
            except:
                pass
        
        msg = "[bold cyan]CLOUD LEAK FINDER активирован![/]"
        terminal.write(msg)
        terminal.write(f"[dim]Модули: {', '.join(target_mods)}[/]")
        terminal.write("[dim]Поиск: wallet.dat, backup.zip, .env в S3/GCP/Azure[/]")
        self.app.terminal_log.append(msg)
        return "Cloud Leak"
    
    def _apply_anti_fraud(self, terminal) -> str:
        """Anti-Fraud Stealth - режим невидимости"""
        try:
            self.app.query_one("#tor").value = True
            self.app.query_one("#random_agent").value = True
            self.app.query_one("#stealth").value = True
            self.app.query_one("#scan_depth").value = "2"
        except:
            pass
        
        msg = "[bold yellow]ANTI-FRAUD STEALTH активирован![/]"
        terminal.write(msg)
        terminal.write("[bold red]Tor, Random-Agent, Stealth включены![/]")
        terminal.write("[dim]Скорость ограничена для избежания блокировки[/]")
        self.app.terminal_log.append(msg)
        return "Anti-Fraud"
    
    def _apply_api_keys(self, terminal) -> str:
        """Sensitive API Keys - поиск секретов"""
        target_mods = CRYPTO_MACROS["api_keys"]
        
        for mod in ALL_MODULES:
            try:
                checkbox = self.app.query_one(f"#mod_{mod}")
                checkbox.value = (mod in target_mods)
            except:
                pass
        
        msg = "[bold cyan]🔑 SENSITIVE API KEYS активирован![/]"
        terminal.write(msg)
        terminal.write(f"[dim]Модули: {', '.join(target_mods)}[/]")
        terminal.write("[dim]Поиск: API-ключи бирж (Binance, Coinbase, Kraken)[/]")
        self.app.terminal_log.append(msg)
        return "API Keys"
    
    def _apply_crypto_hunt(self, terminal) -> str:
        """Применяет все макросы Crypto-Hunt"""
        self._apply_deep_blockchain(terminal)
        self._apply_cloud_leak(terminal)
        self._apply_anti_fraud(terminal)
        self._apply_api_keys(terminal)
        
        msg = "[bold red]ВСЕ МАКРОСЫ CRYPTO-HUNT АКТИВИРОВАНЫ![/]"
        terminal.write(msg)
        self.app.terminal_log.append(msg)
        return "Crypto-Hunt (All)"
    
    def apply_asset_recon(self, category: str):
        """Применение категории Asset Recon"""
        terminal = self.app.query_one("#terminal")
        
        if category == "cloud_storages":
            mods = ASSET_RECON_MODULES["cloud_storages"]
        elif category == "code_leaks":
            mods = ASSET_RECON_MODULES["code_leaks"]
        elif category == "all":
            mods = []
            for m in ASSET_RECON_MODULES.values():
                mods.extend(m)
        else:
            return
        
        for mod in mods:
            try:
                checkbox = self.app.query_one(f"#mod_{mod}")
                checkbox.value = True
            except:
                pass
        
        terminal.write(f"[bold green]Активированы модули: {', '.join(mods[:5])}...[/]")


def build_command(app) -> str:
    """Сборка команды BBOT"""
    parts = ["bbot"]
    
    # Проверяем цели
    targets = app.query_one("#targets_area").text.strip()
    targets_file = app.query_one("#targets_file").value.strip()
    
    if not targets and not targets_file:
        return "ERROR: Не указаны цели! Добавьте цель в F1 или файл targets.txt"
    
    # Цели из TextArea
    if targets:
        for line in targets.splitlines():
            line = line.strip()
            if line:
                parts.extend(["-t", line])
    
    # Файл с целями
    if targets_file:
        if os.path.exists(targets_file):
            app.query_one("#file_status").update("Файл найден")
            app.query_one("#file_check_result").update(f"Файл: {targets_file} ({os.path.getsize(targets_file)} байт)")
            parts.extend(["-t", targets_file])
        else:
            app.query_one("#file_status").update("Файл не найден")
            return "ERROR: Файл целей не найден!"
    
    # Whitelist
    whitelist = app.query_one("#whitelist").value.strip()
    if whitelist:
        parts.extend(["-w", whitelist])
    
    # Blacklist
    blacklist = app.query_one("#blacklist").value.strip()
    if blacklist:
        parts.extend(["-b", blacklist])
    
    # Имя скана
    name = app.query_one("#scan_name").value.strip()
    if name:
        parts.extend(["-n", name])
    
    # Опции - только если активны
    if app.query_one("#strict_scope").value:
        parts.append("--strict-scope")
    if app.query_one("#allow_deadly").value:
        parts.append("--allow-deadly")
    if app.query_one("#force").value:
        parts.append("--force")
    if app.query_one("#yes").value:
        parts.append("-y")
    if app.query_one("#fast_mode").value:
        parts.append("--fast-mode")
    if app.query_one("#dry_run").value:
        parts.append("--dry-run")
    
    # Пресеты - через запятую
    presets = [p for p in ALL_PRESETS if _is_checked(app, f"#preset_{p}")]
    if presets:
        parts.extend(["-p", ",".join(presets)])
    
    # Активные модули
    modules = [m for m in ALL_MODULES if _is_checked(app, f"#mod_{m}")]
    if modules:
        parts.extend(["-m", ",".join(modules)])
    
    # Исключенные модули
    exclude_modules = [m for m in ALL_MODULES if _is_checked(app, f"#exclude_mod_{m}")]
    if exclude_modules:
        parts.extend(["-em", ",".join(exclude_modules)])
    
    # Активные флаги
    flags = [f for f in ALL_FLAGS if _is_checked(app, f"#flag_{f}")]
    if flags:
        parts.extend(["-f", ",".join(flags)])
    
    # Требуемые флаги
    require_flags = [f for f in ALL_FLAGS if _is_checked(app, f"#require_flag_{f}")]
    if require_flags:
        parts.extend(["-rf", ",".join(require_flags)])
    
    # Исключенные флаги
    exclude_flags = [f for f in ALL_FLAGS if _is_checked(app, f"#exclude_flag_{f}")]
    if exclude_flags:
        parts.extend(["-ef", ",".join(exclude_flags)])
    
    # Зависимости
    if app.query_one("#no_deps").value:
        parts.append("--no-deps")
    if app.query_one("#force_deps").value:
        parts.append("--force-deps")
    if app.query_one("#retry_deps").value:
        parts.append("--retry-deps")
    if app.query_one("#ignore_failed_deps").value:
        parts.append("--ignore-failed-deps")
    if app.query_one("#install_all_deps").value:
        parts.append("--install-all-deps")
    
    # Обход блокировок
    tor_needed = False
    noisy_modules = ["subdomain-enum", "portscan", "brute", "fuzz", "active"]
    for module in modules:
        if any(noisy in module for noisy in noisy_modules):
            tor_needed = True
            break
    
    if tor_needed or _is_checked(app, "#tor"):
        parts.append("--tor")
    if _is_checked(app, "#random_agent"):
        # parts.append("--random-agent")  # Удалено - нет такого флага
        pass
    if _is_checked(app, "#cf_bypass"):
        # parts.append("--cf-bypass")  # Удалено - нет такого флага
        pass
    if _is_checked(app, "#waf_bypass"):
        parts.append("--waf-bypass")
    if _is_checked(app, "#vpn"):
        parts.append("--vpn")
    if _is_checked(app, "#check_ip"):
        parts.append("--check-ip")
    if _is_checked(app, "#rotate_ip"):
        parts.append("--rotate-ip")
    if _is_checked(app, "#stealth"):
        # parts.append("--stealth")  # Удалено - нет такого флага
        pass
    
    # Прокси
    try:
        proxy = app.query_one("#proxy").value.strip()
    except:
        proxy = ""
    if proxy:
        parts.extend(["--proxy", proxy])
    try:
        http_proxy = app.query_one("#http_proxy").value.strip()
    except:
        http_proxy = ""
    if http_proxy:
        parts.extend(["--http-proxy", http_proxy])
    try:
        socks_proxy = app.query_one("#socks_proxy").value.strip()
    except:
        socks_proxy = ""
    if socks_proxy:
        parts.extend(["--socks-proxy", socks_proxy])
    
    # Глубина
    try:
        scan_depth = app.query_one("#scan_depth").value.strip()
    except:
        scan_depth = ""
    if scan_depth:
        parts.extend(["--depth", scan_depth])
    try:
        max_depth = app.query_one("#max_depth").value.strip()
    except:
        max_depth = ""
    if max_depth:
        parts.extend(["--max-depth", max_depth])
    
    # API ключи
    try:
        shodan_api = app.query_one("#shodan_api").value.strip()
    except:
        shodan_api = ""
    if shodan_api:
        parts.extend(["--shodan-api", shodan_api])
    try:
        virustotal_api = app.query_one("#virustotal_api").value.strip()
    except:
        virustotal_api = ""
    if virustotal_api:
        parts.extend(["--virustotal-api", virustotal_api])
    try:
        hunter_api = app.query_one("#hunter_api").value.strip()
    except:
        hunter_api = ""
    if hunter_api:
        parts.extend(["--hunter-api", hunter_api])
    
    # Вывод
    try:
        output = app.query_one("#output").value.strip()
    except:
        output = ""
    if output:
        parts.extend(["-o", output])
    if _is_checked(app, "#json"):
        parts.append("-json")
    if _is_checked(app, "#silent"):
        parts.append("-silent")
    if _is_checked(app, "#verbose"):
        parts.append("-v")
    if _is_checked(app, "#debug"):
        parts.append("-d")
    
    return " ".join(parts)


def _is_checked(app, checkbox_id: str) -> bool:
    """Проверка чекбокса"""
    try:
        return app.query_one(checkbox_id).value
    except:
        return False
