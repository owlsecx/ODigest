from __future__ import annotations

from typing import Dict, List, Optional

from .config import ODigestConfig

# Shared, process-wide state. Modules read CFG freely and reassign
# LAST_RESULT / SESSION_HISTORY via `session_state.LAST_RESULT = ...`.

CFG: ODigestConfig = ODigestConfig()

LAST_RESULT: Optional[Dict] = None

SESSION_HISTORY: List[Dict] = []
