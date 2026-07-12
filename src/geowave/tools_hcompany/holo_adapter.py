"""HoloDesktop CLI adapter — chosen over hosted Computer Use Agents catalog.

Why HoloDesktop CLI for GeoWave:
- Runs on the local Windows desktop (Earth Studio / Chrome)
- Embeddable from Python or via `holo run` subprocess
- Fits DesktopExecutor port; MockExecutor remains for CI

Docs: https://hub.hcompany.ai/holo-desktop-cli
Embed: https://hub.hcompany.ai/holo-desktop-cli/how-to/embed-with-python
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from uuid import uuid4

from geowave.models.common import ArtifactKind, ArtifactMeta, RunMode, ScenarioId
from geowave.models.desktop import DesktopOp, ExecutionTrace, ExecutionTraceEvent


def holo_available() -> bool:
    return shutil.which("holo") is not None


class HoloDesktopExecutor:
    """DesktopExecutor backed by `holo run` (HoloDesktop CLI)."""

    name = "holo_desktop_cli"

    def __init__(
        self,
        *,
        max_steps: int = 80,
        max_time_s: int = 600,
        model: str | None = None,
        runs_dir: Path | None = None,
    ) -> None:
        self.max_steps = max_steps
        self.max_time_s = max_time_s
        self.model = model
        self.runs_dir = runs_dir

    def execute(
        self,
        ops: list[DesktopOp],
        *,
        dry_run: bool = False,
        project_id: str = "run",
        scenario_id: ScenarioId = ScenarioId.CYCLING_DOWNTOWN,
        mode: RunMode = RunMode.DEMO,
        task_override: str | None = None,
    ) -> ExecutionTrace:
        task = task_override or ops_to_natural_language_task(ops)
        events: list[ExecutionTraceEvent] = []

        if dry_run or not holo_available():
            for op in ops:
                events.append(
                    ExecutionTraceEvent(
                        op=op.op,
                        args={**op.args, "task_preview": task[:200]},
                        ok=True,
                        adapter="holo_dry_run" if dry_run else "holo_missing",
                        error_code=None if dry_run else "HOLO_NOT_ON_PATH",
                    )
                )
            return self._trace(events, project_id, scenario_id, mode, dry_run=True)

        cmd = [
            "holo",
            "run",
            f"--max-steps={self.max_steps}",
            f"--max-time-s={self.max_time_s}",
        ]
        if self.model:
            cmd.append(f"--model={self.model}")
        if self.runs_dir:
            self.runs_dir.mkdir(parents=True, exist_ok=True)
            cmd.append(f"--runs-dir={self.runs_dir}")
        cmd.append(task)

        try:
            completed = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.max_time_s + 60,
                check=False,
            )
            ok = completed.returncode == 0
            evidence = []
            if self.runs_dir:
                evidence.append(str(self.runs_dir))
            for op in ops:
                events.append(
                    ExecutionTraceEvent(
                        op=op.op,
                        args={
                            **op.args,
                            "returncode": completed.returncode,
                            "stdout_tail": (completed.stdout or "")[-1500:],
                            "stderr_tail": (completed.stderr or "")[-800:],
                        },
                        ok=ok,
                        adapter=self.name,
                        evidence_paths=evidence,
                        error_code=None if ok else "HOLO_RUN_FAILED",
                    )
                )
        except Exception as exc:  # noqa: BLE001
            for op in ops:
                events.append(
                    ExecutionTraceEvent(
                        op=op.op,
                        args=op.args,
                        ok=False,
                        adapter=self.name,
                        error_code=type(exc).__name__,
                        evidence_paths=[],
                    )
                )

        return self._trace(events, project_id, scenario_id, mode, dry_run=False)

    def _trace(
        self,
        events: list[ExecutionTraceEvent],
        project_id: str,
        scenario_id: ScenarioId,
        mode: RunMode,
        *,
        dry_run: bool,
    ) -> ExecutionTrace:
        meta = ArtifactMeta(
            id=str(uuid4()),
            project_id=project_id,
            kind=ArtifactKind.EXECUTION_TRACE,
            created_by=self.name,
            scenario_id=scenario_id,
            mode=mode,
            extra={"executor": self.name},
        )
        return ExecutionTrace(meta=meta, events=events, dry_run=dry_run)


def ops_to_natural_language_task(ops: list[DesktopOp]) -> str:
    """Fallback: serialize ops into a single Holo task string."""
    lines = [
        "You are controlling this Windows desktop for GeoWave / Google Earth Studio.",
        "Follow these semantic steps carefully. Do not improvise cinematography.",
        "Keep Google Earth Studio on the primary display.",
        "Steps:",
    ]
    for i, op in enumerate(ops, 1):
        payload = {"op": op.op, "args": op.args, "time_s": op.time_s, "attrs": op.attrs, "ease": op.ease}
        lines.append(f"{i}. {json.dumps(payload)}")
    lines.append("When finished, leave Earth Studio visible with the project saved.")
    return "\n".join(lines)
