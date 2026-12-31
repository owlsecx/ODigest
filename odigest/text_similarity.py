from __future__ import annotations

import math
from collections import Counter

from .nlp_tokenizers import tokenize_words


def jaccard_similarity(a: str, b: str) -> float:
    wa = set(tokenize_words(a))
    wb = set(tokenize_words(b))
    if not wa and not wb:
        return 1.0
    return len(wa & wb) / len(wa | wb)


def cosine_similarity(a: str, b: str) -> float:
    ca = Counter(tokenize_words(a))
    cb = Counter(tokenize_words(b))
    keys = set(ca) | set(cb)
    if not keys:
        return 0.0
    dot   = sum(ca[k] * cb[k] for k in keys)
    mag_a = math.sqrt(sum(v ** 2 for v in ca.values()))
    mag_b = math.sqrt(sum(v ** 2 for v in cb.values()))
    if not mag_a or not mag_b:
        return 0.0
    return dot / (mag_a * mag_b)


def lcs_length(a: str, b: str) -> int:
    """Longest common subsequence (word-level)."""
    wa = tokenize_words(a)[:300]
    wb = tokenize_words(b)[:300]
    m, n = len(wa), len(wb)
    if not m or not n:
        return 0
    prev = [0] * (n + 1)
    for i in range(m):
        curr = [0] * (n + 1)
        for j in range(n):
            if wa[i] == wb[j]:
                curr[j + 1] = prev[j] + 1
            else:
                curr[j + 1] = max(curr[j], prev[j + 1])
        prev = curr
    return prev[n]


def lcs_similarity(a: str, b: str) -> float:
    wa = tokenize_words(a)
    wb = tokenize_words(b)
    lcs = lcs_length(a, b)
    return (2 * lcs) / (len(wa) + len(wb)) if (wa or wb) else 0.0
