#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BBOT TUI - UI Компоненты
CSS стили и вспомогательные функции UI
"""

# CSS Styles для Textual
CSS = """
Screen {
    background: #0d1117;
}

Header, Footer {
    background: #161b22;
    color: #58a6ff;
    text-align: center;
}

Header > .header--bar {
    color: #ffffff;
}

Footer {
    color: #ffffff;
}

TabbedContent {
    height: 100%;
}

TabPane {
    padding: 1;
    background: #161b22;
    border: solid #30363d;
}

Label {
    color: #ffffff;
    margin: 1 0;
}

.page-title {
    background: #0d1117;
    color: #f0b429;
    text-style: bold;
    padding: 1;
    margin: 0 0 1 0;
    text-align: center;
    border: solid #30363d;
}

.section-title {
    color: #58a6ff;
    text-style: bold;
    margin: 1 0;
}

.success {
    color: #238636;
}

.error {
    color: #da3633;
}

Checkbox {
    width: 100%;
    margin: 0 0 1 0;
}

Checkbox > .checkbox--label {
    color: #ffffff;
    text-style: bold;
}

Input, TextArea {
    width: 100%;
    margin: 0 0 1 0;
    border: solid #30363d;
    background: #161b22;
    color: #ffffff;
}

Button {
    background: #238636;
    color: white;
    text-style: bold;
}

Button:hover {
    background: #2f81f7;
}

Button:disabled {
    background: #30363d;
    color: #8b949e;
}

.action-button {
    background: #238636;
    color: white;
    text-style: bold;
    padding: 3 6;
    margin: 0 1;
    border: solid white;
    text-align: center;
    min-width: 20;
    height: 5;
}

.action-button:hover {
    background: #2f81f7;
    color: yellow;
}

RichLog {
    background: #000000;
    border: solid #30363d;
    height: 25;
}

ProgressBar {
    background: #161b22;
    color: #58a6ff;
    border: solid #30363d;
}

ProgressBar > .bar--complete {
    background: #238636;
    color: white;
}

ProgressBar > .bar--indeterminate {
    background: #f0b429;
    color: white;
}
"""


def create_module_checkboxes(all_modules):
    """Генерация чекбоксов модулей для lazy loading"""
    # Разбиваем на группы для эффективного рендеринга
    half = len(all_modules) // 2
    first_half = all_modules[:half]
    second_half = all_modules[half:]
    
    return first_half, second_half
