from __future__ import annotations

from typing import Any, Dict

from .config import ODigestConfig
from .metrics_engine import grade_label, reading_ease_label
from .terminal_colour_system import C, clr
from .ui_helpers import _bar, row, section


def print_result(r: Dict[str, Any], cfg: ODigestConfig) -> None:
    cn  = r.get("counts", {})
    rd  = r.get("reading", {})
    st  = r.get("statistics", {})
    rl  = r.get("readability", {})
    fr  = r.get("frequency", {})
    hh  = r.get("hashes", {})
    lng = r.get("language", {})
    sen = r.get("sentiment", {})
    pv  = r.get("passive_voice", {})
    pnc = r.get("punctuation", {})

    # ── Counts ──────────────────────────────────────────────────
    section("Content Counts")
    row("Characters (total)",    cn.get("characters_total", 0))
    row("Characters (no space)", cn.get("characters_nospace", 0))
    row("Words",                 cn.get("words", 0))
    row("Unique words",          cn.get("unique_words", 0))
    row("Sentences",             cn.get("sentences", 0))
    row("Lines",                 cn.get("lines", 0))
    row("Paragraphs",            cn.get("paragraphs", 0))
    row("Punctuation marks",     cn.get("punctuation_marks", 0))

    # ── Reading ─────────────────────────────────────────────────
    section("Reading & Statistics")
    row("Reading time",     rd.get("time", "—"), val_color=C.GREEN)
    row("Avg sentence len", f"{st.get('avg_sentence_length', 0)} words")
    row("Avg word length",  f"{st.get('avg_word_length', 0)} chars")
    ttr = st.get("type_token_ratio", 0)
    tc  = C.GREEN if ttr > 0.7 else C.YELLOW if ttr > 0.4 else C.ORANGE
    row("Type-token ratio", clr(f"{ttr:.4f}", tc))
    ld  = st.get("lexical_density_pct", 0)
    row("Lexical density",  clr(f"{ld:.1f}%", C.CYAN))
    ent = st.get("shannon_entropy", 0)
    ec  = C.GREEN if ent > 3.5 else C.YELLOW if ent > 2.5 else C.ORANGE
    row("Shannon entropy",  clr(f"{ent:.4f} bits/char", ec))
    cr  = st.get("compression_ratio", 1.0)
    cc  = C.GREEN if cr < 0.5 else C.YELLOW if cr < 0.75 else C.ORANGE
    row("Compression ratio", clr(f"{cr:.4f}  ({'compressible' if cr < 0.6 else 'dense'})", cc))

    # ── Readability ─────────────────────────────────────────────
    section("Readability Scores")
    fre = rl.get("flesch_reading_ease", 0)
    lbl, lc = reading_ease_label(fre)
    row("Flesch reading ease",  clr(f"{fre:.1f}  ({lbl})", lc))
    fkg = rl.get("flesch_kincaid_grade", 0)
    row("Flesch-Kincaid grade", clr(grade_label(fkg), C.WHITE))
    fog = rl.get("gunning_fog", 0)
    row("Gunning Fog",          clr(f"{fog:.1f}", C.DIM + C.WHITE))
    smog = rl.get("smog_index", 0)
    row("SMOG index",           clr(f"{smog:.1f}", C.DIM + C.WHITE))
    cli_ = rl.get("coleman_liau", 0)
    row("Coleman-Liau",         clr(f"{cli_:.1f}", C.DIM + C.WHITE))
    ari_ = rl.get("ari", 0)
    row("ARI",                  clr(f"{ari_:.1f}", C.DIM + C.WHITE))

    # ── Language ────────────────────────────────────────────────
    if lng:
        section("Language Detection")
        lname = lng.get("language", "Unknown")
        lconf = lng.get("confidence", 0)
        lc2   = C.GREEN if lconf > 0.4 else C.YELLOW
        row("Detected language", clr(lname, lc2))
        row("Confidence",        clr(f"{lconf*100:.1f}%", lc2))

    # ── Sentiment ────────────────────────────────────────────────
    if sen:
        section("Sentiment Analysis  (heuristic)")
        sc = sen.get("_color", C.WHITE)
        row("Polarity",      clr(f"{sen.get('polarity', 0):+.4f}", sc))
        row("Label",         clr(sen.get("label", "—"), sc))
        row("Positive hits", sen.get("positive_hits", 0), val_color=C.GREEN)
        row("Negative hits", sen.get("negative_hits", 0), val_color=C.RED)

    # ── Passive voice ────────────────────────────────────────────
    if pv:
        section("Passive Voice Detection")
        pv_c = pv.get("count", 0)
        pvc  = C.YELLOW if pv_c > 3 else C.GREEN
        row("Passive constructs", clr(str(pv_c), pvc))
        for s in pv.get("samples", [])[:5]:
            print("  " + clr("│", C.YELLOW) + "  " + clr(f"「{s}」", C.DIM))

    # ── Top words ────────────────────────────────────────────────
    top_words = fr.get("top_words", [])
    if top_words:
        section(f"Top-{len(top_words)} Words"
                + (" (stopwords filtered)" if cfg.filter_stop else ""))
        total_w = sum(e["count"] for e in top_words)
        for e in top_words:
            w   = e["word"][:20].ljust(20)
            bar = _bar(e["count"], total_w, cfg.bar_width)
            print("  " + clr("│", C.YELLOW) + "  " +
                  clr(w, C.WHITE) + "  " + bar)

    # ── Top chars ────────────────────────────────────────────────
    top_chars = fr.get("top_chars", [])
    if top_chars:
        section(f"Top-{len(top_chars)} Characters")
        total_c = sum(e["count"] for e in top_chars)
        for e in top_chars:
            ch  = clr(f"  {e['char'].upper()}  ", C.MAGENTA + C.BOLD)
            bar = _bar(e["count"], total_c, cfg.bar_width)
            print("  " + clr("│", C.YELLOW) + ch + bar)

    # ── Bigrams ──────────────────────────────────────────────────
    top_bg = fr.get("top_bigrams", [])
    if top_bg:
        section("Top Bigrams")
        for e in top_bg:
            print("  " + clr("│", C.YELLOW) + "  " +
                  clr(e["bigram"][:26].ljust(26), C.DIM) +
                  clr(f"  {e['count']}×", C.DIM))

    # ── Trigrams ─────────────────────────────────────────────────
    top_tg = fr.get("top_trigrams", [])
    if top_tg:
        section("Top Trigrams")
        for e in top_tg:
            print("  " + clr("│", C.YELLOW) + "  " +
                  clr(e["trigram"][:36].ljust(36), C.DIM) +
                  clr(f"  {e['count']}×", C.DIM))

    # ── Hashes ───────────────────────────────────────────────────
    section("Hash Fingerprints")
    row("MD5",    hh.get("md5",    "—"), val_color=C.DIM)
    row("SHA1",   hh.get("sha1",   "—"), val_color=C.DIM)
    row("SHA256", hh.get("sha256", "—"), val_color=C.DIM)
    row("SHA512", hh.get("sha512", "—")[:64] + "…", val_color=C.DIM)
    row("CRC32",  hh.get("crc32",  "—"), val_color=C.DIM)
