# ResearchGraph OS

**GitHub-backed AI research, SEO, and content intelligence (MVP scaffold).** Ingest PDFs, URLs, notes, and YouTube transcripts into a structured `researchgraph-memory/` tree, build a JSON knowledge graph with TF–IDF retrieval, and generate cited Markdown plus PDF outputs with evidence and change logs.

## Repository layout

| Path | Role |
|------|------|
| `researchgraph-memory/` | Long-term memory: sources, extracted artifacts, graph JSON, generated docs, logs |
| `backend/` | Python **FastAPI** API and agent/extraction modules |
| `frontend/` | **Next.js** operator UI (ingest, search, generate, SEO, evidence, contradictions, git) |
| `private/specs/spec1.md` | Full product specification |

## Prerequisites

- Python **3.9+** (3.11+ recommended)
- Node.js **20+** for the frontend
- `git` on `PATH` (local commits into the memory folder)

## Run the backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
uvicorn researchgraph.api.main:app --reload --port 8000
```

Optional: `export RESEARCHGRAPH_MEMORY_PATH=/absolute/path/to/researchgraph-memory` if you relocate the memory tree.

Open **http://127.0.0.1:8000/docs** for OpenAPI.

## Run the frontend

```bash
cd frontend
npm install
echo 'NEXT_PUBLIC_API_URL=http://127.0.0.1:8000' > .env.local
npm run dev
```

Open **http://localhost:3000**.

## Demo flow (matches spec intent)

1. **Ingest** a markdown note (topic: Nature Foundation Models) via UI or `POST /api/ingest/note`.
2. **Ingest** a public webpage with `POST /api/ingest/url`.
3. **Search** memory: `POST /api/search`.
4. **Generate** a brief: `POST /api/generate/document` with the example payload in the spec (Markdown + PDF + evidence log + change log).
5. Inspect files under `researchgraph-memory/generated-documents/`, `evidence-logs/generated/`, and `change-logs/document-diffs/`.
6. **Commit** local memory: `POST /api/github/commit` (runs `git` in the memory directory; `git init` is attempted automatically on first commit).

## Why Git as memory

Git gives **durable, diffable, human-reviewable** storage aligned with the spec: evidence logs, change logs, and agent run history remain ordinary files you can branch, PR, and audit—without standing up a proprietary database first.

## Known limitations (MVP)

- Claim and entity extraction are **heuristic**, not LLM-grade, unless you extend the pipeline.
- Contradiction detection is **token/polarity-based** and may miss or over-flag.
- PDF output uses **FPDF** with ASCII folding (no full Unicode typography).
- SEO module produces **structured placeholders** and requires external benchmarks for real keyword difficulty.

## AI boundaries

See `researchgraph-memory/human-review/ai-boundaries.md` and the **Human Review Required** section in generated documents.
