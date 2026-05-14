from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal, Optional

from pydantic import BaseModel, Field


SourceType = Literal["pdf", "webpage", "note", "video", "dataset", "unknown"]
ProofTier = Literal["source-supported", "weak", "unverified", "disputed"]
ClaimType = Literal["conceptual", "factual", "numeric", "opinion", "unknown"]


class Source(BaseModel):
    source_id: str
    title: str
    source_type: SourceType = "unknown"
    author: str = "Unknown"
    url: Optional[str] = None
    file_path: str
    date_published: str = "unknown"
    date_ingested: str = Field(default_factory=lambda: datetime.now(timezone.utc).date().isoformat())
    summary: str = ""
    reliability_score: float = 0.5
    source_label: str = "uploaded"
    content_hash: Optional[str] = None
    raw_text_excerpt: Optional[str] = None


class Claim(BaseModel):
    claim_id: str
    claim_text: str
    source_id: str
    citation: str
    claim_type: ClaimType = "unknown"
    proof_tier: ProofTier = "weak"
    number_label: Optional[str] = None
    confidence: float = 0.5
    status: Literal["active", "superseded", "rejected"] = "active"


class Entity(BaseModel):
    entity_id: str
    name: str
    entity_type: str = "concept"
    aliases: list[str] = Field(default_factory=list)
    related_claims: list[str] = Field(default_factory=list)
    related_sources: list[str] = Field(default_factory=list)


class Contradiction(BaseModel):
    contradiction_id: str
    claim_a: str
    claim_b: str
    description: str
    severity: Literal["low", "medium", "high"] = "medium"
    requires_human_review: bool = True


class GeneratedDocument(BaseModel):
    document_id: str
    title: str
    topic: str
    audience: str = ""
    markdown_path: str
    pdf_path: Optional[str] = None
    sources_used: list[str] = Field(default_factory=list)
    claims_used: list[str] = Field(default_factory=list)
    generated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    change_log_path: Optional[str] = None
    evidence_log_path: Optional[str] = None


class IngestResult(BaseModel):
    source: Source
    summary_path: Optional[str] = None
    claims_extracted: int = 0


class DocumentGenerateRequest(BaseModel):
    topic: str
    title: Optional[str] = None
    audience: str = "general readers"
    output_formats: list[Literal["markdown", "pdf"]] = Field(default_factory=lambda: ["markdown", "pdf"])
    include_seo_analysis: bool = True
    include_evidence_log: bool = True
    include_contradiction_check: bool = True
    save_to_github: bool = True
    depth: Literal["quick", "standard", "advanced"] = "standard"
    tone: str = "clear and precise"


class SearchRequest(BaseModel):
    query: str
    top_k: int = 8


class SearchHit(BaseModel):
    source_id: str
    title: str
    snippet: str
    score: float


class UrlIngestRequest(BaseModel):
    url: str


class NoteIngestRequest(BaseModel):
    title: Optional[str] = None
    body: str


class VideoIngestRequest(BaseModel):
    youtube_url: str
    language: Optional[str] = "en"


class GitCommitRequest(BaseModel):
    message: str = "chore: memory update from ResearchGraph OS"
