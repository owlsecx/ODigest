from __future__ import annotations

import re
from typing import Any, Dict, Optional


def _try_base64(text: str) -> Optional[str]:
    import base64
    try:
        candidate = re.search(r'[A-Za-z0-9+/]{20,}={0,2}', text)
        if candidate:
            decoded = base64.b64decode(candidate.group(0) + "==").decode("utf-8", errors="ignore")
            if decoded.isprintable() and len(decoded) > 5:
                return decoded[:80]
    except Exception:
        pass
    return None


def _try_rot13(text: str) -> str:
    import codecs
    sample = text[:200]
    return codecs.encode(sample, "rot_13")


def _try_hex(text: str) -> Optional[str]:
    candidate = re.search(r'\b([0-9a-fA-F]{2}\s?){8,}\b', text)
    if candidate:
        try:
            cleaned = candidate.group(0).replace(" ", "")
            return bytes.fromhex(cleaned).decode("utf-8", errors="ignore")[:80]
        except Exception:
            pass
    return None


def detect_encodings(text: str) -> Dict[str, Any]:
    results: Dict[str, Any] = {}
    # Base64
    b64 = _try_base64(text)
    if b64:
        results["Base64"] = {"detected": True, "preview": b64}
    # Hex
    hx = _try_hex(text)
    if hx:
        results["Hex"] = {"detected": True, "preview": hx}
    # ROT13
    r13 = _try_rot13(text)
    results["ROT13"] = {"detected": True, "preview": r13}
    # Pure hex string
    if re.fullmatch(r'[0-9a-fA-F\s]+', text.strip()):
        results["PureHex"] = {"detected": True, "note": "Entire text looks like hex"}
    # Binary
    if re.fullmatch(r'[01\s]+', text.strip()) and len(text) >= 8:
        results["Binary"] = {"detected": True, "note": "Entire text looks like binary"}
    return results
