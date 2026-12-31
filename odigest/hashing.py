from __future__ import annotations

import hashlib
import zlib
from typing import Dict


def text_hashes(text: str) -> Dict[str, str]:
    raw = text.encode("utf-8")
    return {
        "md5":    hashlib.md5(raw).hexdigest(),
        "sha1":   hashlib.sha1(raw).hexdigest(),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "sha512": hashlib.sha512(raw).hexdigest(),
        "crc32":  format(zlib.crc32(raw) & 0xFFFFFFFF, "08x"),
    }
