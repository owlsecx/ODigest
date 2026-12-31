from __future__ import annotations

import re
import string
from collections import Counter
from typing import Any, Dict

from .config import ODigestConfig
from .hashing import text_hashes
from .identity_constants import DEVELOPER, TOOL_NAME, VERSION, WEBSITE
from .language_guesser import guess_language
from .metrics_engine import (automated_readability_index, coleman_liau,
                             compression_ratio, flesch_kincaid_grade,
                             flesch_reading_ease, gunning_fog, lexical_density,
                             shannon_entropy, smog_index)
from .nlp_tokenizers import (bigrams, ngrams, tokenize_sentences,
                            tokenize_words, trigrams)
from .passive_voice import detect_passive
from .sentiment import sentiment_heuristic
from .ui_helpers import now_str


def analyze_text(text: str, cfg: ODigestConfig) -> Dict[str, Any]:
    """Full analysis pipeline — returns a rich, structured result dict."""

    lines        = text.splitlines()
    line_count   = len(lines)
    char_total   = len(text)
    char_nospace = len(re.sub(r'\s', '', text))
    sentences    = tokenize_sentences(text)
    words_raw    = tokenize_words(text, filter_stop=False)
    words_clean  = tokenize_words(text, filter_stop=cfg.filter_stop)
    word_count   = len(words_raw)
    unique_words = len(set(words_raw))

    # Reading time
    read_sec     = int(word_count / max(cfg.wpm, 1) * 60)
    read_display = (f"{read_sec // 60}m {read_sec % 60}s"
                    if read_sec >= 60 else f"{read_sec}s")

    # Frequencies
    char_freq = Counter(c for c in text.lower() if c.isalpha())
    word_freq = Counter(words_clean)
    bg_freq   = Counter(bigrams(words_raw))
    tg_freq   = Counter(trigrams(words_raw))
    ng_freq   = Counter(ngrams(words_raw, cfg.ngram_n)) if cfg.ngram_n > 1 else {}

    top_chars    = char_freq.most_common(cfg.top_n)
    top_words    = word_freq.most_common(cfg.top_n)
    top_bigrams  = bg_freq.most_common(min(cfg.top_n, 8))
    top_trigrams = tg_freq.most_common(5)

    # Core metrics
    entropy     = shannon_entropy(text)
    comp_ratio  = compression_ratio(text)
    fre         = flesch_reading_ease(words_raw, sentences)
    fkg         = flesch_kincaid_grade(words_raw, sentences)
    fog         = gunning_fog(words_raw, sentences)
    smog        = smog_index(words_raw, sentences)
    cli         = coleman_liau(text, words_raw, sentences)
    ari         = automated_readability_index(text, words_raw, sentences)
    ttr         = unique_words / max(word_count, 1)
    avg_sl      = word_count / max(len(sentences), 1)
    avg_wl      = sum(len(w) for w in words_raw) / max(word_count, 1)
    lex_density = lexical_density(words_raw)

    # Paragraphs
    paragraphs = sum(1 for l in lines if not l.strip()) + 1

    # Hashes
    hashes = text_hashes(text)

    # Language
    lang = guess_language(text)

    # Sentiment
    sentiment = sentiment_heuristic(words_raw) if cfg.sentiment else {}

    # Passive voice
    passive = detect_passive(text) if cfg.passive_detect else []

    # Punctuation stats
    punct_count = Counter(c for c in text if c in string.punctuation)

    result: Dict[str, Any] = {
        "tool":      TOOL_NAME,
        "version":   VERSION,
        "developer": DEVELOPER,
        "website":   WEBSITE,
        "timestamp": now_str(),
        "counts": {
            "characters_total":   char_total,
            "characters_nospace": char_nospace,
            "words":              word_count,
            "unique_words":       unique_words,
            "sentences":          len(sentences),
            "lines":              line_count,
            "paragraphs":         paragraphs,
            "punctuation_marks":  sum(punct_count.values()),
        },
        "reading": {
            "wpm":          cfg.wpm,
            "time":         read_display,
            "time_seconds": read_sec,
        },
        "statistics": {
            "avg_sentence_length":  round(avg_sl, 1),
            "avg_word_length":      round(avg_wl, 2),
            "type_token_ratio":     round(ttr, 4),
            "lexical_density_pct":  lex_density,
            "shannon_entropy":      round(entropy, 4),
            "compression_ratio":    comp_ratio,
        },
        "readability": {
            "flesch_reading_ease":  round(fre, 1),
            "flesch_kincaid_grade": round(fkg, 1),
            "gunning_fog":          round(fog, 1),
            "smog_index":           round(smog, 1),
            "coleman_liau":         round(cli, 1),
            "ari":                  round(ari, 1),
        },
        "frequency": {
            "top_words":    [{"word": w, "count": c}  for w, c  in top_words],
            "top_chars":    [{"char": ch, "count": c} for ch, c in top_chars],
            "top_bigrams":  [{"bigram": f"{a} {b}", "count": c}
                             for (a, b), c in top_bigrams],
            "top_trigrams": [{"trigram": " ".join(t), "count": c}
                             for t, c in top_trigrams],
        },
        "language":  lang,
        "sentiment": sentiment,
        "passive_voice": {
            "count":   len(passive),
            "samples": passive[:10],
        },
        "punctuation": dict(punct_count.most_common(10)),
        "hashes": hashes,
    }
    return result
