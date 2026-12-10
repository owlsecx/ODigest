from __future__ import annotations

import os
import re
import shutil
import sys
from typing import Any


def _supports_color() -> bool:
    """Detect if the terminal supports ANSI color codes."""
    if os.environ.get("NO_COLOR"):
        return False
    if sys.platform == "win32":
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
            return True
        except Exception:
            return False
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()


_COLOR_ENABLED = _supports_color()


def set_color_enabled(value: bool) -> None:
    """Toggle colour output at runtime (used by --no-color)."""
    global _COLOR_ENABLED
    _COLOR_ENABLED = bool(value)


class C:
    RED     = "\033[91m"   if _COLOR_ENABLED else ""
    GREEN   = "\033[92m"   if _COLOR_ENABLED else ""
    YELLOW  = "\033[93m"   if _COLOR_ENABLED else ""
    CYAN    = "\033[96m"   if _COLOR_ENABLED else ""
    WHITE   = "\033[97m"   if _COLOR_ENABLED else ""
    BOLD    = "\033[1m"    if _COLOR_ENABLED else ""
    RESET   = "\033[0m"    if _COLOR_ENABLED else ""
    MAGENTA = "\033[95m"   if _COLOR_ENABLED else ""
    BLUE    = "\033[94m"   if _COLOR_ENABLED else ""
    DIM     = "\033[2m"    if _COLOR_ENABLED else ""
    ORANGE  = "\033[38;5;208m" if _COLOR_ENABLED else ""
    ITALIC  = "\033[3m"    if _COLOR_ENABLED else ""
    UNDER   = "\033[4m"    if _COLOR_ENABLED else ""
    BLINK   = "\033[5m"    if _COLOR_ENABLED else ""


def clr(text: Any, *codes: str) -> str:
    """Apply one or more ANSI color codes to text."""
    if not _COLOR_ENABLED:
        return str(text)
    return "".join(codes) + str(text) + C.RESET


def strip_ansi(text: str) -> str:
    """Remove all ANSI escape sequences from a string."""
    return re.sub(r'\033\[[0-9;]*m', '', text)


def term_width() -> int:
    """Return current terminal width, defaulting to 80."""
    try:
        return shutil.get_terminal_size().columns
    except Exception:
        return 80
