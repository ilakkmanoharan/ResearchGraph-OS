from __future__ import annotations

import re

from researchgraph.graph.knowledge_graph import new_id
from researchgraph.models import Entity


_CAP_PHRASE = re.compile(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\b")


def heuristic_entities(text: str, source_id: str, claim_ids: list[str], max_entities: int = 16) -> list[Entity]:
    found: dict[str, str] = {}
    for m in _CAP_PHRASE.finditer(text[:8000]):
        name = m.group(1).strip()
        if len(name) < 4 or len(name) > 80:
            continue
        found[name.lower()] = name
        if len(found) >= max_entities:
            break

    entities: list[Entity] = []
    for name in found.values():
        entities.append(
            Entity(
                entity_id=new_id("ent"),
                name=name,
                entity_type="concept",
                related_claims=list(claim_ids[:6]),
                related_sources=[source_id],
            )
        )
    return entities
