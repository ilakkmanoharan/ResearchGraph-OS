# ResearchGraph OS — Backend

Python **FastAPI** service that writes into `researchgraph-memory/` at the repo root.

## Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

Optional: `pip install -e ".[openai]"` and set `OPENAI_API_KEY` for richer LLM-backed extraction.

## Run

```bash
export RESEARCHGRAPH_MEMORY_PATH="../researchgraph-memory"
uvicorn researchgraph.api.main:app --reload --port 8000
```

OpenAPI: http://127.0.0.1:8000/docs

## Environment

| Variable | Description |
|----------|-------------|
| `RESEARCHGRAPH_MEMORY_PATH` | Absolute or relative path to the memory tree (default: `../researchgraph-memory` from CWD) |
| `OPENAI_API_KEY` | If set, enables OpenAI for summarization / claims when configured |
| `OPENAI_MODEL` | Default `gpt-4o-mini` |
