from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from researchgraph.config import settings


def append_run_log(title: str, body: str) -> Path:
    root = Path(settings.memory_root)
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    path = root / "agent-runs" / "run-logs" / f"{day}-run.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).isoformat()
    block = f"\n## {stamp} — {title}\n\n{body.strip()}\n"
    if path.exists():
        path.write_text(path.read_text(encoding="utf-8") + block, encoding="utf-8")
    else:
        path.write_text(f"# Agent Runs\n{block}", encoding="utf-8")
    return path
