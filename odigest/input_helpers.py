from __future__ import annotations

import os
from pathlib import Path
from typing import List, Optional

from .terminal_colour_system import C, clr
from .ui_helpers import err, nfo


def _prompt(label: str, default: str = "") -> str:
    hint = f" [{default}]" if default else ""
    val  = input(clr("  [»] ", C.YELLOW) +
                 clr(f"{label}{hint}: ", C.WHITE)).strip()
    return val if val else default


def _prompt_int(label: str, default: int, lo: int = 1, hi: int = 9999) -> int:
    raw = _prompt(label, str(default))
    try:
        return max(lo, min(hi, int(raw)))
    except ValueError:
        return default


def _prompt_bool(label: str, default: bool = False) -> bool:
    d   = "Y/n" if default else "y/N"
    raw = input(clr("  [»] ", C.YELLOW) +
                clr(f"{label} [{d}]: ", C.WHITE)).strip().lower()
    if not raw:
        return default
    return raw in ("y", "yes", "1", "true")


def _read_input(label: str = "text") -> Optional[str]:
    print()
    print("  " + clr("[F]", C.CYAN)  + "  Load from file")
    print("  " + clr("[P]", C.GREEN) + "  Paste / type inline")
    print()
    src = input(clr("  [»] Source [F/P]: ", C.YELLOW)).strip().upper()

    if src == "F":
        path = _prompt(f"Path to {label} file")
        if not path or not os.path.isfile(path):
            err("File not found."); return None
        try:
            return Path(path).read_text(encoding="utf-8", errors="ignore")
        except Exception as e:
            err(f"Cannot read: {e}"); return None
    else:
        nfo("Paste text below. End with a line containing only '---':")
        lines: List[str] = []
        while True:
            try:
                line = input(clr("  > ", C.DIM))
            except EOFError:
                break
            if line.strip() == "---":
                break
            lines.append(line)
        raw = "\n".join(lines).strip()
        if not raw:
            err("No text provided."); return None
        return raw
