from __future__ import annotations

from .interrupt import single_interrupt
import argparse
import json
import re
import signal
import sys
from pathlib import Path

from . import session_state as state
from .base64_hunter import hunt_base64_blobs
from .cli_non_interactive_mode import cli_analyze_file, cli_batch, cli_patterns
from .identity_constants import TOOL_NAME, VERSION, WEBSITE
from .ioc_scoring import score_iocs
from .main_menu import main_menu
from .stego_detection import detect_stego_text
from .terminal_colour_system import C, clr, set_color_enabled


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME.lower(),
        description=f"{TOOL_NAME} {VERSION} — Deep Text Intelligence Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--file",      metavar="PATH",   help="Analyze a single file")
    parser.add_argument("--batch",     metavar="FOLDER", help="Batch analyze a folder")
    parser.add_argument("--patterns",  metavar="PATH",   help="Extract patterns from file")
    parser.add_argument("--stego",     metavar="PATH",   help="Scan file for zero-width stego chars")
    parser.add_argument("--b64hunt",   metavar="PATH",   help="Hunt Base64 blobs in file")
    parser.add_argument("--ioc-score", metavar="PATH",   help="Score IOCs found in file")
    parser.add_argument("--json",      action="store_true", help="Output raw JSON to stdout")
    parser.add_argument("--no-color",  action="store_true", help="Disable ANSI colors")
    parser.add_argument("--top-n",     type=int, default=10,  help="Top-N frequency results")
    parser.add_argument("--wpm",       type=int, default=200, help="Words per minute")
    parser.add_argument("--version",   action="version", version=f"{TOOL_NAME} {VERSION}")
    return parser.parse_args()


def _text_of(path: str) -> str:
    if not Path(path).is_file():
        print(f"[ERROR] File not found: {path}", file=sys.stderr)
        sys.exit(1)
    return Path(path).read_text(encoding="utf-8", errors="ignore")


def _setup_signal() -> None:
    def _handler(sig, frame):
        print(clr(f"\n\n  [!] Interrupted — {WEBSITE}  🦉\n", C.YELLOW))
        sys.exit(0)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _handler)


def main() -> None:
    single_interrupt()
    _setup_signal()
    try:
        _program()
    except (KeyboardInterrupt, EOFError):
        print(clr(f"\n\n  [!] Interrupted — {WEBSITE}  🦉\n", C.YELLOW))


def _program() -> None:
    args = _parse_args()

    if args.no_color:
        set_color_enabled(False)

    state.CFG.top_n = args.top_n
    state.CFG.wpm   = args.wpm

    # ── Non-interactive CLI mode ─────────────────────────────────
    if args.file:
        cli_analyze_file(args.file, args.json)
        return
    if args.batch:
        cli_batch(args.batch, args.json)
        return
    if args.patterns:
        cli_patterns(args.patterns, args.json)
        return
    if getattr(args, "stego", None):
        text = _text_of(args.stego)
        r = detect_stego_text(text)
        print(json.dumps(r, indent=2) if args.json else r)
        return
    if getattr(args, "b64hunt", None):
        text = _text_of(args.b64hunt)[:2_000_000]
        r = hunt_base64_blobs(text)
        print(json.dumps(r, indent=2) if args.json else r)
        return
    if getattr(args, "ioc_score", None):
        text = _text_of(args.ioc_score)[:2_000_000]
        pats = {
            "ipv4":   re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", text)[:50],
            "email":  re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)[:50],
            "url":    re.findall(r"https?://\S+", text)[:50],
            "md5":    re.findall(r"\b[a-fA-F0-9]{32}\b", text)[:50],
            "sha256": re.findall(r"\b[a-fA-F0-9]{64}\b", text)[:50],
            "cve":    re.findall(r"CVE-\d{4}-\d{4,}", text, re.I)[:50],
            "jwt":    re.findall(r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b", text)[:20],
        }
        r = score_iocs(pats)
        r["patterns"] = {k: v for k, v in pats.items() if v}
        print(json.dumps(r, indent=2) if args.json else r)
        return

    # ── Interactive TUI mode ─────────────────────────────────────
    try:
        main_menu()
    except KeyboardInterrupt:
        print(clr(f"\n\n  [✔] Terminated — {WEBSITE}  🦉\n", C.YELLOW))
    except SystemExit:
        pass
    except EOFError:
        print(clr(f"\n\n  [✔] Goodbye! — {WEBSITE}\n", C.GREEN))
    except Exception as exc:
        print(clr(f"\n  [✘] Fatal error: {exc}", C.RED))
        raise


if __name__ == "__main__":
    main()
