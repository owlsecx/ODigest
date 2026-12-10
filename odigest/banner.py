from __future__ import annotations

from .identity_constants import DEVELOPER, VERSION, WEBSITE
from .terminal_colour_system import C, clr, term_width

_BANNER_ART = r"""
  ██████╗ ██████╗ ██╗ ██████╗ ███████╗███████╗████████╗
 ██╔═══██╗██╔══██╗██║██╔════╝ ██╔════╝██╔════╝╚══██╔══╝
 ██║   ██║██║  ██║██║██║  ███╗█████╗  ███████╗   ██║
 ██║   ██║██║  ██║██║██║   ██║██╔══╝  ╚════██║   ██║
 ╚██████╔╝██████╔╝██║╚██████╔╝███████╗███████║   ██║
  ╚═════╝ ╚═════╝ ╚═╝ ╚═════╝ ╚══════╝╚══════╝   ╚═╝
"""


def banner() -> None:
    w = min(term_width(), 72)
    print(clr(_BANNER_ART, C.CYAN))
    sub = f"  Deep Text Intelligence Engine  {VERSION}"
    tag = "  Entropy · Patterns · Readability · NLP · Diff · YARA Rules"
    print(clr(sub, C.MAGENTA + C.BOLD))
    print(clr(tag, C.WHITE))
    print()
    dev_line = (clr("  Developer : ", C.DIM + C.WHITE) +
                clr(DEVELOPER, C.CYAN) +
                clr("   |   Website : ", C.DIM + C.WHITE) +
                clr(WEBSITE, C.CYAN))
    print(dev_line)
    print(clr("─" * min(w, 70), C.CYAN))
    print()
