from __future__ import annotations

import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

from .terminal_colour_system import C, clr, term_width


def clear() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def pause() -> None:
    try:
        input(clr("\n  [↩] Press Enter to continue...", C.YELLOW))
    except EOFError:
        print()


def print_header(title: str) -> None:
    w = min(term_width(), 70)
    print()
    print(clr("─" * w, C.CYAN))
    print(clr("  " + title, C.BOLD + C.CYAN))
    print(clr("─" * w, C.CYAN))


def section(title: str) -> None:
    print()
    print(clr("  ┌─ " + title, C.YELLOW + C.BOLD))


def row(key: str, val: Any, width: int = 28, val_color: str = C.WHITE) -> None:
    pad = width - len(str(key))
    print("  " + clr("│", C.YELLOW) + "  " +
          clr(str(key) + ":" + " " * max(pad, 1), C.CYAN) +
          clr(str(val), val_color))


def ok(msg: str) -> None:
    print("  " + clr("[✔]", C.GREEN) + "  " + clr(msg, C.WHITE))


def err(msg: str) -> None:
    print("  " + clr("[✘]", C.RED) + "  " + clr(msg, C.RED))


def warn(msg: str) -> None:
    print("  " + clr("[!]", C.ORANGE) + "  " + clr(msg, C.YELLOW))


def nfo(msg: str) -> None:
    print("  " + clr("[*]", C.CYAN) + "  " + clr(msg, C.DIM + C.WHITE))


def info2(msg: str) -> None:
    print("  " + clr("[~]", C.BLUE) + "  " + clr(msg, C.WHITE))


def spinner(msg: str, secs: float = 0.6) -> None:
    """Simple inline spinner for short waits."""
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    end = time.time() + secs
    i   = 0
    while time.time() < end:
        sys.stdout.write(f"\r  {clr(frames[i % len(frames)], C.CYAN)}  {clr(msg, C.DIM)}  ")
        sys.stdout.flush()
        time.sleep(0.08)
        i += 1
    sys.stdout.write("\r" + " " * (len(msg) + 12) + "\r")
    sys.stdout.flush()


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def ts_compact() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def _progress_bar(done: int, total: int, width: int = 30) -> str:
    pct    = done / max(total, 1)
    filled = int(pct * width)
    bar    = clr("█" * filled, C.GREEN) + clr("░" * (width - filled), C.DIM)
    return f"[{bar}] {pct*100:5.1f}%  {done}/{total}"


def _bar(count: int, total: int, width: int = 28) -> str:
    pct    = count / max(total, 1)
    filled = int(pct * width)
    return (clr("█" * filled, C.CYAN) +
            clr("░" * (width - filled), C.DIM) +
            clr(f"  {pct*100:5.1f}%  {count}", C.DIM))


def resolve_safe_path(user_path: str) -> Path:
    """Resolve path and reject null bytes / empty."""
    if not user_path or "\x00" in user_path:
        raise ValueError("Invalid path")
    return Path(user_path).expanduser().resolve()
