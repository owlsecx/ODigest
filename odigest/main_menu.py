from __future__ import annotations

import sys

from .banner import banner
from .help import show_help
from .identity_constants import WEBSITE
from .interactive_analysis import (module_analyze_file, module_analyze_text,
                                   module_batch)
from .interactive_compare import module_compare, module_diff
from .interactive_patterns import module_extract_patterns, module_yara_rules
from .interactive_session import (module_export, module_last_results,
                                  module_settings)
from .interactive_stego import (module_b64_hunter, module_ioc_score,
                                module_stego_hunter)
from .interactive_text_tools import (module_cipher_detector,
                                     module_language_guesser,
                                     module_ngram_analyzer)
from .terminal_colour_system import C, clr, term_width
from .ui_helpers import clear, err, now_str, pause

_MENU_ITEMS = [
    ("1",  "Analyze Text      ", "Paste or type text for full deep analysis",        C.GREEN),
    ("2",  "Analyze File      ", "Load any text / log / source file",                C.CYAN),
    ("3",  "Batch Analyze     ", "Scan every text file in a folder",                 C.YELLOW),
    ("4",  "Extract Patterns  ", "IPs, emails, URLs, hashes, CVEs, JWTs…",            C.MAGENTA),
    ("5",  "Compare Texts     ", "Jaccard + cosine + LCS similarity scoring",        C.ORANGE),
    ("6",  "Diff Engine       ", "Line-level unified diff between two texts",         C.RED),
    ("7",  "YARA Rules        ", "Match built-in and custom IOC rule sets",           C.GREEN),
    ("8",  "N-Gram Analyzer   ", "Custom n-gram frequency tables",                   C.CYAN),
    ("9",  "Language Guesser  ", "Heuristic natural language detection",              C.BLUE),
    ("10", "Cipher Detector   ", "Detect Base64 / hex / ROT13 / binary encodings",   C.MAGENTA),
    ("11", "Stego Hunter      ", "Zero-width / invisible Unicode steganography",      C.ORANGE),
    ("12", "Base64 Hunter     ", "Find & decode embedded Base64 blobs",              C.ORANGE),
    ("13", "IOC Risk Score    ", "Score extracted IOCs for triage priority",         C.RED),
    ("L",  "Last Results      ", "Review the most recent analysis output",            C.BLUE),
    ("E",  "Export            ", "Save report as JSON / CSV / TXT",                  C.DIM + C.WHITE),
    ("S",  "Settings          ", "Configure top-N, WPM, ngrams, bar width, paths",   C.DIM + C.WHITE),
]

_DISPATCH = {
    "1":  module_analyze_text,
    "2":  module_analyze_file,
    "3":  module_batch,
    "4":  module_extract_patterns,
    "5":  module_compare,
    "6":  module_diff,
    "7":  module_yara_rules,
    "8":  module_ngram_analyzer,
    "9":  module_language_guesser,
    "10": module_cipher_detector,
    "11": module_stego_hunter,
    "12": module_b64_hunter,
    "13": module_ioc_score,
    "L":  module_last_results,
    "E":  module_export,
    "S":  module_settings,
}


def main_menu() -> None:
    while True:
        clear()
        banner()
        print(clr("  " + now_str(), C.DIM))
        print()

        for num, name, desc, col in _MENU_ITEMS:
            num_str = f"[{num}]".ljust(5)
            print("  " + clr(num_str, col) + "  " +
                  clr(name, C.WHITE) + " " +
                  clr("─ " + desc, C.DIM))
        print()
        print(clr("  [H]   ", C.YELLOW) + clr("Help              ", C.WHITE) +
              clr("─ Full usage reference", C.DIM))
        print(clr("  [0]   ", C.RED)    + clr("Exit", C.WHITE))
        print()
        print(clr("─" * min(term_width(), 70), C.CYAN))

        choice = input(clr("\n  [»] Select option: ", C.YELLOW)).strip().upper()

        if choice == "0":
            print(clr(f"\n  [✔] Goodbye — {WEBSITE}  🦉\n", C.GREEN))
            sys.exit(0)
        elif choice == "H":
            clear(); banner(); show_help(); pause()
        elif choice in _DISPATCH:
            _DISPATCH[choice]()
            pause()
        else:
            err("Invalid option — enter a number/letter from the menu.")
            pause()
