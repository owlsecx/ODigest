from __future__ import annotations

import re
from typing import List

_BE_FORMS = re.compile(
    r'\b(is|are|was|were|be|been|being|am)\s+'
    r'(\w+ed|built|done|given|known|made|said|seen|set|shown|'
    r'taken|told|used|written|found|born|kept|left|run|won|'
    r'begun|broken|chosen|driven|eaten|fallen|grown|hidden|'
    r'ridden|risen|shaken|spoken|stolen|struck|thrown|worn)\b',
    re.IGNORECASE
)


def detect_passive(text: str) -> List[str]:
    """Return list of passive-voice matches found in text."""
    return [m.group(0) for m in _BE_FORMS.finditer(text)]
