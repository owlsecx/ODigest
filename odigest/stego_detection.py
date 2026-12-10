from __future__ import annotations

import unicodedata
from typing import Any, Dict, List

ZERO_WIDTH_CHARS = {
    "​": "ZERO WIDTH SPACE",
    "‌": "ZERO WIDTH NON-JOINER",
    "‍": "ZERO WIDTH JOINER",
    "﻿": "BOM / ZERO WIDTH NO-BREAK SPACE",
    "⁠": "WORD JOINER",
    "᠎": "MONGOLIAN VOWEL SEPARATOR",
    "­": "SOFT HYPHEN",
}


def detect_stego_text(text: str) -> Dict[str, Any]:
    """Detect zero-width / invisible chars often used for text steganography."""
    found: Dict[str, int] = {}
    positions: List[Dict[str, Any]] = []
    for i, ch in enumerate(text):
        if ch in ZERO_WIDTH_CHARS:
            name = ZERO_WIDTH_CHARS[ch]
            found[name] = found.get(name, 0) + 1
            if len(positions) < 50:
                positions.append({"index": i, "char": f"U+{ord(ch):04X}", "name": name})
    # Homoglyph / suspicious unicode mix
    scripts = set()
    for ch in text:
        if ch.isalpha():
            try:
                scripts.add(unicodedata.name(ch).split()[0])
            except ValueError:
                pass
    # Hidden base64 in ZWSP encoding (a/b via ZWSP/ZWNJ)
    zw_bits = "".join(
        "0" if ch == "​" else "1" if ch == "‌" else ""
        for ch in text
    )
    decoded_hint = ""
    if len(zw_bits) >= 8:
        chars = []
        for i in range(0, len(zw_bits) // 8 * 8, 8):
            chars.append(chr(int(zw_bits[i:i + 8], 2)))
        decoded_hint = "".join(chars)[:80]
    return {
        "zero_width_counts": found,
        "total_invisible": sum(found.values()),
        "sample_positions": positions,
        "unicode_script_tokens": sorted(scripts)[:20],
        "zw_bit_decode_hint": decoded_hint,
        "suspicious": sum(found.values()) > 0 or len(scripts) > 3,
    }
