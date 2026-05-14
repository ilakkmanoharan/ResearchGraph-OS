from __future__ import annotations

from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from researchgraph.agents.change_agent import write_change_log
from researchgraph.agents.citation_agent import verify_claims
from researchgraph.agents.contradiction_agent import detect_contradictions
from researchgraph.agents.memory_agent import append_run_log
from researchgraph.agents.research_agent import run_research
from researchgraph.agents.seo_agent import run_seo
from researchgraph.agents.skeptic_agent import challenge_claims
from researchgraph.config import settings
from researchgraph.documents.evidence_log import build_evidence_log, persist_evidence_log
from researchgraph.documents.markdown_generator import build_research_markdown, persist_markdown
from researchgraph.documents.pdf_generator import write_pdf_from_markdown
from researchgraph.extraction.claim_extractor import heuristic_claims
from researchgraph.github.github_client import commit_all
from researchgraph.graph.knowledge_graph import KnowledgeGraph
from researchgraph.ingestion.note_ingestor import ingest_markdown_note
from researchgraph.ingestion.pdf_ingestor import ingest_pdf_bytes
from researchgraph.ingestion.url_ingestor import ingest_url
from researchgraph.ingestion.video_transcript_ingestor import ingest_youtube_transcript
from researchgraph.models import Claim, DocumentGenerateRequest, GitCommitRequest, NoteIngestRequest, SearchHit, SearchRequest, UrlIngestRequest, VideoIngestRequest
from researchgraph.retrieval.vector_store import MemoryVectorStore
from researchgraph.services.ingest_service import finalize_ingestion

app = FastAPI(title="ResearchGraph OS", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "memory_root": str(settings.memory_root)}


@app.post("/api/ingest/pdf")
async def ingest_pdf(file: UploadFile = File(...)) -> dict:
    data = await file.read()
    if not data:
        raise HTTPException(400, "empty file")
    source, text = ingest_pdf_bytes(file.filename or "upload.pdf", data)
    if not text and "Duplicate" in source.summary:
        return {"status": "duplicate", "source": source.model_dump()}
    result = finalize_ingestion(source, text)
    append_run_log("ingest/pdf", f"source={result.source.source_id} claims={result.claims_extracted}")
    return {"status": "ok", "result": result.model_dump()}


@app.post("/api/ingest/url")
def ingest_url_route(payload: UrlIngestRequest) -> dict:
    try:
        source, text = ingest_url(payload.url)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(400, str(exc)) from exc
    result = finalize_ingestion(source, text)
    append_run_log("ingest/url", f"source={result.source.source_id} url={payload.url}")
    return {"status": "ok", "result": result.model_dump()}


@app.post("/api/ingest/note")
def ingest_note_route(payload: NoteIngestRequest) -> dict:
    source, text = ingest_markdown_note(payload.body, payload.title)
    result = finalize_ingestion(source, text)
    append_run_log("ingest/note", f"source={result.source.source_id}")
    return {"status": "ok", "result": result.model_dump()}


@app.post("/api/ingest/video")
def ingest_video_route(payload: VideoIngestRequest) -> dict:
    try:
        langs = [payload.language] if payload.language else None
        source, text = ingest_youtube_transcript(payload.youtube_url, languages=langs)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(400, str(exc)) from exc
    result = finalize_ingestion(source, text)
    append_run_log("ingest/video", f"source={result.source.source_id}")
    return {"status": "ok", "result": result.model_dump()}


@app.post("/api/search")
def search_route(req: SearchRequest) -> dict:
    store = MemoryVectorStore()
    store.rebuild()
    hits = store.search(req.query, top_k=req.top_k)
    out: list[SearchHit] = []
    for rec, score in hits:
        out.append(SearchHit(source_id=rec.source_id, title=rec.title, snippet=rec.text[:280], score=score))
    return {"hits": [h.model_dump() for h in out]}


class ClaimsExtractRequest(BaseModel):
    text: str
    source_id: str = "adhoc_src"
    citation: str = "inline"


@app.post("/api/claims/extract")
def claims_extract(req: ClaimsExtractRequest) -> dict:
    claims = heuristic_claims(req.source_id, req.citation, req.text)
    return {"claims": [c.model_dump() for c in claims]}


class ClaimsVerifyRequest(BaseModel):
    claims: list[Claim]


@app.post("/api/claims/verify")
def claims_verify(req: ClaimsVerifyRequest) -> dict:
    report = verify_claims(req.claims)
    return {"supported": report.supported, "flagged": report.flagged}


class ContradictionsRequest(BaseModel):
    claims: list[Claim]


@app.post("/api/contradictions/detect")
def contradictions_route(req: ContradictionsRequest) -> dict:
    res = detect_contradictions(req.claims)
    return {"contradictions": [c.model_dump() for c in res.contradictions]}


@app.post("/api/seo/analyze")
def seo_analyze(req: DocumentGenerateRequest) -> dict:
    kg = KnowledgeGraph()
    claims = kg.load_claims()
    seo = run_seo(req.topic, claims)
    return {
        "topic_clusters": seo.topic_clusters,
        "keyword_map": seo.keyword_map,
        "content_gaps": seo.content_gaps,
        "roadmap": seo.roadmap,
        "human_review": seo.human_review,
    }


@app.post("/api/generate/document")
def generate_document(req: DocumentGenerateRequest) -> dict:
    kg = KnowledgeGraph()
    research = run_research(req.topic, top_k=12)
    source_ids = set(research.retrieved_source_ids)
    claims = kg.claims_for_sources(source_ids) if source_ids else kg.load_claims()[:40]
    if not claims:
        claims = kg.load_claims()[:40]

    seo = run_seo(req.topic, claims)
    seo_md = "\n".join(
        [seo.topic_clusters, "### Keyword map", seo.keyword_map, "### Gaps", seo.content_gaps, "### Roadmap", seo.roadmap]
    )

    cite = verify_claims(claims)
    sk = challenge_claims(claims)
    con = detect_contradictions(claims)
    kg.append_contradictions(con.contradictions)
    con_md = "\n".join(f"- **{c.contradiction_id}**: {c.description}" for c in con.contradictions[:20])

    slug_path = Path(settings.memory_root) / "generated-documents" / "markdown" / f"{kg.slugify_topic(req.topic)}.md"
    prior = slug_path.read_text(encoding="utf-8") if slug_path.exists() else None

    md = build_research_markdown(
        req,
        claims,
        research_bullets=research.key_points + research.coverage_gaps,
        seo_md=seo_md,
        skeptic_bullets=sk.challenges,
        citation_flagged=cite.flagged,
        contradictions_md=con_md if req.include_contradiction_check else "_Skipped by request._",
        change_summary="Regenerated brief from current memory snapshot.",
    )

    doc, md_path = persist_markdown(req, claims, md)

    pdf_rel = None
    if "pdf" in req.output_formats:
        pdf_rel = Path("generated-documents") / "pdf" / f"{kg.slugify_topic(req.topic)}.pdf"
        write_pdf_from_markdown(md, Path(settings.memory_root) / pdf_rel)
        doc = doc.model_copy(update={"pdf_path": str(pdf_rel)})

    ev_rel = None
    if req.include_evidence_log:
        ev_path = persist_evidence_log(req, claims, cite.supported, cite.flagged)
        ev_rel = str(ev_path.relative_to(settings.memory_root))

    ch_path = write_change_log(req.topic, prior, md)
    ch_rel = str(ch_path.relative_to(settings.memory_root))

    doc = doc.model_copy(update={"evidence_log_path": ev_rel, "change_log_path": ch_rel})

    append_run_log(
        "generate/document",
        f"doc={doc.document_id} md={doc.markdown_path} pdf={doc.pdf_path} claims={len(claims)}",
    )

    if req.save_to_github:
        code, msg = commit_all(f"docs: generate {doc.title}")
        append_run_log("github/commit", f"code={code} msg={msg[:500]}")

    return {"document": doc.model_dump(), "markdown_path": str(md_path)}


@app.get("/api/memory/claims")
def list_claims() -> dict:
    kg = KnowledgeGraph()
    return {"claims": [c.model_dump() for c in kg.load_claims()[:500]]}


@app.get("/api/memory/contradictions")
def list_contradictions() -> dict:
    kg = KnowledgeGraph()
    return {"contradictions": [c.model_dump() for c in kg.load_contradictions()[:200]]}


@app.post("/api/github/commit")
def github_commit_route(payload: GitCommitRequest) -> dict:
    code, msg = commit_all(payload.message)
    append_run_log("github/commit", f"manual code={code}")
    return {"returncode": code, "output": msg}


class ChangeLogRequest(BaseModel):
    topic: str
    prior_markdown: Optional[str] = None
    new_markdown: str


@app.post("/api/change-log")
def change_log_route(req: ChangeLogRequest) -> dict:
    path = write_change_log(req.topic, req.prior_markdown, req.new_markdown)
    return {"path": str(path.relative_to(settings.memory_root))}


class EvidenceLogRequest(BaseModel):
    request: DocumentGenerateRequest
    claims: list[Claim]
    supported: list[str] = []
    flagged: list[str] = []


@app.post("/api/evidence-log")
def evidence_log_route(req: EvidenceLogRequest) -> dict:
    cite = verify_claims(req.claims)
    supported = req.supported or cite.supported
    flagged = req.flagged or cite.flagged
    path = persist_evidence_log(req.request, req.claims, supported, flagged)
    return {"path": str(path.relative_to(settings.memory_root)), "markdown": build_evidence_log(req.request, req.claims, supported, flagged)}
