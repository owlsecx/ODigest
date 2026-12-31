from __future__ import annotations

import re
from typing import Dict, List

_PATTERNS: Dict[str, "re.Pattern"] = {
    "IPv4":         re.compile(
        r'\b(?:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}'
        r'(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\b'),
    "IPv6":         re.compile(
        r'(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}|'
        r'(?:[0-9a-fA-F]{1,4}:){1,7}:|'
        r':(?::[0-9a-fA-F]{1,4}){1,7}'),
    "CIDR":         re.compile(
        r'\b(?:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}'
        r'(?:25[0-5]|2[0-4]\d|[01]?\d\d?)/\d{1,2}\b'),
    "MAC":          re.compile(
        r'\b(?:[0-9A-Fa-f]{2}[:\-]){5}[0-9A-Fa-f]{2}\b'),
    "Email":        re.compile(
        r'\b[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}\b'),
    "URL":          re.compile(
        r'https?://[^\s\'"<>\]\[}{\\]+'),
    "Domain":       re.compile(
        r'\b(?:[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)'
        r'+(?:com|org|net|io|gov|edu|uk|de|fr|ru|cn|jp|me|info|biz|co)\b'),
    "MD5":          re.compile(r'\b[0-9a-fA-F]{32}\b'),
    "SHA1":         re.compile(r'\b[0-9a-fA-F]{40}\b'),
    "SHA256":       re.compile(r'\b[0-9a-fA-F]{64}\b'),
    "SHA512":       re.compile(r'\b[0-9a-fA-F]{128}\b'),
    "CVE":          re.compile(r'CVE-\d{4}-\d{4,7}', re.IGNORECASE),
    "Port":         re.compile(r'(?:port\s*[:=]?\s*|:)(\d{1,5})\b', re.IGNORECASE),
    "Date_ISO":     re.compile(r'\b\d{4}[-/]\d{2}[-/]\d{2}\b'),
    "Date_US":      re.compile(r'\b(?:0?[1-9]|1[012])[/-](?:0?[1-9]|[12]\d|3[01])[/-]\d{2,4}\b'),
    "UUID":         re.compile(
        r'\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}'
        r'-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b'),
    "Phone":        re.compile(
        r'(?<![\w.\-/:+])(?:'
        r'\+\d{1,3}(?:[ .\-]?\(?\d{1,4}\)?){2,5}'
        r'|\(\d{2,4}\)[ .\-]?\d{3,4}[ .\-]?\d{3,4}'
        r'|0\d{1,3}[ \-]\d{3,4}[ \-]?\d{3,4}'
        r'|0\d{8,10}'
        r'|\d{3}[ .\-]\d{3}[ .\-]\d{4}'
        r')(?![\w\-/])'),
    "Bitcoin":      re.compile(r'\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b'),
    "JWT":          re.compile(r'\bey[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\b'),
    "WinRegistry":  re.compile(
        r'\bHK(?:EY_LOCAL_MACHINE|EY_CURRENT_USER|LM|CU|CR)'
        r'(?:\\[^\\"\s]+)+\b', re.IGNORECASE),
    "Base64":       re.compile(r'(?:[A-Za-z0-9+/]{4}){3,}(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?'),
    "HexBlob":      re.compile(r'\b(?:0x)?[0-9a-fA-F]{8,}\b'),
}


def extract_patterns(text: str, max_each: int = 50) -> Dict[str, List[str]]:
    """Extract all known IOC and data patterns from text."""
    results: Dict[str, List[str]] = {}
    for name, pat in _PATTERNS.items():
        matches = list({m if isinstance(m, str) else m.group(0)
                        for m in pat.finditer(text)})
        if matches:
            results[name] = sorted(matches)[:max_each]
    return results
