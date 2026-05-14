from __future__ import annotations

import subprocess
from pathlib import Path

from researchgraph.config import settings


def ensure_git_repo(memory_root: Path | None = None) -> Path:
    root = Path(memory_root or settings.memory_root)
    git_dir = root / ".git"
    if not git_dir.exists():
        subprocess.run(["git", "-C", str(root), "init"], check=False)
        # Best-effort local identity for demo machines
        subprocess.run(["git", "-C", str(root), "config", "user.email", "researchgraph@local"], check=False)
        subprocess.run(["git", "-C", str(root), "config", "user.name", "ResearchGraph OS"], check=False)
    return root


def commit_all(message: str, memory_root: Path | None = None) -> tuple[int, str]:
    root = ensure_git_repo(memory_root)
    subprocess.run(["git", "-C", str(root), "add", "-A"], check=False)
    proc = subprocess.run(
        ["git", "-C", str(root), "commit", "-m", message],
        capture_output=True,
        text=True,
    )
    return proc.returncode, (proc.stdout + proc.stderr).strip()
