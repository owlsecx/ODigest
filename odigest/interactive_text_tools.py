from __future__ import annotations

from collections import Counter

from . import session_state as state
from .banner import banner
from .cipher_detector import detect_encodings
from .input_helpers import _prompt_int, _read_input
from .language_guesser import guess_language
from .nlp_tokenizers import ngrams, tokenize_words
from .report_writers import _save_json
from .terminal_colour_system import C, clr
from .ui_helpers import (clear, nfo, now_str, ok, print_header, row, section,
                        spinner, warn, _bar)


def module_ngram_analyzer() -> None:
    clear(); banner()
    print_header("N-Gram Frequency Analyzer")
    print()

    n = _prompt_int("N-gram size (2=bigrams, 3=trigrams, …)", state.CFG.ngram_n, 2, 8)

    text = _read_input()
    if text is None:
        return

    words = tokenize_words(text, filter_stop=state.CFG.filter_stop)
    grams = ngrams(words, n)
    freq  = Counter(grams).most_common(state.CFG.top_n * 2)
    total = len(grams)

    section(f"Top {min(len(freq), state.CFG.top_n * 2)} {n}-grams  (total: {total})")
    for gram, count in freq[:state.CFG.top_n * 2]:
        phrase = " ".join(gram)
        bar    = _bar(count, max(c for _, c in freq), state.CFG.bar_width)
        print("  " + clr("│", C.YELLOW) + "  " +
              clr(phrase[:36].ljust(36), C.WHITE) + "  " + bar)

    state.LAST_RESULT = {
        "ngram_n":    n,
        "total":      total,
        "top_ngrams": [{"ngram": " ".join(g), "count": c} for g, c in freq],
        "timestamp":  now_str(),
    }


def module_language_guesser() -> None:
    clear(); banner()
    print_header("Language Guesser  (Heuristic)")

    text = _read_input()
    if text is None:
        return

    result = guess_language(text)
    section("Language Detection Results")
    row("Detected language", clr(result["language"], C.GREEN))
    row("Confidence",        clr(f"{result['confidence']*100:.1f}%", C.CYAN))
    print()
    nfo("Per-language scores:")
    for lang, score in sorted(result["scores"].items(),
                              key=lambda x: -x[1]):
        bar = _bar(int(score * 1000), 1000, 20)
        print("  " + clr("│", C.YELLOW) + "  " +
              clr(lang.ljust(14), C.WHITE) + "  " + bar)

    state.LAST_RESULT = result


def module_cipher_detector() -> None:
    clear(); banner()
    print_header("Cipher & Encoding Detector")

    text = _read_input()
    if text is None:
        return

    spinner("Probing encodings…", 0.4)
    detections = detect_encodings(text)

    if not detections:
        warn("No known encodings detected."); return

    section("Encoding Analysis")
    for enc, info in detections.items():
        preview = info.get("preview", info.get("note", ""))
        print("  " + clr("│", C.MAGENTA) + "  " +
              clr(enc.ljust(14), C.WHITE) + "  " +
              clr(str(preview)[:60], C.GREEN))

    state.LAST_RESULT = {"encodings": detections, "timestamp": now_str()}
    if state.CFG.save_json:
        p = _save_json(state.LAST_RESULT, state.CFG.output_dir)
        ok(f"JSON saved: {p}")
