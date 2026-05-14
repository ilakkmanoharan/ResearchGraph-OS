from __future__ import annotations

import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from researchgraph.config import settings
from researchgraph.models import Claim, Contradiction, Entity, Source


def _read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:10]}"


class KnowledgeGraph:
    def __init__(self, root: Path | None = None) -> None:
        self.root = Path(root or settings.memory_root)
        self.kg = self.root / "knowledge-graph"
        self.entities_path = self.kg / "entities.json"
        self.claims_path = self.kg / "claims.json"
        self.relationships_path = self.kg / "relationships.json"
        self.contradictions_path = self.kg / "contradictions.json"
        self.graph_path = self.kg / "graph.json"

    def load_sources_index(self) -> list[dict[str, Any]]:
        summaries_dir = self.root / "extracted" / "source-summaries"
        if not summaries_dir.exists():
            return []
        out: list[dict[str, Any]] = []
        for p in sorted(summaries_dir.glob("*.json")):
            out.append(json.loads(p.read_text(encoding="utf-8")))
        return out

    def load_entities(self) -> list[Entity]:
        raw = _read_json(self.entities_path, [])
        return [Entity.model_validate(x) for x in raw]

    def load_claims(self) -> list[Claim]:
        raw = _read_json(self.claims_path, [])
        return [Claim.model_validate(x) for x in raw]

    def load_contradictions(self) -> list[Contradiction]:
        raw = _read_json(self.contradictions_path, [])
        return [Contradiction.model_validate(x) for x in raw]

    def save_entities(self, entities: list[Entity]) -> None:
        _write_json(self.entities_path, [e.model_dump() for e in entities])

    def save_claims(self, claims: list[Claim]) -> None:
        _write_json(self.claims_path, [c.model_dump() for c in claims])

    def save_contradictions(self, items: list[Contradiction]) -> None:
        _write_json(self.contradictions_path, [c.model_dump() for c in items])

    def upsert_source_summary(self, source: Source) -> Path:
        path = self.root / "extracted" / "source-summaries" / f"{source.source_id}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        _write_json(path, source.model_dump())
        return path

    def append_claims(self, new_claims: list[Claim]) -> None:
        existing = self.load_claims()
        by_text = {(c.claim_text.strip().lower(), c.source_id): c for c in existing}
        for c in new_claims:
            key = (c.claim_text.strip().lower(), c.source_id)
            if key not in by_text:
                by_text[key] = c
        self.save_claims(list(by_text.values()))
        self._refresh_graph_index()

    def append_entities(self, new_entities: list[Entity]) -> None:
        existing = self.load_entities()
        by_name = {e.name.strip().lower(): e for e in existing}
        for e in new_entities:
            by_name[e.name.strip().lower()] = e
        self.save_entities(list(by_name.values()))
        self._refresh_graph_index()

    def append_contradictions(self, items: list[Contradiction]) -> None:
        existing = self.load_contradictions()
        seen = {tuple(sorted((c.claim_a, c.claim_b))) for c in existing}
        merged = list(existing)
        for c in items:
            key = tuple(sorted((c.claim_a, c.claim_b)))
            if key not in seen:
                merged.append(c)
                seen.add(key)
        self.save_contradictions(merged)
        self._refresh_graph_index()

    def _refresh_graph_index(self) -> None:
        entities = self.load_entities()
        claims = self.load_claims()
        contradictions = self.load_contradictions()
        rels = _read_json(self.relationships_path, [])
        payload = {
            "version": 1,
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "entity_ids": [e.entity_id for e in entities],
            "claim_ids": [c.claim_id for c in claims],
            "relationship_ids": [r.get("relationship_id") for r in rels if isinstance(r, dict)],
            "contradiction_ids": [c.contradiction_id for c in contradictions],
        }
        _write_json(self.graph_path, payload)

    def claims_for_sources(self, source_ids: set[str]) -> list[Claim]:
        return [c for c in self.load_claims() if c.source_id in source_ids and c.status == "active"]

    def slugify_topic(self, topic: str) -> str:
        s = topic.lower()
        s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
        return s[:80] or "document"
