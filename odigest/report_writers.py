from __future__ import annotations

import csv
import json
import os
from typing import Dict, List

from .identity_constants import TOOL_NAME, VERSION
from .ui_helpers import now_str, ts_compact


def _ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def _save_json(data: Dict, out_dir: str) -> str:
    _ensure_dir(out_dir)
    path = os.path.join(out_dir, f"odigest_{ts_compact()}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return path


def _save_batch_csv(results: List[Dict], out_dir: str) -> str:
    _ensure_dir(out_dir)
    path   = os.path.join(out_dir, f"odigest_batch_{ts_compact()}.csv")
    fields = [
        "file", "chars", "words", "unique_words", "sentences", "lines",
        "paragraphs", "lexical_density", "entropy", "compression",
        "fre", "fk_grade", "fog", "smog", "language", "sentiment",
        "passive_count", "read_time", "md5",
    ]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in results:
            cn  = r.get("counts", {})
            st  = r.get("statistics", {})
            rl  = r.get("readability", {})
            rd  = r.get("reading", {})
            hh  = r.get("hashes", {})
            lng = r.get("language", {})
            sen = r.get("sentiment", {})
            pv  = r.get("passive_voice", {})
            w.writerow({
                "file":            r.get("_file", ""),
                "chars":           cn.get("characters_total", ""),
                "words":           cn.get("words", ""),
                "unique_words":    cn.get("unique_words", ""),
                "sentences":       cn.get("sentences", ""),
                "lines":           cn.get("lines", ""),
                "paragraphs":      cn.get("paragraphs", ""),
                "lexical_density": st.get("lexical_density_pct", ""),
                "entropy":         st.get("shannon_entropy", ""),
                "compression":     st.get("compression_ratio", ""),
                "fre":             rl.get("flesch_reading_ease", ""),
                "fk_grade":        rl.get("flesch_kincaid_grade", ""),
                "fog":             rl.get("gunning_fog", ""),
                "smog":            rl.get("smog_index", ""),
                "language":        lng.get("language", ""),
                "sentiment":       sen.get("label", ""),
                "passive_count":   pv.get("count", ""),
                "read_time":       rd.get("time", ""),
                "md5":             hh.get("md5", ""),
            })
    return path


def _save_text_report(r: Dict, out_dir: str) -> str:
    """Save a clean, color-stripped text report."""
    _ensure_dir(out_dir)
    path = os.path.join(out_dir, f"odigest_report_{ts_compact()}.txt")
    lines: List[str] = [
        f"{TOOL_NAME} {VERSION}  —  Text Analysis Report",
        f"Generated: {r.get('timestamp', now_str())}",
        "=" * 60,
    ]
    cn = r.get("counts", {})
    for k, v in cn.items():
        lines.append(f"  {k}: {v}")
    lines.append("")
    st = r.get("statistics", {})
    for k, v in st.items():
        lines.append(f"  {k}: {v}")
    lines.append("")
    rl = r.get("readability", {})
    for k, v in rl.items():
        lines.append(f"  {k}: {v}")
    lines.append("")
    hh = r.get("hashes", {})
    for k, v in hh.items():
        lines.append(f"  {k}: {v}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return path
