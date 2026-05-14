from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from researchgraph.config import settings
from researchgraph.graph.knowledge_graph import KnowledgeGraph


def write_change_log(topic: str, prior_md: str | None, new_md: str) -> Path:
    kg = KnowledgeGraph()
    slug = kg.slugify_topic(topic)
    rel = Path("change-logs") / "document-diffs" / f"{slug}-changelog.md"
    path = Path(settings.memory_root) / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).isoformat()
    if not prior_md:
        body = "Initial version — no prior markdown snapshot on disk.\n"
    else:
        prior_lines = prior_md.count("\n")
        new_lines = new_md.count("\n")
        body = (
            f"- Prior line count: {prior_lines} — observed\n"
            f"- New line count: {new_lines} — observed\n"
            "- Diff detail: use `diff -u` locally for full textual comparison — benchmarked workflow\n"
        )
    text = "\n".join(
        [
            "# Change Log",
            "",
            f"Topic: {topic}",
            f"Timestamp: {now}",
            "",
            "## Summary",
            body,
            "",
            "## Notes",
            "MVP stores summary stats only; line counts are observed from generated artifacts.",
            "",
        ]
    )
    path.write_text(text, encoding="utf-8")
    return path
