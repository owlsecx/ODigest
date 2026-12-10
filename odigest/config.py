from __future__ import annotations

from typing import Tuple


class ODigestConfig:
    """Runtime configuration, mutable via the Settings menu."""
    def __init__(self) -> None:
        self.top_n:          int  = 10
        self.wpm:            int  = 200
        self.filter_stop:    bool = True
        self.output_dir:     str  = "odigest_results"
        self.save_json:      bool = True
        self.bar_width:      int  = 30
        self.ngram_n:        int  = 2
        self.max_patterns:   int  = 50
        self.batch_exts:     Tuple[str, ...] = (
            ".txt", ".log", ".md", ".csv", ".json",
            ".xml", ".html", ".htm", ".py", ".sh",
            ".yaml", ".yml", ".ini", ".conf", ".rst",
        )
        self.diff_context:   int  = 3
        self.sentiment:      bool = True
        self.passive_detect: bool = True
