from __future__ import annotations

from dataclasses import dataclass

from researchgraph.models import Claim


@dataclass
class SkepticNotes:
    challenges: list[str]


def challenge_claims(claims: list[Claim]) -> SkepticNotes:
    notes: list[str] = []
    for c in claims[:30]:
        if c.confidence < 0.55:
            notes.append(f"Low confidence ({c.confidence:.2f}): {c.claim_text[:160]}")
        if c.proof_tier == "weak":
            notes.append(f"Heuristic extraction only — treat as hypothesis: {c.claim_text[:160]}")
    if not notes:
        notes.append("No obvious weak claims flagged by heuristics — human review still required for external use.")
    return SkepticNotes(challenges=notes[:20])
