from __future__ import annotations

from typing import Any, Dict, Set

_LANG_TRIGRAMS: Dict[str, Set[str]] = {
    "English":    {"the", "and", "ing", "ion", "tio", "ent", "for", "her", "tha", "nth"},
    "French":     {"les", "des", "est", "que", "ent", "une", "eur", "ant", "tion", "ous"},
    "German":     {"die", "der", "und", "ein", "ich", "ist", "sch", "mit", "das", "sie"},
    "Spanish":    {"que", "los", "las", "del", "por", "una", "con", "ión", "par", "nte"},
    "Arabic":     {"ال", "من", "في", "على", "إن", "هذ", "كان", "مع", "بما", "وال"},
    "Russian":    {"что", "это", "как", "его", "она", "они", "где", "был", "ого", "ений"},
    "Italian":    {"che", "per", "una", "del", "gli", "dei", "non", "con", "ell", "all"},
    "Portuguese": {"que", "com", "uma", "por", "ção", "dos", "não", "nas", "ias", "ção"},
}


def guess_language(text: str) -> Dict[str, Any]:
    """Heuristic language detection via character trigram overlap."""
    if len(text) < 20:
        return {"language": "Unknown", "confidence": 0.0, "scores": {}}
    sample = text[:2000].lower()
    tris   = {sample[i:i + 3] for i in range(len(sample) - 2)}
    scores: Dict[str, float] = {}
    for lang, ref in _LANG_TRIGRAMS.items():
        overlap = len(tris & ref)
        scores[lang] = round(overlap / max(len(ref), 1), 4)
    best  = max(scores, key=lambda k: scores[k])
    top_s = scores[best]
    total = sum(scores.values()) or 1
    conf  = round(top_s / total, 4)
    return {"language": best, "confidence": conf, "scores": scores}
