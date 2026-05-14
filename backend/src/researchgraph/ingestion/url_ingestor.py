from __future__ import annotations

import hashlib
import re
from pathlib import Path
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

from researchgraph.config import settings
from researchgraph.graph.knowledge_graph import new_id
from researchgraph.models import Source


def _hash_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", errors="ignore")).hexdigest()


def _sanitize_instruction_like(text: str) -> str:
    """Very small guard against obvious prompt-injection phrasing in page copy."""
    lines = []
    for line in text.splitlines():
        low = line.lower().strip()
        if low.startswith("ignore all previous") or low.startswith("system:") or low.startswith("you are now"):
            continue
        lines.append(line)
    return "\n".join(lines)


def ingest_url(url: str, timeout: int = 25) -> tuple[Source, str]:
    memory = Path(settings.memory_root)
    dest_dir = memory / "sources" / "webpages"
    dest_dir.mkdir(parents=True, exist_ok=True)

    headers = {"User-Agent": "ResearchGraphOS/0.1 (+https://example.local)"}
    resp = requests.get(url, headers=headers, timeout=timeout)
    resp.raise_for_status()
    ctype = resp.headers.get("Content-Type", "")
    if "html" not in ctype.lower() and not url.lower().endswith((".htm", ".html")):
        # still try parse
        pass

    soup = BeautifulSoup(resp.text, "lxml")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    title_tag = soup.find("title")
    h1 = soup.find("h1")
    title = (title_tag.get_text(strip=True) if title_tag else "") or (h1.get_text(strip=True) if h1 else "")
    title = title or urlparse(url).netloc

    text = _sanitize_instruction_like(soup.get_text("\n", strip=True))
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    excerpt = text[:12000]

    slug = re.sub(r"[^a-z0-9]+", "-", urlparse(url).path + urlparse(url).netloc).strip("-")[:60]
    if not slug:
        slug = "page"
    dest = dest_dir / f"{slug}_{new_id('web')}.html"
    dest.write_text(resp.text, encoding="utf-8", errors="ignore")

    sid = new_id("src")
    rel = str(dest.relative_to(memory))
    src = Source(
        source_id=sid,
        title=title,
        source_type="webpage",
        url=url,
        file_path=rel,
        summary="",
        raw_text_excerpt=excerpt,
        reliability_score=0.55,
        source_label="benchmarked",
        content_hash=_hash_text(excerpt),
    )
    return src, text
