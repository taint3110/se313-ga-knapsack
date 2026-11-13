"""Giao diện dòng lệnh dùng chung cho demo: màu ANSI, kẻ ngang, tiêu đề, thanh tiến trình."""

from __future__ import annotations

import os

WIDTH = 74

# Mã màu ANSI. Trên Windows cần gọi os.system("") một lần để bật chế độ này.
if os.name == "nt":
    os.system("")
BOLD = "\033[1m"
DIM = "\033[2m"
BLUE = "\033[38;5;33m"
ORANGE = "\033[38;5;208m"
GREEN = "\033[38;5;35m"
RESET = "\033[0m"


def rule(char: str = "─") -> None:
    print(DIM + char * WIDTH + RESET)


def scene(no: int, title: str) -> None:
    print()
    rule("━")
    print(f"{BOLD}  CẢNH {no}. {title}{RESET}")
    rule("━")


def pause(enabled: bool, note: str = "Nhấn Enter để sang cảnh tiếp theo") -> None:
    if not enabled:
        return
    try:
        input(f"\n{DIM}   {note}{RESET}")
    except EOFError:
        pass


def bar(fraction: float, width: int = 32) -> str:
    filled = max(0, min(width, round(fraction * width)))
    return "█" * filled + DIM + "·" * (width - filled) + RESET


def header(title: str) -> None:
    """Tiêu đề không đánh số cảnh, dùng cho các màn của menu."""
    print()
    rule("━")
    print(f"{BOLD}  {title}{RESET}")
    rule("━")
