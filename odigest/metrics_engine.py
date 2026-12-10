from __future__ import annotations

import math
import zlib
from collections import Counter
from typing import List, Tuple

from .nlp_tokenizers import STOPWORDS, syllable_count
from .terminal_colour_system import C


def shannon_entropy(text: str) -> float:
    """Character-level Shannon entropy in bits per character."""
    if not text:
        return 0.0
    freq  = Counter(text)
    total = len(text)
    return -sum((c / total) * math.log2(c / total)
                for c in freq.values() if c > 0)


def compression_ratio(text: str) -> float:
    """Estimate compressibility: compressed_size / original_size."""
    if not text:
        return 1.0
    raw        = text.encode("utf-8")
    compressed = zlib.compress(raw, level=9)
    return round(len(compressed) / max(len(raw), 1), 4)


def flesch_reading_ease(words: List[str], sentences: List[str]) -> float:
    if not words or not sentences:
        return 0.0
    asl = len(words) / len(sentences)
    asw = sum(syllable_count(w) for w in words) / len(words)
    return 206.835 - 1.015 * asl - 84.6 * asw


def flesch_kincaid_grade(words: List[str], sentences: List[str]) -> float:
    if not words or not sentences:
        return 0.0
    asl = len(words) / len(sentences)
    asw = sum(syllable_count(w) for w in words) / len(words)
    return 0.39 * asl + 11.8 * asw - 15.59


def gunning_fog(words: List[str], sentences: List[str]) -> float:
    """Gunning Fog index: estimates years of formal education needed."""
    if not words or not sentences:
        return 0.0
    asl       = len(words) / len(sentences)
    complex_w = sum(1 for w in words if syllable_count(w) >= 3)
    pcw       = complex_w / len(words)
    return 0.4 * (asl + 100 * pcw)


def smog_index(words: List[str], sentences: List[str]) -> float:
    """SMOG readability index."""
    if len(sentences) < 3:
        return 0.0
    poly = sum(1 for w in words if syllable_count(w) >= 3)
    return 3 + math.sqrt(poly * (30 / len(sentences)))


def coleman_liau(text: str, words: List[str], sentences: List[str]) -> float:
    """Coleman-Liau index (grade level)."""
    if not words or not sentences:
        return 0.0
    chars = sum(len(w) for w in words)
    l     = (chars / len(words)) * 100
    s     = (len(sentences) / len(words)) * 100
    return 0.0588 * l - 0.296 * s - 15.8


def automated_readability_index(text: str, words: List[str], sentences: List[str]) -> float:
    """Automated Readability Index."""
    if not words or not sentences:
        return 0.0
    chars = sum(len(w) for w in words)
    return (4.71 * (chars / len(words))
            + 0.5 * (len(words) / len(sentences))
            - 21.43)


def lexical_density(words: List[str]) -> float:
    """Percentage of content words (non-stopwords)."""
    if not words:
        return 0.0
    content = [w for w in words if w not in STOPWORDS]
    return round(len(content) / len(words) * 100, 2)


def reading_ease_label(score: float) -> Tuple[str, str]:
    if score >= 90: return "Very Easy",        C.GREEN
    if score >= 70: return "Easy",             C.GREEN
    if score >= 60: return "Standard",         C.CYAN
    if score >= 50: return "Fairly Difficult", C.YELLOW
    if score >= 30: return "Difficult",        C.ORANGE
    return "Very Confusing", C.RED


def grade_label(grade: float) -> str:
    g = int(round(grade))
    if g <= 6:   return f"Grade {g}  (Elementary)"
    if g <= 8:   return f"Grade {g}  (Middle School)"
    if g <= 12:  return f"Grade {g}  (High School)"
    if g <= 16:  return f"Grade {g}  (College)"
    return f"Grade {g}  (Post-Graduate)"
