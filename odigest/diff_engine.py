from __future__ import annotations

from typing import Any, Dict, List, Set

from .terminal_colour_system import C, clr


def line_diff(text_a: str, text_b: str,
              context: int = 3) -> List[Dict[str, Any]]:
    """Simple unified-diff-like comparison (no stdlib difflib required)."""
    lines_a = text_a.splitlines()
    lines_b = text_b.splitlines()
    diff: List[Dict[str, Any]] = []

    # Build a simple LCS matrix on lines
    m, n = len(lines_a), len(lines_b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m - 1, -1, -1):
        for j in range(n - 1, -1, -1):
            if lines_a[i] == lines_b[j]:
                dp[i][j] = dp[i + 1][j + 1] + 1
            else:
                dp[i][j] = max(dp[i + 1][j], dp[i][j + 1])

    i = j = 0
    while i < m or j < n:
        if i < m and j < n and lines_a[i] == lines_b[j]:
            diff.append({"type": "=", "line_a": i + 1, "line_b": j + 1,
                         "text": lines_a[i]})
            i += 1; j += 1
        elif j < n and (i >= m or dp[i + 1][j] >= dp[i][j + 1]):
            diff.append({"type": "+", "line_b": j + 1, "text": lines_b[j]})
            j += 1
        else:
            diff.append({"type": "-", "line_a": i + 1, "text": lines_a[i]})
            i += 1

    return diff


def print_diff(diff: List[Dict[str, Any]], context: int = 3) -> None:
    """Print diff with ANSI coloring and context lines."""
    changed_indices = {
        idx for idx, d in enumerate(diff) if d["type"] != "="
    }
    show_indices: Set[int] = set()
    for ci in changed_indices:
        for offset in range(-context, context + 1):
            if 0 <= ci + offset < len(diff):
                show_indices.add(ci + offset)

    last_shown = -2
    for idx, d in enumerate(diff):
        if idx not in show_indices:
            continue
        if idx > last_shown + 1 and last_shown >= 0:
            print(clr(f"  @@ ... {idx - last_shown - 1} lines skipped @@ ", C.DIM))
        t    = d["type"]
        text = d.get("text", "")
        la   = str(d.get("line_a", "")).rjust(4)
        lb   = str(d.get("line_b", "")).rjust(4)
        if t == "=":
            print(clr(f"  {la}│{lb}  {text}", C.DIM))
        elif t == "+":
            print(clr(f"  {'':4}│{lb}+ {text}", C.GREEN))
        else:
            print(clr(f"  {la}│{'':4}- {text}", C.RED))
        last_shown = idx
