from __future__ import annotations

import re

from researchgraph.models import Source


def _first_line(text: str) -> str:
    for line in text.splitlines():
        s = line.strip()
        if len(s) > 6:
            return s[:200]
    return ""


def enrich_metadata(source: Source, full_text: str) -> Source:
    text = full_text.strip()
    title = source.title
    if not title or title.lower() in {"untitled", "untitled note"}:
        fl = _first_line(text)
        if fl:
            title = fl.lstrip("# ").strip()[:200]

    author = source.author
    low = text[:4000].lower()
    m = re.search(r"(?:author|by)\s*[:]\s*([^\n]+)", low, re.I)
    if m:
        author = m.group(1).strip()[:120] or author

    date_pub = source.date_published
    for pat in (
        r"(20\d{2}-\d{2}-\d{2})",
        r"(?:published|posted)\s+(\d{1,2}\s+\w+\s+20\d{2})",
    ):
        m2 = re.search(pat, text[:8000], re.I)
        if m2:
            date_pub = m2.group(1)
            break

    summary_seed = text[:1200].replace("\n", " ")
    summary = summary_seed[:500] + ("…" if len(summary_seed) > 500 else "")

    rel = source.reliability_score
    if len(text) < 80:
        rel = min(rel, 0.3)

    return source.model_copy(
        update={
            "title": title,
            "author": author,
            "date_published": date_pub,
            "summary": summary or source.summary,
            "reliability_score": rel,
        }
    )
