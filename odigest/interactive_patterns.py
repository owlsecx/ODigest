from __future__ import annotations

from typing import List

from . import session_state as state
from .banner import banner
from .input_helpers import _prompt, _prompt_bool, _read_input
from .pattern_extraction import extract_patterns
from .report_writers import _save_json
from .terminal_colour_system import C, clr
from .ui_helpers import (clear, nfo, now_str, ok, print_header, section,
                        spinner, warn)
from .yara_rules import YaraRule, _BUILTIN_RULES, run_yara_rules


def module_extract_patterns() -> None:
    clear(); banner()
    print_header("Extract IOC & Data Patterns")

    text = _read_input()
    if text is None:
        return

    spinner("Scanning for patterns…", 0.4)
    patterns = extract_patterns(text, state.CFG.max_patterns)

    if not patterns:
        warn("No known patterns found in text."); return

    state.LAST_RESULT = {"patterns": patterns, "timestamp": now_str()}

    total_found = sum(len(v) for v in patterns.values())
    nfo(f"Found {total_found} match(es) across {len(patterns)} category/ies")

    for ptype, matches in sorted(patterns.items()):
        section(f"{ptype}  ({len(matches)} found)")
        for m in matches[:20]:
            print("  " + clr("│", C.YELLOW) + "  " +
                  clr(str(m)[:80], C.GREEN))
        if len(matches) > 20:
            nfo(f"… {len(matches)-20} more — see saved report")

    if state.CFG.save_json:
        p = _save_json(state.LAST_RESULT, state.CFG.output_dir)
        ok(f"JSON saved: {p}")


def module_yara_rules() -> None:
    clear(); banner()
    print_header("YARA-Like Rule Matcher")
    print()

    nfo(f"Loaded {len(_BUILTIN_RULES)} built-in rules.")
    print()

    add_custom = _prompt_bool("Add a custom rule?", False)
    custom_rules = list(_BUILTIN_RULES)

    if add_custom:
        rname = _prompt("Rule name", "CustomRule")
        nfo("Enter conditions (keywords or regex), one per line. End with '---':")
        conds: List[str] = []
        while True:
            try:
                c = input(clr("  > ", C.DIM)).strip()
            except EOFError:
                break
            if c == "---":
                break
            if c:
                conds.append(c)
        if conds:
            mode = _prompt("Match mode [any/all]", "any")
            custom_rules.append(YaraRule(rname, conds, mode))
            ok(f"Rule '{rname}' added with {len(conds)} condition(s).")

    print()
    nfo("Enter text to scan:")
    text = _read_input()
    if text is None:
        return

    spinner("Running rules…", 0.4)
    hits = run_yara_rules(text, custom_rules)

    if not hits:
        ok("No rules matched.")
    else:
        section(f"Rule Matches  ({len(hits)} rule(s) fired)")
        for hit in hits:
            print("  " + clr("│", C.RED) + "  " +
                  clr("[MATCH]", C.RED + C.BOLD) + "  " +
                  clr(hit["rule"], C.WHITE) +
                  clr(f"  ({hit['count']} pattern(s))", C.DIM))
            for h in hit["hits"]:
                print("  " + clr("│", C.RED) + "     " + clr(h, C.YELLOW))

    state.LAST_RESULT = {"yara_hits": hits, "timestamp": now_str()}
    if state.CFG.save_json and hits:
        p = _save_json(state.LAST_RESULT, state.CFG.output_dir)
        ok(f"JSON saved: {p}")
