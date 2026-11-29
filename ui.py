"""Красивый вывод в терминал: цвета, рамки, ручные паузы и статусы."""

import os
import re
import sys

# --- ANSI-коды цветов ---
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
WHITE = "\033[97m"
GRAY = "\033[90m"

_ANSI_RE = re.compile(r"\033\[[0-9;]*m")


def color(text, code):
    """Окрашивает текст в указанный ANSI-цвет."""
    return f"{code}{text}{RESET}"


def visible_len(text):
    """Длина строки без учёта ANSI-последовательностей (для рамок)."""
    return len(_ANSI_RE.sub("", text))


def setup_console():
    """Включает UTF-8 и поддержку ANSI-цветов (важно для Windows)."""
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    if os.name == "nt":
        try:
            import ctypes

            kernel32 = ctypes.windll.kernel32
            kernel32.SetConsoleOutputCP(65001)          # кодировка UTF-8
            # 7 = ENABLE_PROCESSED_OUTPUT | ENABLE_VIRTUAL_TERMINAL_PROCESSING
            kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
        except Exception:
            pass


# --- Ручная пауза вместо time.sleep ---
def pause(text="Нажми Enter, чтобы продолжить..."):
    """Ждёт, пока пользователь нажмёт Enter, чтобы читать в своём темпе."""
    input("\n" + color(f"[{text}] ", BOLD + YELLOW))
    print()


# --- Рамки и заголовки ---
WIDTH = 68


def _frame_line(text, width=WIDTH, border_color=CYAN):
    """Строка внутри рамки с центрированным содержимым."""
    pad = max(0, width - visible_len(text))
    left = pad // 2
    right = pad - left
    return color("║", border_color) + " " * left + text + " " * right + color("║", border_color)


def banner():
    print()
    print(color("╔" + "═" * WIDTH + "╗", CYAN))
    print(_frame_line(color("СИМУЛЯТОР ПРОХОЖДЕНИЯ СЕТЕВОГО ЗАПРОСА", BOLD + WHITE)))
    print(_frame_line(color("клиент → TLS → сеть → дата-центр → ответ", GRAY)))
    print(color("╚" + "═" * WIDTH + "╝", CYAN))
    print()


def step(number, total, title_text):
    """Крупный заголовок этапа."""
    print()
    print(color("╭" + "═" * WIDTH + "╮", MAGENTA))
    label = (color(f" ШАГ {number}/{total} ", BOLD + WHITE)
             + color("│ ", GRAY)
             + color(title_text, BOLD + CYAN))
    print(color("│", MAGENTA) + label + " " * max(0, WIDTH - visible_len(label)) + color("│", MAGENTA))
    print(color("╰" + "═" * WIDTH + "╯", MAGENTA))


def box(title_text, rows, width=WIDTH):
    """Рамка с заголовком и списком строк."""
    print(color("┌" + "─" * width + "┐", BLUE))
    t = " " + color(title_text, BOLD + WHITE) + " "
    print(color("│", BLUE) + t + " " * max(0, width - visible_len(t)) + color("│", BLUE))
    print(color("├" + "─" * width + "┤", BLUE))
    for row in rows:
        pad = width - visible_len(row) - 2
        print(color("│", BLUE) + " " + row + " " * max(0, pad) + " " + color("│", BLUE))
    print(color("└" + "─" * width + "┘", BLUE))


def result_box(success, title_text, subtitle=""):
    """Итоговая рамка зелёного (успех) или красного (отказ) цвета."""
    code = GREEN if success else RED
    print()
    print(color("╔" + "═" * WIDTH + "╗", code))
    print(_frame_line(color(title_text, BOLD + code), WIDTH, code))
    if subtitle:
        print(_frame_line(color(subtitle, code), WIDTH, code))
    print(color("╚" + "═" * WIDTH + "╝", code))
    print()


# --- Строки-статусы ---
def info(text):
    print("  " + color("•", CYAN) + " " + text)


def ok(text):
    print("  " + color("✔", GREEN) + " " + color(text, GREEN))


def fail(text):
    print("  " + color("✘", RED) + " " + color(text, RED))


def warn(text):
    print("  " + color("!", YELLOW) + " " + color(text, YELLOW))


def arrow(text):
    print("  " + color("→", YELLOW) + " " + text)
