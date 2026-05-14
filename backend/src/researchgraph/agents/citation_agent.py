from __future__ import annotations

from dataclasses import dataclass

from researchgraph.models import Claim


@dataclass
class CitationReport:
    supported: list[str]
    flagged: list[str]


def verify_claims(claims: list[Claim]) -> CitationReport:
    supported: list[str] = []
    flagged: list[str] = []
    for c in claims:
        if not c.source_id:
            flagged.append(f"[{c.claim_id}] Missing source_id — {c.claim_text[:120]}")
        elif c.proof_tier == "weak":
            flagged.append(f"[{c.claim_id}] Weak proof tier — verify in source: {c.citation}")
        else:
            supported.append(f"[{c.claim_id}] Linked to {c.source_id} — {c.citation}")
    return CitationReport(supported=supported, flagged=flagged)
