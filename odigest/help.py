from __future__ import annotations

from .identity_constants import TOOL_NAME, VERSION
from .terminal_colour_system import C, clr, strip_ansi, term_width


def show_help() -> None:
    w = min(term_width(), 72)
    border = clr("║", C.CYAN)
    TL = clr("╔" + "═" * (w - 2) + "╗", C.CYAN)
    ML = clr("╠" + "═" * (w - 2) + "╣", C.CYAN)
    BL = clr("╚" + "═" * (w - 2) + "╝", C.CYAN)
    inner = w - 2

    def hdr(text: str) -> None:
        pad = inner - len(text)
        print(border + clr(text, C.BOLD + C.WHITE) + " " * max(pad, 0) + border)

    def item(text: str, indent: int = 2) -> None:
        prefix = " " * indent
        raw = prefix + strip_ansi(text)
        pad = inner - len(raw)
        print(border + prefix + text + " " * max(pad, 0) + border)

    def sep() -> None:
        print(border + " " * inner + border)

    print()
    print(TL)
    hdr(f"  {TOOL_NAME} {VERSION}  —  Help & Usage Reference")
    print(ML)
    sep()
    item(clr("MODES", C.YELLOW + C.BOLD))
    item(clr("[1]", C.GREEN) + "  Analyze Text        Paste or type text for full analysis")
    item(clr("[2]", C.CYAN)  + "  Analyze File        Load any text file (.txt/.log/.md/.py)")
    item(clr("[3]", C.YELLOW) + "  Batch Analyze       Analyze all text files in a folder")
    item(clr("[4]", C.MAGENTA) + "  Extract Patterns    IPs, emails, URLs, hashes, CVEs, dates")
    item(clr("[5]", C.ORANGE) + "  Compare Texts       Jaccard + cosine + LCS similarity")
    item(clr("[6]", C.BLUE)   + "  Diff Engine         Line-level diff between two texts")
    item(clr("[7]", C.GREEN)  + "  YARA Rules          Match custom keyword/regex rule sets")
    item(clr("[8]", C.CYAN)   + "  N-gram Analyzer     Custom n-gram frequency analysis")
    item(clr("[9]", C.YELLOW) + "  Language Guesser    Heuristic natural language detection")
    item(clr("[10]", C.MAGENTA) + "  Cipher Detector     Detect Base64, hex, rot13, etc.")
    item(clr("[L]", C.BLUE)   + "  Last Results        View previous analysis output")
    item(clr("[E]", C.WHITE)  + "  Export              Save report as JSON / CSV / TXT")
    item(clr("[S]", C.WHITE)  + "  Settings            Configure analysis parameters")
    sep()
    item(clr("METRICS", C.YELLOW + C.BOLD))
    item("Shannon entropy · Flesch reading ease · Flesch-Kincaid grade")
    item("TTR · Gunning Fog · SMOG index · Coleman-Liau · ARI")
    item("Avg sentence/word length · Lexical density · Compression ratio")
    item("Top-N chars/words/bigrams/trigrams · Stopword filtering")
    item("Sentiment polarity heuristic · Passive voice detection")
    sep()
    item(clr("PATTERNS DETECTED", C.YELLOW + C.BOLD))
    item("IPv4 / IPv6 · Emails · URLs · MD5 / SHA1 / SHA256 / SHA512")
    item("CVE identifiers · MAC addresses · CIDR ranges · Ports")
    item("Dates (ISO, US, EU) · Bitcoin addresses · UUIDs · Phone numbers")
    item("Credit card patterns · JWT tokens · Windows registry keys")
    sep()
    item(clr("OUTPUT FILES", C.YELLOW + C.BOLD))
    item("odigest_<ts>.json      Full analysis report")
    item("odigest_batch_<ts>.csv Batch summary table")
    item("odigest_report_<ts>.txt Human-readable text report")
    sep()
    item(clr("CLI FLAGS", C.YELLOW + C.BOLD))
    item("--file <path>          Analyze a file non-interactively")
    item("--batch <folder>       Batch analyze a folder")
    item("--patterns <path>      Extract patterns from file")
    item("--no-color             Disable ANSI colors")
    item("--json                 Output raw JSON to stdout")
    sep()
    print(BL)
    print()
