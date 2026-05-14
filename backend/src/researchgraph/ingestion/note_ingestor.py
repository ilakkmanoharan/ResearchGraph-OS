from __future__ import annotations

import hashlib
from pathlib import Path

from researchgraph.config import settings
from researchgraph.graph.knowledge_graph import new_id
from researchgraph.models import Source


def ingest_markdown_note(body: str, title: str | None = None) -> tuple[Source, str]:
    memory = Path(settings.memory_root)
    dest_dir = memory / "sources" / "notes"
    dest_dir.mkdir(parents=True, exist_ok=True)

    inferred_title = title or "Untitled note"
    if not title:
        first = next((ln.strip("# ").strip() for ln in body.splitlines() if ln.strip()), "")
        if first:
            inferred_title = first[:120]

    sid = new_id("src")
    safe = "".join(c if c.isalnum() or c in "-_" else "-" for c in inferred_title.lower())[:80]
    dest = dest_dir / f"{safe or 'note'}_{sid}.md"
    dest.write_text(body, encoding="utf-8")

    rel = str(dest.relative_to(memory))
    h = hashlib.sha256(body.encode("utf-8")).hexdigest()
    src = Source(
        source_id=sid,
        title=inferred_title,
        source_type="note",
        file_path=rel,
        summary="",
        raw_text_excerpt=body[:12000],
        reliability_score=0.6,
        source_label="assumed",
        content_hash=h,
    )
    return src, body
