from __future__ import annotations

from . import session_state as state
from .banner import banner
from .input_helpers import _prompt, _prompt_bool, _prompt_int
from .report_writers import _save_batch_csv, _save_json, _save_text_report
from .result_display import print_result
from .terminal_colour_system import C, clr
from .ui_helpers import clear, err, nfo, ok, print_header, row, section, warn


def module_last_results() -> None:
    clear(); banner()
    print_header("Last Results")
    print()

    if state.LAST_RESULT is None:
        warn("No results yet — run an analysis first."); return

    lr = state.LAST_RESULT
    if "batch" in lr:
        section("Batch Summary")
        for r in lr["batch"]:
            if "error" in r:
                err(f"{r.get('_file','?')[:40]}  {r['error']}")
                continue
            cn  = r.get("counts", {})
            st  = r.get("statistics", {})
            ent = st.get("shannon_entropy", "?")
            lng = r.get("language", {}).get("language", "?")
            ok(f"{r.get('_file','?')[:30].ljust(32)}"
               f"  words={cn.get('words','?')}  ent={ent}  lang={lng}")
    elif "patterns" in lr:
        section("Pattern Summary")
        for pt, ms in lr["patterns"].items():
            row(pt, len(ms), val_color=C.GREEN)
    elif "jaccard" in lr:
        section("Similarity Results")
        row("Jaccard",  lr.get("jaccard"))
        row("Cosine",   lr.get("cosine"))
        row("LCS",      lr.get("lcs"))
        row("Combined", lr.get("combined"))
        row("Label",    lr.get("label"))
    elif "diff" in lr:
        section("Diff Summary")
        row("Added",     lr["added"],     val_color=C.GREEN)
        row("Removed",   lr["removed"],   val_color=C.RED)
        row("Unchanged", lr["unchanged"], val_color=C.DIM)
    elif "yara_hits" in lr:
        section("YARA Results")
        for h in lr["yara_hits"]:
            row(h["rule"], f"{h['count']} hit(s)", val_color=C.RED)
    elif "language" in lr:
        section("Language Detection")
        row("Language",   lr.get("language"))
        row("Confidence", lr.get("confidence"))
    else:
        print_result(lr, state.CFG)

    nfo(f"Session history: {len(state.SESSION_HISTORY)} analysis/analyses recorded")


def module_export() -> None:
    clear(); banner()
    print_header("Export Report")
    print()

    if state.LAST_RESULT is None:
        warn("No results — run an analysis first."); return

    print("  " + clr("[1]", C.GREEN)   + "  JSON (full)")
    print("  " + clr("[2]", C.CYAN)    + "  CSV  (batch / summary)")
    print("  " + clr("[3]", C.YELLOW)  + "  TXT  (human-readable report)")
    print("  " + clr("[4]", C.MAGENTA) + "  All formats")
    print()
    choice = input(clr("  [»] Format [1/2/3/4]: ", C.YELLOW)).strip()

    if "batch" in state.LAST_RESULT:
        data_list = state.LAST_RESULT["batch"]
    else:
        data_list = [state.LAST_RESULT]

    if choice in ("1", "4"):
        for d in data_list:
            p = _save_json(d, state.CFG.output_dir)
            ok(f"JSON: {p}")
    if choice in ("2", "4"):
        p = _save_batch_csv(data_list, state.CFG.output_dir)
        ok(f"CSV:  {p}")
    if choice in ("3", "4"):
        for d in data_list:
            if "error" not in d:
                p = _save_text_report(d, state.CFG.output_dir)
                ok(f"TXT:  {p}")


def module_settings() -> None:
    clear(); banner()
    print_header("Settings")
    print()
    cfg = state.CFG

    section("Current Configuration")
    row("Top-N results",       cfg.top_n)
    row("Reading speed (WPM)", cfg.wpm)
    row("Filter stopwords",    cfg.filter_stop)
    row("Sentiment analysis",  cfg.sentiment)
    row("Passive detection",   cfg.passive_detect)
    row("Bar width",           cfg.bar_width)
    row("Default n-gram N",    cfg.ngram_n)
    row("Max patterns each",   cfg.max_patterns)
    row("Diff context lines",  cfg.diff_context)
    row("Output directory",    cfg.output_dir)
    row("Auto-save JSON",      cfg.save_json)

    print()
    if not _prompt_bool("Edit settings?"):
        return

    cfg.top_n          = _prompt_int("Top-N results",          cfg.top_n, 1, 50)
    cfg.wpm            = _prompt_int("Reading speed (WPM)",    cfg.wpm, 50, 2000)
    cfg.filter_stop    = _prompt_bool("Filter stopwords?",     cfg.filter_stop)
    cfg.sentiment      = _prompt_bool("Enable sentiment?",     cfg.sentiment)
    cfg.passive_detect = _prompt_bool("Passive voice detect?", cfg.passive_detect)
    cfg.bar_width      = _prompt_int("Frequency bar width",    cfg.bar_width, 10, 60)
    cfg.ngram_n        = _prompt_int("Default n-gram size",    cfg.ngram_n, 2, 8)
    cfg.max_patterns   = _prompt_int("Max patterns per type",  cfg.max_patterns, 10, 200)
    cfg.diff_context   = _prompt_int("Diff context lines",     cfg.diff_context, 0, 10)
    cfg.output_dir     = _prompt("Output directory",           cfg.output_dir)
    cfg.save_json      = _prompt_bool("Auto-save JSON?",       cfg.save_json)
    print()
    ok("Settings updated.")
