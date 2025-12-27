from __future__ import annotations
import re
from dataclasses import dataclass
from typing import Dict, List
from finnie.utils.logger import log

DISCLAIMER = (
    "Note: This is educational information, not financial advice. "
    "No recommendations or guarantees are being made."
)

FLAG_PATTERNS = [
    r"\bguarantee(d|s)?\b",
    r"\bno risk\b",
    r"\b(ensure|ensured|ensures)\b\s+\w+",
    r"\bwill\s+(double|triple|skyrocket|moon)\b",
    r"\bbest stock\b",
]

@dataclass
class ComplianceResult:
    content: str
    flags: List[str]
    disclaimer_added: bool

class ComplianceGuardAgent:
    name = "ComplianceGuardAgent"

    def review(self, text: str) -> ComplianceResult:
        flags: List[str] = []
        for pat in FLAG_PATTERNS:
            if re.search(pat, text, flags=re.IGNORECASE):
                flags.append(pat)

        out = text.strip()
        disclaimer_added = False
        if DISCLAIMER.lower() not in out.lower():
            out = out.rstrip() + "\n\n" + DISCLAIMER
            disclaimer_added = True

        if flags:
            log.warning(f"[{self.name}] Flags matched: {flags}")
        if disclaimer_added:
            log.info(f"[{self.name}] Disclaimer appended.")
        else:
            log.debug(f"[{self.name}] Disclaimer already present.")

        return ComplianceResult(content=out, flags=flags, disclaimer_added=disclaimer_added)
