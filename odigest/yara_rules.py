from __future__ import annotations

import re
from typing import Any, Dict, List, Tuple


class YaraRule:
    """Minimal YARA-like rule: name + list of conditions (keyword/regex)."""
    def __init__(self, name: str, conditions: List[str],
                 mode: str = "any") -> None:
        self.name       = name
        self.conditions = conditions
        self.mode       = mode.lower()   # "any" | "all"
        self._compiled  = [re.compile(c, re.IGNORECASE) for c in conditions]

    def match(self, text: str) -> Tuple[bool, List[str]]:
        hits: List[str] = []
        for cond, pat in zip(self.conditions, self._compiled):
            if pat.search(text):
                hits.append(cond)
        if self.mode == "all":
            matched = len(hits) == len(self.conditions)
        else:
            matched = len(hits) > 0
        return matched, hits


_BUILTIN_RULES: List[YaraRule] = [
    YaraRule("Malware IOC",
             [r"malware", r"ransomware", r"trojan", r"botnet", r"C2",
              r"command.and.control", r"payload", r"dropper"], "any"),
    YaraRule("Credential Dump",
             [r"password", r"passwd", r"credential", r"secret",
              r"api.?key", r"token", r"auth"], "any"),
    YaraRule("SQL Injection Patterns",
             [r"union\s+select", r"or\s+1\s*=\s*1", r"drop\s+table",
              r"insert\s+into", r"xp_cmdshell"], "any"),
    YaraRule("XSS Vectors",
             [r"<script", r"javascript:", r"onerror\s*=",
              r"onload\s*=", r"eval\("], "any"),
    YaraRule("Threat Intelligence",
             [r"CVE-\d{4}-\d+", r"exploit", r"vulnerability",
              r"zero.?day", r"proof.?of.?concept"], "any"),
    YaraRule("PII Indicators",
             [r"\bSSN\b", r"social\s+security", r"date\s+of\s+birth",
              r"passport", r"credit\s+card"], "any"),
    YaraRule("Sensitive Keywords",
             [r"confidential", r"classified", r"top.?secret",
              r"internal.?only", r"restricted"], "any"),
    YaraRule("Network Reconnaissance",
             [r"nmap", r"masscan", r"port.?scan", r"traceroute",
              r"whois", r"dns.?lookup", r"subnet"], "any"),
]


def run_yara_rules(text: str,
                   rules: List[YaraRule]) -> List[Dict[str, Any]]:
    results = []
    for rule in rules:
        matched, hits = rule.match(text)
        if matched:
            results.append({
                "rule":  rule.name,
                "mode":  rule.mode,
                "hits":  hits,
                "count": len(hits),
            })
    return results
