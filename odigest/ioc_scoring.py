from __future__ import annotations

from typing import Any, Dict, List


def score_iocs(patterns: Dict[str, List[str]]) -> Dict[str, Any]:
    """Simple IOC risk score from extracted patterns."""
    weights = {
        "ipv4": 2, "ipv6": 2, "email": 1, "url": 2, "md5": 3, "sha1": 3,
        "sha256": 4, "sha512": 4, "cve": 5, "jwt": 4, "bitcoin": 3,
        "credit_card": 5, "mac": 1, "uuid": 1, "phone": 1,
    }
    score = 0
    breakdown = {}
    for key, vals in (patterns or {}).items():
        k = key.lower().replace(" ", "_")
        # normalize keys
        w = 0
        for wk, wv in weights.items():
            if wk in k:
                w = wv
                break
        pts = w * min(len(vals), 20)
        if pts:
            breakdown[key] = {"count": len(vals), "points": pts}
            score += pts
    verdict = ("HIGH" if score >= 40 else "MEDIUM" if score >= 15
               else "LOW" if score > 0 else "CLEAN")
    return {"score": score, "verdict": verdict, "breakdown": breakdown}
