from __future__ import annotations

import hashlib
from pathlib import Path

import fitz

from researchgraph.config import settings
from researchgraph.graph.knowledge_graph import new_id
from researchgraph.models import Source


def _hash_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def ingest_pdf_bytes(filename: str, data: bytes) -> tuple[Source, str]:
    memory = Path(settings.memory_root)
    dest_dir = memory / "sources" / "pdfs"
    dest_dir.mkdir(parents=True, exist_ok=True)

    file_hash = _hash_bytes(data)
    for existing in dest_dir.glob("*.pdf"):
        if _hash_bytes(existing.read_bytes()) == file_hash:
            sid = new_id("src")
            src = Source(
                source_id=sid,
                title=existing.stem,
                source_type="pdf",
                file_path=str(existing.relative_to(memory)),
                summary="Duplicate PDF (same SHA-256) — skipped new copy.",
                source_label="observed",
                content_hash=file_hash,
            )
            return src, ""

    safe_name = Path(filename).name.replace(" ", "_")
    dest = dest_dir / safe_name
    if dest.exists():
        stem, suf = dest.stem, dest.suffix
        dest = dest_dir / f"{stem}_{new_id('dup')}{suf}"
    dest.write_bytes(data)

    doc = fitz.open(stream=data, filetype="pdf")
    text_parts: list[str] = []
    for page in doc:
        text_parts.append(page.get_text())
    doc.close()
    full_text = "\n".join(text_parts).strip()
    excerpt = full_text[:12000]

    sid = new_id("src")
    rel = str(dest.relative_to(memory))
    src = Source(
        source_id=sid,
        title=dest.stem,
        source_type="pdf",
        file_path=rel,
        summary="",
        raw_text_excerpt=excerpt,
        reliability_score=0.72 if len(full_text) > 200 else 0.35,
        source_label="uploaded",
        content_hash=file_hash,
    )
    return src, full_text
