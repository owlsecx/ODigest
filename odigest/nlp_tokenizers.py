from __future__ import annotations

import re
from typing import List, Set, Tuple

# ─── English stopwords ────────────────────────────────────────────────────
STOPWORDS: Set[str] = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with",
    "by", "from", "is", "was", "are", "were", "be", "been", "has", "have", "had", "do",
    "does", "did", "will", "would", "could", "should", "may", "might", "shall", "can",
    "not", "no", "nor", "so", "yet", "both", "either", "neither", "whether", "if",
    "then", "than", "as", "that", "this", "these", "those", "i", "you", "he", "she",
    "we", "they", "it", "my", "your", "his", "her", "our", "their", "its", "me", "him",
    "us", "them", "what", "which", "who", "whom", "how", "when", "where", "why",
    "while", "although", "because", "since", "after", "before", "until", "unless",
    "all", "any", "each", "every", "few", "more", "most", "other", "some", "such",
    "up", "out", "about", "into", "through", "during", "including", "without",
    "within", "just", "also", "very", "too", "own", "same", "over", "again", "here",
    "there", "once", "only",
}


def tokenize_words(text: str,
                   filter_stop: bool = False,
                   min_len: int = 2) -> List[str]:
    """Extract alphabetic words, optionally removing stopwords."""
    raw   = re.findall(r"[a-zA-Z']+", text.lower())
    words = [w.strip("'") for w in raw if len(w.strip("'")) >= min_len]
    if filter_stop:
        words = [w for w in words if w not in STOPWORDS]
    return words


def tokenize_sentences(text: str) -> List[str]:
    """Split text into sentences using a punctuation heuristic."""
    sents = re.split(r'(?<=[.!?])\s+(?=[A-Z\"\'])', text.strip())
    return [s for s in sents if s.strip()]


def syllable_count(word: str) -> int:
    """Estimate English syllable count using a vowel-group heuristic."""
    word = word.lower().strip("'")
    if not word:
        return 0
    vowels = "aeiouy"
    count  = 0
    prev_v = False
    for ch in word:
        v = ch in vowels
        if v and not prev_v:
            count += 1
        prev_v = v
    if word.endswith("e") and count > 1:
        count -= 1
    if word.endswith("le") and len(word) > 2 and word[-3] not in vowels:
        count += 1
    return max(1, count)


def ngrams(words: List[str], n: int) -> List[Tuple[str, ...]]:
    """Generate n-grams from a word list."""
    return [tuple(words[i:i + n]) for i in range(len(words) - n + 1)]


def bigrams(words: List[str]) -> List[Tuple[str, str]]:
    return [(words[i], words[i + 1]) for i in range(len(words) - 1)]


def trigrams(words: List[str]) -> List[Tuple[str, str, str]]:
    return [(words[i], words[i + 1], words[i + 2]) for i in range(len(words) - 2)]
