# ResearchGraph Memory

This directory is the **local Git-backed memory layer** for ResearchGraph OS. In production you may mirror it to a dedicated GitHub repository.

- **sources/** — raw inputs (PDFs, webpages, notes, transcripts, datasets)
- **extracted/** — summaries, claims, entities, citations
- **knowledge-graph/** — JSON graph snapshots (`entities.json`, `claims.json`, …)
- **generated-documents/** — markdown, PDFs, briefs
- **evidence-logs/** and **change-logs/** — inspectability artifacts
- **agent-runs/** — prompts, decisions, failures

See the root project `README.md` for how the backend writes into these paths.
