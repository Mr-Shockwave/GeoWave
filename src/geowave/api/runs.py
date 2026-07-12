"""In-memory background runs for UI-triggered plan/execute."""

from __future__ import annotations

import threading
import traceback
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from geowave.agents.desktop import run_execute
from geowave.agents.pipeline import run_plan
from geowave.api.projects import latest_project_dir, project_root
from geowave.config import Settings, get_settings
from geowave.models.common import RunMode, ScenarioId
from geowave.project.init import init_project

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
        settings: Settings | None = None,
    ) -> RunRecord:
        run = RunRecord(
            id=str(uuid.uuid4()),
            scenario_id=scenario_id,
            actions=list(actions),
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
                "execute_mode": execute_mode,
                "live_desktop": live_desktop,
                "reuse_latest": reuse_latest,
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
        execute_mode: str,
        live_desktop: bool,
        reuse_latest: bool,
        settings: Settings,
    ) -> None:
        run = self.get(run_id)
        if run is None:
            return
        try:
            run.status = "running"
            run.stage = "init"
            run.message = "Resolving project"
            run.append(f"Start scenario={scenario_id} actions={actions}")

            root = project_root(settings)
            root.mkdir(parents=True, exist_ok=True)
            project_dir: Path | None = None
            if reuse_latest:
                project_dir = latest_project_dir(root, scenario_id=scenario_id)
            if project_dir is None:
                run.append("Creating new project")
                project_dir, _ = init_project(
                    root,
                    scenario_id=ScenarioId(scenario_id),
                    mode=RunMode.DEMO,
                )
            else:
                run.append(f"Reusing project {project_dir.name}")

            run.project_id = project_dir.name
            run.project_path = str(project_dir)
            run.touch()

            if run.cancel_requested:
                run.status = "cancelled"
                run.message = "Cancelled before plan"
                run.append("Cancelled")
                return

            if "plan" in actions:
                run.stage = "plan"
                run.message = "Planning (research → keyframes → review)"
                run.append("plan starting")
                assets = settings.geowave_assets_root
                if not assets.is_absolute():
                    # Prefer repo assets even if process cwd was changed (tests/UI).
                    assets = Path.cwd() / assets
                    if not assets.exists():
                        # Fall back: walk up from this file to find assets/golden
                        here = Path(__file__).resolve()
                        for parent in here.parents:
                            candidate = parent / "assets" / "golden"
                            if candidate.exists():
                                assets = candidate
                                break
                result = run_plan(
                    project_dir,
                    settings=settings,
                    force_fixture=fixture,
                    force_live=False,
                    golden_root=assets,
                )
                run.result["plan"] = {
                    "live": result.live,
                    "llm_name": result.llm_name,
                    "timeline_score": result.timeline_review.overall_score,
                    "timeline_gate": result.timeline_review.gate_label,
                    "video_score": result.video_review.overall_score,
                }
                run.append(
                    f"plan done live={result.live} "
                    f"timeline={result.timeline_review.overall_score:.1f} "
                    f"[{result.timeline_review.gate_label}]"
                )

            if run.cancel_requested:
                run.status = "cancelled"
                run.stage = "cancelled"
                run.message = "Cancelled after plan"
                run.append("Cancelled")
                return

            if "execute" in actions:
                run.stage = "execute"
                run.message = "Executing (validation + desktop)"
                run.append("execute starting")
                ex = run_execute(
                    project_dir,
                    execute_mode=execute_mode,
                    force_dry_run=False if live_desktop else None,
                    settings=settings,
                )
                run.result["execute"] = {
                    "blocked": ex.blocked,
                    "dry_run": ex.dry_run,
                    "mode": ex.mode,
                    "validation": ex.validation.decision.value,
                    "validation_message": ex.validation.message,
                }
                run.append(
                    f"execute done blocked={ex.blocked} dry_run={ex.dry_run} "
                    f"validation={ex.validation.decision.value}"
                )

            run.status = "succeeded"
            run.stage = "done"
            run.message = "Run complete"
            run.touch()
        except Exception as exc:  # noqa: BLE001 — surface to UI
            run.status = "failed"
            run.stage = "failed"
            run.message = str(exc)
            run.error = traceback.format_exc()
            run.append(f"ERROR: {exc}")
            run.touch()


RUN_MANAGER = RunManager()
