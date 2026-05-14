from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from youtube_transcript_api import YouTubeTranscriptApi

from researchgraph.config import settings
from researchgraph.graph.knowledge_graph import new_id
from researchgraph.models import Source


def _video_id(url: str) -> str:
    u = urlparse(url)
    if u.netloc in {"youtu.be"}:
        return u.path.lstrip("/").split("/")[0]
    if "youtube.com" in u.netloc:
        qs = parse_qs(u.query)
        if "v" in qs:
            return qs["v"][0]
    m = re.search(r"youtu\.be/([^?]+)", url)
    if m:
        return m.group(1)
    raise ValueError("Could not parse YouTube video id from URL")


def ingest_youtube_transcript(url: str, languages: list[str] | None = None) -> tuple[Source, str]:
    memory = Path(settings.memory_root)
    dest_dir = memory / "sources" / "videos"
    transcripts_dir = memory / "extracted" / "transcripts"
    dest_dir.mkdir(parents=True, exist_ok=True)
    transcripts_dir.mkdir(parents=True, exist_ok=True)

    vid = _video_id(url)
    langs = languages or ["en"]
    transcript = YouTubeTranscriptApi.get_transcript(vid, languages=langs)
    lines = [entry["text"] for entry in transcript]
    text = "\n".join(lines)

    sid = new_id("src")
    tpath = transcripts_dir / f"{vid}_{sid}.txt"
    tpath.write_text(text, encoding="utf-8")

    rel = str(tpath.relative_to(memory))
    src = Source(
        source_id=sid,
        title=f"YouTube transcript {vid}",
        source_type="video",
        url=url,
        file_path=rel,
        summary="",
        raw_text_excerpt=text[:12000],
        reliability_score=0.5,
        source_label="observed",
    )
    return src, text
