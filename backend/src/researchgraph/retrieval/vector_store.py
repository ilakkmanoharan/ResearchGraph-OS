from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from researchgraph.config import settings


def _tokenize(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip().lower()
    return text


@dataclass
class VectorRecord:
    source_id: str
    title: str
    text: str


class MemoryVectorStore:
    """Lightweight TF–IDF retrieval over source summaries (MVP, no external API)."""

    def __init__(self, memory_root: Path | None = None) -> None:
        self.memory_root = Path(memory_root or settings.memory_root)
        self.summaries_dir = self.memory_root / "extracted" / "source-summaries"
        self._records: list[VectorRecord] = []
        self._matrix = None
        self._vectorizer: TfidfVectorizer | None = None

    def _load_records(self) -> list[VectorRecord]:
        if not self.summaries_dir.exists():
            return []
        records: list[VectorRecord] = []
        for p in sorted(self.summaries_dir.glob("*.json")):
            data = json.loads(p.read_text(encoding="utf-8"))
            sid = data.get("source_id", "")
            title = data.get("title", "")
            summary = data.get("summary", "")
            excerpt = data.get("raw_text_excerpt") or ""
            blob = _tokenize(f"{title}\n{summary}\n{excerpt[:8000]}")
            if blob:
                records.append(VectorRecord(source_id=sid, title=title, text=blob))
        return records

    def rebuild(self) -> int:
        self._records = self._load_records()
        if not self._records:
            self._vectorizer = None
            self._matrix = None
            return 0
        self._vectorizer = TfidfVectorizer(max_features=4096, ngram_range=(1, 2))
        corpus = [r.text for r in self._records]
        self._matrix = self._vectorizer.fit_transform(corpus)
        return len(self._records)

    def search(self, query: str, top_k: int = 8) -> list[tuple[VectorRecord, float]]:
        if not self._records or self._vectorizer is None or self._matrix is None:
            self.rebuild()
        if not self._records or self._vectorizer is None or self._matrix is None:
            return []
        q = self._vectorizer.transform([_tokenize(query)])
        sims = cosine_similarity(q, self._matrix).flatten()
        idx = np.argsort(-sims)[:top_k]
        out: list[tuple[VectorRecord, float]] = []
        for i in idx:
            score = float(sims[int(i)])
            if score <= 0:
                continue
            out.append((self._records[int(i)], score))
        return out
