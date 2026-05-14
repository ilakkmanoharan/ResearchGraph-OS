from __future__ import annotations

import json
from pathlib import Path

from researchgraph.config import settings
from researchgraph.extraction.claim_extractor import heuristic_claims
from researchgraph.extraction.entity_extractor import heuristic_entities
from researchgraph.extraction.metadata_extractor import enrich_metadata
from researchgraph.graph.knowledge_graph import KnowledgeGraph
from researchgraph.models import IngestResult, Source
from researchgraph.retrieval.vector_store import MemoryVectorStore


def persist_claims_file(source_id: str, claims: list) -> Path:
    root = Path(settings.memory_root)
    path = root / "extracted" / "claims" / f"{source_id}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps([c.model_dump() for c in claims], indent=2), encoding="utf-8")
    return path


def finalize_ingestion(source: Source, full_text: str) -> IngestResult:
    kg = KnowledgeGraph()
    src = enrich_metadata(source, full_text)
    summary_path = kg.upsert_source_summary(src)

    citation = src.file_path
    claims = heuristic_claims(src.source_id, citation, full_text or src.raw_text_excerpt or "")
    persist_claims_file(src.source_id, claims)
    kg.append_claims(claims)

    ents = heuristic_entities(full_text or src.summary or "", src.source_id, [c.claim_id for c in claims])
    kg.append_entities(ents)

    store = MemoryVectorStore()
    store.rebuild()

    return IngestResult(source=src, summary_path=str(summary_path.relative_to(kg.root)), claims_extracted=len(claims))
