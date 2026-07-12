"""Stage logging — JSONL events + short human log."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable


class StageLogger:
    def __init__(
        self,
        project_dir: Path,
        *,
        on_line: Callable[[str], None] | None = None,
    ) -> None:
        self.project_dir = project_dir
        self.log_dir = project_dir / "logs"
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.jsonl_path = self.log_dir / "orchestrator.jsonl"
        self.human_path = self.log_dir / "orchestrator.log"
        self.on_line = on_line
        self.lines: list[str] = []

    def _ts(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def event(
        self,
        stage: str,
        status: str,
        message: str = "",
        **extra: Any,
    ) -> None:
        payload = {
            "ts": self._ts(),
            "stage": stage,
            "status": status,
            "message": message,
            **extra,
        }
        with self.jsonl_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(payload, default=str) + "\n")
        human = f"[{payload['ts']}] {stage} {status}"
        if message:
            human += f" — {message}"
        with self.human_path.open("a", encoding="utf-8") as fh:
            fh.write(human + "\n")
        self.lines.append(human)
        if self.on_line:
            self.on_line(human)
