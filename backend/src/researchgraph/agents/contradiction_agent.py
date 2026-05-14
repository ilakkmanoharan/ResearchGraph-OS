from __future__ import annotations

import re
from dataclasses import dataclass

from researchgraph.graph.knowledge_graph import new_id
from researchgraph.models import Claim, Contradiction


_NEG = re.compile(r"\b(no|not|never|cannot|doesn't|don't|lack|without|unlikely|false)\b", re.I)


@dataclass
class ContradictionResult:
    contradictions: list[Contradiction]


def _tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z]{4,}", text.lower())}


def detect_contradictions(claims: list[Claim]) -> ContradictionResult:
    """Very small MVP: token overlap + opposing polarity cue words."""
    out: list[Contradiction] = []
    active = [c for c in claims if c.status == "active"]
    for i, a in enumerate(active):
        ta = _tokens(a.claim_text)
        na = bool(_NEG.search(a.claim_text))
        for b in active[i + 1 :]:
            if a.source_id == b.source_id:
                continue
            tb = _tokens(b.claim_text)
            nb = bool(_NEG.search(b.claim_text))
            inter = ta & tb
            if len(inter) < 8:
                continue
            if na ^ nb:
                desc = (
                    f"Overlapping vocabulary ({', '.join(sorted(inter)[:8])}) "
                    f"with differing polarity between {a.claim_id} and {b.claim_id}."
                )
                out.append(
                    Contradiction(
                        contradiction_id=new_id("con"),
                        claim_a=a.claim_id,
                        claim_b=b.claim_id,
                        description=desc,
                        severity="medium",
                        requires_human_review=True,
                    )
                )
            if len(out) >= 25:
                return ContradictionResult(contradictions=out)
    return ContradictionResult(contradictions=out)
