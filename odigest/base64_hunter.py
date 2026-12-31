from __future__ import annotations

import base64
import hashlib
import re
from typing import Any, Dict, List


def hunt_base64_blobs(text: str, min_len: int = 20) -> List[Dict[str, Any]]:
    """Find and attempt-decode Base64 / Base64URL blobs in text."""
    pat = re.compile(
        r"(?<![A-Za-z0-9+/=_-])([A-Za-z0-9+/_-]{%d,}={0,2})(?![A-Za-z0-9+/=_-])" % min_len)
    blobs = []
    for m in pat.finditer(text):
        raw = m.group(1)
        # Skip pure hex
        if re.fullmatch(r"[0-9a-fA-F]+", raw):
            continue
        candidate = raw.replace("-", "+").replace("_", "/")
        pad = "=" * ((4 - len(candidate) % 4) % 4)
        try:
            data = base64.b64decode(candidate + pad, validate=False)
        except Exception:
            continue
        if not data or len(data) < 8:
            continue
        printable = sum(32 <= b < 127 or b in (9, 10, 13) for b in data) / len(data)
        preview = data.decode("utf-8", errors="replace")[:60] if printable > 0.75 else data[:24].hex()
        blobs.append({
            "offset": m.start(),
            "length": len(raw),
            "printable_ratio": round(printable, 3),
            "preview": preview,
            "sha256": hashlib.sha256(data).hexdigest()[:16],
        })
        if len(blobs) >= 30:
            break
    return blobs
