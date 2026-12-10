from __future__ import annotations

import re

from . import session_state as state
from .base64_hunter import hunt_base64_blobs
from .ioc_scoring import score_iocs
from .input_helpers import _prompt
from .pattern_extraction import extract_patterns
from .stego_detection import detect_stego_text
from .terminal_colour_system import C, clr
from .ui_helpers import (nfo, ok, print_header, resolve_safe_path, row,
                        section, spinner, warn)


def module_stego_hunter() -> None:
    print_header("Stego / Zero-Width Text Hunter")
    src = _prompt("Text or file path")
    if not src:
        return
    text = src
    try:
        path = resolve_safe_path(src)
        if path.is_file():
            text = path.read_text(encoding="utf-8", errors="ignore")
            nfo(f"Loaded file: {path}")
    except Exception:
        pass
    spinner("Scanning invisible characters...")
    result = detect_stego_text(text)
    section("Invisible Characters")
    if not result["zero_width_counts"]:
        ok("No zero-width / invisible characters found")
    else:
        warn(f"Found {result['total_invisible']} invisible character(s)")
        for name, cnt in result["zero_width_counts"].items():
            row(name, str(cnt), val_color=C.ORANGE)
    if result["zw_bit_decode_hint"]:
        section("ZWSP Bit-Decode Hint")
        row("Decoded", repr(result["zw_bit_decode_hint"]))
    section("Unicode Script Tokens")
    row("Scripts", ", ".join(result["unicode_script_tokens"]) or "(none)")
    state.LAST_RESULT = {"module": "stego_hunter", **result}
    state.SESSION_HISTORY.append(state.LAST_RESULT)


def module_b64_hunter() -> None:
    print_header("Base64 Blob Hunter")
    src = _prompt("Text or file path")
    if not src:
        return
    text = src
    try:
        path = resolve_safe_path(src)
        if path.is_file():
            text = path.read_text(encoding="utf-8", errors="ignore")[:2_000_000]
            nfo(f"Loaded file: {path}")
    except Exception:
        pass
    spinner("Hunting Base64 blobs...")
    blobs = hunt_base64_blobs(text)
    section(f"Blobs Found ({len(blobs)})")
    if not blobs:
        ok("No significant Base64 blobs detected")
    for b in blobs[:15]:
        print("  " + clr("│", C.YELLOW) + "  " +
              clr(f"@{b['offset']}", C.CYAN) + "  " +
              clr(f"len={b['length']}", C.DIM) + "  " +
              clr(f"print={b['printable_ratio']}", C.WHITE))
        print("  " + clr("│", C.YELLOW) + "    " + clr(b["preview"], C.GREEN))
    state.LAST_RESULT = {"module": "b64_hunter", "blobs": blobs}
    state.SESSION_HISTORY.append(state.LAST_RESULT)


def module_ioc_score() -> None:
    print_header("IOC Risk Scorer")
    src = _prompt("Text or file path")
    if not src:
        return
    text = src
    try:
        path = resolve_safe_path(src)
        if path.is_file():
            text = path.read_text(encoding="utf-8", errors="ignore")[:2_000_000]
    except Exception:
        pass
    # Reuse pattern extraction if available
    try:
        pats = extract_patterns(text)
    except Exception:
        pats = {}
        # fallback minimal
        pats["ipv4"]   = re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", text)[:50]
        pats["email"]  = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)[:50]
        pats["url"]    = re.findall(r"https?://[^\s\"'<>]+", text)[:50]
        pats["md5"]    = re.findall(r"\b[a-fA-F0-9]{32}\b", text)[:50]
        pats["sha256"] = re.findall(r"\b[a-fA-F0-9]{64}\b", text)[:50]
        pats["cve"]    = re.findall(r"CVE-\d{4}-\d{4,}", text, re.I)[:50]
        pats["jwt"]    = re.findall(r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b", text)[:20]
    # extract_patterns may return dict of lists or richer structure
    if isinstance(pats, dict) and pats and not isinstance(next(iter(pats.values()), None), list):
        # maybe {"matches": {...}}
        if "matches" in pats and isinstance(pats["matches"], dict):
            pats = pats["matches"]
        else:
            # coerce
            pats = {k: (v if isinstance(v, list) else [v]) for k, v in pats.items()
                    if isinstance(v, (list, str))}
    scored = score_iocs(pats if isinstance(pats, dict) else {})
    section("IOC Risk Score")
    row("Score", str(scored["score"]))
    row("Verdict", scored["verdict"],
        val_color=C.RED if scored["verdict"] == "HIGH"
        else C.YELLOW if scored["verdict"] == "MEDIUM" else C.GREEN)
    for k, info in scored["breakdown"].items():
        row(str(k), f"{info['count']} hits (+{info['points']})")
    state.LAST_RESULT = {"module": "ioc_score", "patterns": pats, **scored}
    state.SESSION_HISTORY.append(state.LAST_RESULT)
