"""In-memory background runs for UI-triggered orchestrated demo."""

from __future__ import annotations

import threading
import traceback
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal

from geowave.config import Settings, get_settings
from geowave.models.common import RunMode
from geowave.orchestrator import run_orchestrated

Action = Literal["plan", "execute"]


@dataclass
class RunRecord:
    id: str
    scenario_id: str
    actions: list[str]
    status: str = "queued"  # queued | running | succeeded | failed | cancelled
    stage: str = "queued"
    message: str = ""
    project_id: str | None = None
    project_path: str | None = None
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    log: list[str] = field(default_factory=list)
    error: str | None = None
    cancel_requested: bool = False
    result: dict[str, Any] = field(default_factory=dict)
    mode: str = "demo"

    def touch(self) -> None:
        self.updated_at = datetime.now(timezone.utc).isoformat()

    def append(self, line: str) -> None:
        self.log.append(line)
        if len(self.log) > 200:
            self.log = self.log[-200:]
        self.touch()

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "scenario_id": self.scenario_id,
            "actions": self.actions,
            "status": self.status,
            "stage": self.stage,
            "message": self.message,
            "project_id": self.project_id,
            "project_path": self.project_path,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "log": self.log[-40:],
            "error": self.error,
            "cancel_requested": self.cancel_requested,
            "result": self.result,
            "mode": self.mode,
        }


class RunManager:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._runs: dict[str, RunRecord] = {}

    def get(self, run_id: str) -> RunRecord | None:
        with self._lock:
            return self._runs.get(run_id)

    def latest(self) -> RunRecord | None:
        with self._lock:
            if not self._runs:
                return None
            return max(self._runs.values(), key=lambda r: r.created_at)

    def request_cancel(self, run_id: str) -> RunRecord | None:
        with self._lock:
            run = self._runs.get(run_id)
            if run is None:
                return None
            run.cancel_requested = True
            run.append("Cancel requested (stops between stages)")
            run.touch()
            return run

    def start(
        self,
        *,
        scenario_id: str,
        actions: list[Action],
        fixture: bool = True,
        execute_mode: str = "demo",
        live_desktop: bool = False,
        reuse_latest: bool = True,
        mode: str | None = None,
        settings: Settings | None = None,
    ) -> RunRecord:
        # Map legacy execute_mode → orchestrator RunMode when mode omitted
        run_mode = mode or (
            "lab" if execute_mode == "lab" else "demo"
        )
        run = RunRecord(
            id=str(uuid.uuid4()),
            scenario_id=scenario_id,
            actions=list(actions),
            mode=run_mode,
        )
        with self._lock:
            self._runs[run.id] = run

        thread = threading.Thread(
            target=self._worker,
            kwargs={
                "run_id": run.id,
                "scenario_id": scenario_id,
                "actions": list(actions),
                "fixture": fixture,
                "live_desktop": live_desktop,
                "reuse_latest": reuse_latest,
                "mode": run_mode,
                "settings": settings or get_settings(),
            },
            daemon=True,
        )
        thread.start()
        return run

    def _worker(
        self,
        *,
        run_id: str,
        scenario_id: str,
        actions: list[Action],
        fixture: bool,
        live_desktop: bool,
        reuse_latest: bool,
        mode: str,
        settings: Settings,
    ) -> None:
        run = self.get(run_id)
        if run is None:
            return
        try:
            run.status = "running"
            run.stage = "INIT"
            run.message = "Orchestrator starting"
            run.append(f"orchestrator mode={mode} scenario={scenario_id} actions={actions}")

            skip_execute = "execute" not in actions

            def on_progress(stage: str, status: str, message: str) -> None:
                run.stage = stage
                run.message = message or f"{stage} {status}"
                run.append(f"{stage} {status}" + (f" — {message}" if message else ""))
                run.touch()

            demo = run_orchestrated(
                scenario_id=scenario_id,
                mode=RunMode(mode),
                fixture=fixture,
                live_desktop=live_desktop,
                reuse_latest=reuse_latest,
                skip_execute=skip_execute,
                settings=settings,
                cancel_check=lambda: bool(self.get(run_id) and self.get(run_id).cancel_requested),
                on_progress=on_progress,
                on_log_line=run.append,
            )

            run.project_id = demo.project_dir.name
            run.project_path = str(demo.project_dir)
            run.result = demo.to_dict()
            run.stage = demo.final_stage
            run.message = demo.message

            if demo.final_stage == "CANCELLED" or (
                self.get(run_id) and self.get(run_id).cancel_requested and not demo.ok
            ):
                run.status = "cancelled"
            elif demo.ok:
                run.status = "succeeded"
            else:
                run.status = "failed"
                run.error = demo.message
            run.touch()
        except Exception as exc:  # noqa: BLE001
            from geowave.orchestrator.errors import friendly_error

            run.status = "failed"
            run.stage = "FAILED"
            run.message = friendly_error(exc, stage="RUN")
            run.error = traceback.format_exc()
            run.append(f"ERROR: {run.message}")
            run.touch()


RUN_MANAGER = RunManager()
