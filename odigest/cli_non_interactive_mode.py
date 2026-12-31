from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from . import session_state as state
from .analysis_pipeline import analyze_text
from .pattern_extraction import extract_patterns
from .report_writers import _save_batch_csv
from .result_display import print_result
from .ui_helpers import print_header


def cli_analyze_file(path: str, as_json: bool = False) -> None:
    if not os.path.isfile(path):
        print(f"[ERROR] File not found: {path}", file=sys.stderr)
        sys.exit(1)
    text   = Path(path).read_text(encoding="utf-8", errors="ignore")
    result = analyze_text(text, state.CFG)
    result["_file"] = os.path.basename(path)
    if as_json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print_header(f"Analysis: {os.path.basename(path)}")
        print_result(result, state.CFG)


def cli_batch(folder: str, as_json: bool = False) -> None:
    if not os.path.isdir(folder):
        print(f"[ERROR] Directory not found: {folder}", file=sys.stderr)
        sys.exit(1)
    files = sorted(
        p for p in Path(folder).rglob("*")
        if p.is_file() and p.suffix.lower() in state.CFG.batch_exts
    )
    results = []
    for fp in files:
        try:
            text = fp.read_text(encoding="utf-8", errors="ignore")
            r    = analyze_text(text, state.CFG)
            r["_file"] = fp.name
            results.append(r)
        except Exception as e:
            results.append({"_file": fp.name, "error": str(e)})

    if as_json:
        print(json.dumps({"batch": results}, indent=2, ensure_ascii=False))
    else:
        csv_path = _save_batch_csv(results, state.CFG.output_dir)
        print(f"[OK] CSV saved: {csv_path}")


def cli_patterns(path: str, as_json: bool = False) -> None:
    if not os.path.isfile(path):
        print(f"[ERROR] File not found: {path}", file=sys.stderr)
        sys.exit(1)
    text     = Path(path).read_text(encoding="utf-8", errors="ignore")
    patterns = extract_patterns(text)
    if as_json:
        print(json.dumps(patterns, indent=2))
    else:
        for ptype, matches in patterns.items():
            print(f"\n  [{ptype}]")
            for m in matches:
                print(f"    {m}")
