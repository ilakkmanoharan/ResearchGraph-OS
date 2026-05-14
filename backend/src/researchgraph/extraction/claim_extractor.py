from __future__ import annotations

import re

from researchgraph.graph.knowledge_graph import new_id
from researchgraph.models import Claim


_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


def heuristic_claims(source_id: str, citation: str, text: str, max_claims: int = 12) -> list[Claim]:
    """Extract simple declarative sentences as provisional claims (MVP, no LLM)."""
    cleaned = re.sub(r"\s+", " ", text).strip()
    parts = _SENTENCE_SPLIT.split(cleaned)
    claims: list[Claim] = []
    for p in parts:
        s = p.strip()
        if len(s) < 55:
            continue
        if s.lower().startswith(("http://", "https://", "www.")):
            continue
        if re.search(r"\d{4,}", s) and "estimated" not in s.lower():
            number_label = "observed"
        else:
            number_label = None
        claims.append(
            Claim(
                claim_id=new_id("claim"),
                claim_text=s[:500],
                source_id=source_id,
                citation=citation,
                claim_type="factual" if number_label else "conceptual",
                proof_tier="weak",
                number_label=number_label,
                confidence=0.45,
            )
        )
        if len(claims) >= max_claims:
            break
    return claims
