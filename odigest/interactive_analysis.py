from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Dict, List

from . import session_state as state
from .analysis_pipeline import analyze_text
from .banner import banner
from .input_helpers import _prompt, _read_input
from .report_writers import _save_batch_csv, _save_json
from .result_display import print_result
from .terminal_colour_system import C, clr
from .ui_helpers import (clear, err, nfo, ok, print_header, section, spinner,
                        warn, _progress_bar)
from .yara_rules import _BUILTIN_RULES, run_yara_rules


def module_analyze_text() -> None:
    clear(); banner()
    print_header("Analyze Text")

    text = _read_input()
    if text is None:
        return

    spinner("Running analysis pipeline…", 0.5)
    result = analyze_text(text, state.CFG)
    state.LAST_RESULT = result
    state.SESSION_HISTORY.append(result)

    print_header("Analysis Report")
    print_result(result, state.CFG)

    # YARA scan
    yara_hits = run_yara_rules(text, _BUILTIN_RULES)
    if yara_hits:
        section("YARA Rule Matches")
        for hit in yara_hits:
            print("  " + clr("│", C.RED) + "  " +
                  clr("[MATCH]", C.RED + C.BOLD) + "  " +
                  clr(hit["rule"], C.WHITE) +
                  clr(f"  ({hit['count']} hit(s))", C.DIM))

    if state.CFG.save_json:
        p = _save_json(result, state.CFG.output_dir)
        ok(f"JSON saved: {p}")


def module_analyze_file() -> None:
    clear(); banner()
    print_header("Analyze File")
    print()

    path = _prompt("File path")
    if not path or not os.path.isfile(path):
        err("File not found."); return

    try:
        text = Path(path).read_text(encoding="utf-8", errors="ignore")
    except Exception as e:
        err(f"Cannot read file: {e}"); return

    spinner("Analyzing file…", 0.5)
    result          = analyze_text(text, state.CFG)
    result["_file"] = os.path.basename(path)
    result["_path"] = str(path)
    state.LAST_RESULT = result
    state.SESSION_HISTORY.append(result)

    print_header("Analysis Report")
    nfo(f"File : {path}  ({os.path.getsize(path):,} bytes)")
    print_result(result, state.CFG)

    if state.CFG.save_json:
        p = _save_json(result, state.CFG.output_dir)
        ok(f"JSON saved: {p}")


def module_batch() -> None:
    clear(); banner()
    print_header("Batch Analyze")
    print()

    folder = _prompt("Folder path")
    if not folder or not os.path.isdir(folder):
        err("Directory not found."); return

    files = sorted(
        p for p in Path(folder).rglob("*")
        if p.is_file() and p.suffix.lower() in state.CFG.batch_exts
    )
    if not files:
        warn("No text files found."); return

    nfo(f"Found {len(files)} file(s) — scanning…")
    print()

    results: List[Dict] = []
    for idx, fp in enumerate(files, 1):
        fname = fp.name
        sys.stdout.write(f"\r  {_progress_bar(idx, len(files))}  ")
        sys.stdout.flush()
        try:
            text = fp.read_text(encoding="utf-8", errors="ignore")
            r    = analyze_text(text, state.CFG)
            r["_file"] = fname
            r["_path"] = str(fp)
            results.append(r)
        except Exception as e:
            results.append({"_file": fname, "error": str(e)})

    print()
    print()

    for r in results:
        if "error" in r:
            err(f"{r['_file'][:44].ljust(46)}  ERROR: {r['error']}")
        else:
            cn  = r["counts"]
            st  = r["statistics"]
            lng = r.get("language", {}).get("language", "?")
            ok(f"{r['_file'][:30].ljust(32)}  "
               f"words={cn['words']:6d}  "
               f"ent={st['shannon_entropy']:.3f}  "
               f"lang={lng}")

    state.LAST_RESULT = {"batch": results}

    if results:
        csv_path = _save_batch_csv(results, state.CFG.output_dir)
        ok(f"CSV saved: {csv_path}")
        if state.CFG.save_json:
            for r in results:
                if "error" not in r:
                    _save_json(r, state.CFG.output_dir)
