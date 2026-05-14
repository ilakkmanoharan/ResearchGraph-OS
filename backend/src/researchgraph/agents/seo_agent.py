from __future__ import annotations

from dataclasses import dataclass

from researchgraph.models import Claim


@dataclass
class SeoBrief:
    topic_clusters: str
    keyword_map: str
    content_gaps: str
    roadmap: str
    human_review: str


def run_seo(topic: str, claims: list[Claim]) -> SeoBrief:
    phrases: list[str] = []
    for c in claims[:40]:
        words = [w.strip(".,:;\"'").lower() for w in c.claim_text.split() if len(w) > 4]
        phrases.extend(words[:3])
    uniq = sorted(set(phrases), key=lambda w: phrases.count(w), reverse=True)[:24]
    kw_lines = "\n".join(f"- **{w}** — _label: estimated_" for w in uniq[:12]) or "- _No keyword seeds yet — ingest more text._"

    clusters = (
        f"### Primary cluster: {topic}\n"
        "- Pillar page: definitional overview and evidence map\n"
        "- Supporting pages: case studies, FAQs, and glossary entries\n"
    )
    gaps = (
        "- Competitor coverage not yet ingested — benchmarked gap\n"
        "- Long-tail questions inferred from claims — estimated\n"
    )
    roadmap = (
        "1. Publish an evidence-first pillar brief (human review for positioning).\n"
        "2. Extract Q&A pairs from claims for FAQ schema — observed from memory.\n"
        "3. Add competitor URLs to `/sources/webpages` — observed ingestion count.\n"
    )
    human = (
        "SEO traffic and difficulty numbers require external tools or manual benchmarks. "
        "Do not treat model estimates as facts."
    )
    return SeoBrief(
        topic_clusters=clusters,
        keyword_map=kw_lines,
        content_gaps=gaps,
        roadmap=roadmap,
        human_review=human,
    )
