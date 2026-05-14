from __future__ import annotations

from dataclasses import dataclass

from researchgraph.models import Claim
from researchgraph.retrieval.vector_store import MemoryVectorStore


@dataclass
class ResearchBrief:
    retrieved_source_ids: list[str]
    key_points: list[str]
    coverage_gaps: list[str]


def run_research(topic: str, top_k: int = 8) -> ResearchBrief:
    store = MemoryVectorStore()
    store.rebuild()
    hits = store.search(topic, top_k=top_k)
    ids = [h[0].source_id for h in hits]
    snippets = [h[0].text[:240].replace("\n", " ") for h in hits]
    gaps: list[str] = []
    if not hits:
        gaps.append("No ingested sources matched this topic yet — ingest PDFs, URLs, or notes first.")
    elif len(hits) < 3:
        gaps.append("Limited source diversity — consider adding competitor pages or additional notes.")
    return ResearchBrief(retrieved_source_ids=ids, key_points=snippets[:5], coverage_gaps=gaps)
