from __future__ import annotations

from typing import Any, Dict, List, Set

from .terminal_colour_system import C

_POS_WORDS: Set[str] = {
    "good", "great", "excellent", "amazing", "wonderful", "fantastic", "awesome",
    "love", "best", "brilliant", "superb", "outstanding", "positive", "happy",
    "beautiful", "perfect", "nice", "helpful", "effective", "success", "win",
    "benefit", "advantage", "safe", "strong", "better", "clear", "innovative",
}
_NEG_WORDS: Set[str] = {
    "bad", "terrible", "horrible", "awful", "worst", "hate", "problem", "fail",
    "error", "danger", "risk", "threat", "attack", "malware", "virus", "exploit",
    "vulnerability", "breach", "leak", "critical", "severe", "damage", "harmful",
    "negative", "weak", "poor", "broken", "corrupt", "infected", "malicious",
}


def sentiment_heuristic(words: List[str]) -> Dict[str, Any]:
    """Lightweight polarity estimation using a word-list approach."""
    pos = sum(1 for w in words if w in _POS_WORDS)
    neg = sum(1 for w in words if w in _NEG_WORDS)
    total = pos + neg
    if total == 0:
        polarity, label, color_code = 0.0, "Neutral", C.DIM
    else:
        polarity = (pos - neg) / total
        if polarity > 0.3:    label, color_code = "Positive", C.GREEN
        elif polarity < -0.3: label, color_code = "Negative", C.RED
        else:                 label, color_code = "Neutral",  C.YELLOW
    return {
        "positive_hits": pos,
        "negative_hits": neg,
        "polarity":      round(polarity, 4),
        "label":         label,
        "_color":        color_code,
    }
