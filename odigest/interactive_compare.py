from __future__ import annotations

from . import session_state as state
from .banner import banner
from .diff_engine import line_diff, print_diff
from .input_helpers import _read_input
from .nlp_tokenizers import tokenize_words
from .report_writers import _save_json
from .terminal_colour_system import C, clr
from .text_similarity import cosine_similarity, jaccard_similarity, lcs_similarity
from .ui_helpers import (clear, nfo, now_str, ok, print_header, row, section,
                        spinner)


def module_compare() -> None:
    clear(); banner()
    print_header("Compare Two Texts")
    print()

    nfo("Enter FIRST text:")
    a = _read_input("Text A")
    if a is None:
        return

    nfo("Enter SECOND text:")
    b = _read_input("Text B")
    if b is None:
        return

    spinner("Computing similarity metrics…", 0.4)
    jac = jaccard_similarity(a, b)
    cos = cosine_similarity(a, b)
    lcs = lcs_similarity(a, b)
    avg = (jac + cos + lcs) / 3

    label = ("Very similar"       if avg > 0.7 else
             "Moderately similar" if avg > 0.4 else
             "Different")
    sc = C.GREEN if avg > 0.7 else C.YELLOW if avg > 0.4 else C.ORANGE

    section("Similarity Metrics")
    row("Jaccard similarity", clr(f"{jac:.4f}  ({jac*100:.1f}%)", sc))
    row("Cosine similarity",  clr(f"{cos:.4f}  ({cos*100:.1f}%)", sc))
    row("LCS similarity",     clr(f"{lcs:.4f}  ({lcs*100:.1f}%)", sc))
    row("Combined score",     clr(f"{avg:.4f}  → {label}", sc))

    wa     = set(tokenize_words(a))
    wb     = set(tokenize_words(b))
    only_a = wa - wb
    only_b = wb - wa
    common = wa & wb

    section("Vocabulary Comparison")
    row("Words only in A", len(only_a), val_color=C.RED)
    row("Words only in B", len(only_b), val_color=C.CYAN)
    row("Common words",    len(common), val_color=C.GREEN)

    if only_a:
        nfo("Unique to A: " + ", ".join(list(only_a)[:12]))
    if only_b:
        nfo("Unique to B: " + ", ".join(list(only_b)[:12]))

    state.LAST_RESULT = {
        "jaccard":  round(jac, 4),
        "cosine":   round(cos, 4),
        "lcs":      round(lcs, 4),
        "combined": round(avg, 4),
        "label":    label,
        "only_in_a": list(only_a)[:30],
        "only_in_b": list(only_b)[:30],
        "common":    list(common)[:30],
        "timestamp": now_str(),
    }
    if state.CFG.save_json:
        p = _save_json(state.LAST_RESULT, state.CFG.output_dir)
        ok(f"JSON saved: {p}")


def module_diff() -> None:
    clear(); banner()
    print_header("Diff Engine  (Line-Level)")
    print()

    nfo("Enter ORIGINAL text (A):")
    a = _read_input("Original")
    if a is None:
        return

    nfo("Enter MODIFIED text (B):")
    b = _read_input("Modified")
    if b is None:
        return

    spinner("Computing diff…", 0.3)
    diff = line_diff(a, b, state.CFG.diff_context)

    added   = sum(1 for d in diff if d["type"] == "+")
    removed = sum(1 for d in diff if d["type"] == "-")
    equal   = sum(1 for d in diff if d["type"] == "=")

    section("Diff Summary")
    row("Lines added",    clr(f"+{added}",   C.GREEN))
    row("Lines removed",  clr(f"-{removed}", C.RED))
    row("Lines unchanged", clr(str(equal),   C.DIM))

    section("Diff View")
    print(clr("  A=original  B=modified", C.DIM))
    print()
    print_diff(diff, state.CFG.diff_context)

    state.LAST_RESULT = {
        "diff": diff,
        "added": added,
        "removed": removed,
        "unchanged": equal,
        "timestamp": now_str(),
    }
