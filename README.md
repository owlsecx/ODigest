<h1 align="center">🦉 ODigest</h1>

<p align="center"><b>Deep Text Intelligence Engine</b><br/>
entropy · readability · IOC extraction · language · YARA-like rules · zero-width stego · Base64 hunting</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000" alt="Platform Linux"/>
  <img src="https://img.shields.io/badge/Category-OCore-0a0a0a?style=flat-square&labelColor=b30000" alt="Category OCore"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000" alt="License GPL-3.0-only"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/Deps-stdlib%20only-0a0a0a?style=flat-square&labelColor=b30000" alt="Deps stdlib only"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-1.0-0a0a0a?style=flat-square&labelColor=b30000" alt="Version 1.0"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/ODigest/releases/tag/v1.0"><b>⬇️ Download v1.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED USE ONLY** — Analyse only data you own or are authorised to examine. ODigest runs fully offline. Unauthorised use is illegal.

---

## 📌 Overview

> 🔓 **ODigest is fully open source.** The complete source code is published in this
> repository under the GNU GPL-3.0. Nothing is hidden: read it, build it, audit it.

ODigest takes any blob of text — a log, a source file, a leaked paste, a note —
and tells you everything measurable about it. It counts and tokenises, computes
Shannon entropy and compression ratio, scores readability six different ways
(Flesch, Flesch-Kincaid, Gunning Fog, SMOG, Coleman-Liau, ARI), extracts IOCs
and data patterns (IPs, emails, URLs, hashes, CVEs, JWTs, Bitcoin, UUIDs…),
guesses the language, matches YARA-like rule sets, hunts zero-width steganography
and embedded Base64 blobs, and scores the result for triage priority.

---

## 💭 Why I built this

When a file lands on my desk during triage I want one pass that answers
"what is this?" — how random is it, what language, what readable grade, what
IOCs hide inside, is anything smuggled in zero-width characters, and how risky
does that make it. Stringing together `ent`, a readability script, a regex
grep and a base64 decoder every time was tedious, so I folded all of it into one
standard-library tool that works offline and exports clean JSON/CSV/TXT. That's
ODigest.

---

## ✨ Features

- **Full analysis** — counts, entropy, compression, readability (6 indices), TTR, lexical density, sentiment & passive-voice heuristics, top chars/words/bigrams/trigrams, hashes
- **Pattern / IOC extraction** — IPv4/IPv6, CIDR, MAC, email, URL, domain, MD5/SHA1/SHA256/SHA512, CVE, port, dates, UUID, phone, Bitcoin, JWT, registry keys, Base64
- **Stego hunter** — zero-width / invisible Unicode, ZWSP bit-decode, script-mix check
- **Base64 blob hunter** and **IOC risk scorer** (triage verdict)
- **YARA-like rules** — built-in + custom keyword/regex sets (`any`/`all`)
- **Compare & diff** — Jaccard + cosine + LCS similarity, line-level diff engine
- **N-gram analyzer**, **language guesser**, **cipher/encoding detector**
- **Batch mode** over a folder, with **JSON / CSV / TXT** export
- Interactive menu **+** non-interactive CLI

---

## ⚙️ Requirements

- **Linux**
- Prebuilt binary: no Python needed
- From source: Python 3.8+ (standard library only)

---

## 📥 Install / Download

**Prebuilt Linux x86-64 binary** — download `ODigest` from the
[v1.0 release](https://github.com/owlsecx/ODigest/releases/tag/v1.0):

```bash
chmod +x ODigest
./ODigest --help
```

**From source:**

```bash
git clone https://github.com/owlsecx/ODigest.git
cd ODigest
python3 -m odigest --help        # run in place
pip install .                  # or install the `ODigest` command
```

---

## 🚀 Usage

```bash
ODigest                             # interactive menu
ODigest --file notes.txt            # analyse one file
ODigest --file notes.txt --json     # raw JSON to stdout
ODigest --batch ./corpus            # batch a folder → CSV
ODigest --patterns dump.log         # extract IOCs / patterns
ODigest --stego message.txt         # hunt zero-width stego
ODigest --b64hunt blob.txt          # find & decode Base64 blobs
ODigest --ioc-score report.txt      # score IOCs for triage
ODigest --version
```

`--help` lists every option.

---

## 🗂️ Project layout

A Python package (`odigest/`):

```
LICENSE
README.md
pyproject.toml
.gitignore
ODigest.desktop
odigest/
odigest/__init__.py
odigest/__main__.py
odigest/analysis_pipeline.py
odigest/banner.py
odigest/base64_hunter.py
odigest/cipher_detector.py
odigest/cli_non_interactive_mode.py
odigest/config.py
odigest/diff_engine.py
odigest/entry_point.py
odigest/hashing.py
odigest/help.py
odigest/identity_constants.py
odigest/input_helpers.py
odigest/interactive_analysis.py
odigest/interactive_compare.py
odigest/interactive_patterns.py
odigest/interactive_session.py
odigest/interactive_stego.py
odigest/interactive_text_tools.py
odigest/ioc_scoring.py
odigest/language_guesser.py
odigest/main_menu.py
odigest/metrics_engine.py
odigest/nlp_tokenizers.py
odigest/passive_voice.py
odigest/pattern_extraction.py
odigest/report_writers.py
odigest/result_display.py
odigest/sentiment.py
odigest/session_state.py
odigest/stego_detection.py
odigest/terminal_colour_system.py
odigest/text_similarity.py
odigest/ui_helpers.py
odigest/yara_rules.py
```

---

## 🔍 Transparency

ODigest is fully open source: the complete code is in this repository, so you can read
exactly what it does. **No telemetry, no analytics, no licence check-in.** It uses only the Python standard library.
Verify it yourself — read the source.

Release signing, GPL compliance and vulnerability reporting:
[**TRUST.md**](https://github.com/owlsecx/owl-os/blob/main/TRUST.md)

---

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/ODigest/issues). Pull requests are welcome.

---

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

🔗 [owlsec.org](https://owlsec.org)

---

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC

Released under the [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
