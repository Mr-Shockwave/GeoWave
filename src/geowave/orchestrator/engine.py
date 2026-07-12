"""Orchestrated end-to-end Demo / Lab / Product runs."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable
from uuid import uuid4

from geowave.agents.desktop import resolve_esp_path, run_execute
from geowave.agents.pipeline import run_plan
from geowave.project.paths import latest_project_dir, project_root
from geowave.config import Settings, get_settings
from geowave.models.common import RunMode, ScenarioId
from geowave.orchestrator.logging import StageLogger
from geowave.orchestrator.policy import ModePolicy
from geowave.orchestrator.states import Stage
from geowave.orchestrator.errors import friendly_error
from geowave.project.init import init_project


CancelCheck = Callable[[], bool]
ProgressCb = Callable[[str, str, str], None]  # stage, status, message


@dataclass
class DemoResult:
    ok: bool
    mode: str
    scenario_id: str
    project_dir: Path
    final_stage: str
    used_fallback: bool = False
    dry_run: bool = True
    blocked: bool = False
    message: str = ""
    timeline_score: float | None = None
    timeline_gate: str | None = None
    video_score: float | None = None
    validation_decision: str | None = None
    stages: list[str] = field(default_factory=list)
    log_jsonl: Path | None = None
    log_human: Path | None = None
    extras: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "mode": self.mode,
            "scenario_id": self.scenario_id,
            "project_id": self.project_dir.name,
            "project_path": str(self.project_dir),
            "final_stage": self.final_stage,
            "used_fallback": self.used_fallback,
            "dry_run": self.dry_run,
            "blocked": self.blocked,
            "message": self.message,
            "timeline_score": self.timeline_score,
            "timeline_gate": self.timeline_gate,
            "video_score": self.video_score,
            "validation_decision": self.validation_decision,
            "stages": self.stages,
            "log_jsonl": str(self.log_jsonl) if self.log_jsonl else None,
            "log_human": str(self.log_human) if self.log_human else None,
            "extras": self.extras,
        }


def _resolve_assets(settings: Settings) -> Path:
    assets = settings.geowave_assets_root
    if not assets.is_absolute():
        assets = Path.cwd() / assets
    if assets.exists():
        return assets
    here = Path(__file__).resolve()
    for parent in here.parents:
        candidate = parent / "assets" / "golden"
        if candidate.exists():
            return candidate
    return assets


def _write_product_brief(project_dir: Path, logger: StageLogger) -> Path:
    brief = {
        "id": str(uuid4()),
        "title": "GeoWave product brief",
        "note": "Research + route + camera pack pointer (CU optional)",
        "project": project_dir.name,
        "artifacts": {
            "research": "artifacts/research/",
            "route": "artifacts/routes/",
            "camera": "artifacts/camera/",
            "keyframes": "artifacts/keyframes/",
        },
    }
    path = project_dir / "artifacts" / "product_brief.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(brief, indent=2) + "\n", encoding="utf-8")
    logger.event(Stage.PRODUCT_BRIEF.value, "ok", f"wrote {path.name}")
    return path


def _attach_demo_fallback(
    project_dir: Path,
    scenario: ScenarioId,
    assets: Path,
    logger: StageLogger,
    reason: str,
) -> dict[str, Any]:
    logger.event(Stage.DEMO_FALLBACK.value, "enter", reason)
    esp = resolve_esp_path(scenario, assets)
    mp4 = assets / scenario.value / "render" / "final.mp4"
    manifest = {
        "fallback": True,
        "reason": reason,
        "esp": str(esp) if esp.exists() else None,
        "mp4": str(mp4) if mp4.exists() else None,
        "note": "Live stage failed or was skipped; golden deliverables attached for Demo present",
    }
    out = project_dir / "logs" / "demo_fallback.json"
    out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    logger.event(
        Stage.DEMO_FALLBACK.value,
        "ok",
        f"esp={'yes' if esp.exists() else 'missing'} mp4={'yes' if mp4.exists() else 'missing'}",
    )
    return manifest


def run_orchestrated(
    *,
    scenario_id: str = "cycling_downtown",
    mode: RunMode | str = RunMode.DEMO,
    fixture: bool = True,
    live_desktop: bool = False,
    reuse_latest: bool = True,
    skip_execute: bool = False,
    settings: Settings | None = None,
    cancel_check: CancelCheck | None = None,
    on_progress: ProgressCb | None = None,
    on_log_line: Callable[[str], None] | None = None,
) -> DemoResult:
    """
    End-to-end orchestrated run.

    Defaults tuned for Demo stability:
    - fixture planning (offline golden)
    - dry-run desktop unless live_desktop=True
    - Demo golden fallback on execute failure
    """
    settings = settings or get_settings()
    run_mode = RunMode(mode.value if isinstance(mode, RunMode) else mode)
    policy = ModePolicy.for_mode(run_mode)
    scenario = ScenarioId(scenario_id)
    assets = _resolve_assets(settings)
    stages_hit: list[str] = []

    def cancelled() -> bool:
        return bool(cancel_check and cancel_check())

    def progress(stage: Stage, status: str, message: str = "") -> None:
        stages_hit.append(f"{stage.value}:{status}")
        if on_progress:
            on_progress(stage.value, status, message)

    # --- INIT / project ---
    root = project_root(settings)
    root.mkdir(parents=True, exist_ok=True)
    project_dir: Path | None = None
    if reuse_latest:
        project_dir = latest_project_dir(root, scenario_id=scenario.value)
    if project_dir is None:
        from datetime import datetime

        stamp = datetime.now().strftime("%H%M%S")
        project_dir, _ = init_project(
            root,
            scenario_id=scenario,
            mode=run_mode,
            project_id=f"{scenario.value}-{stamp}-{uuid4().hex[:6]}",
        )

    logger = StageLogger(project_dir, on_line=on_log_line)
    progress(Stage.INIT, "ok", project_dir.name)
    logger.event(
        Stage.INIT.value,
        "ok",
        project_dir.name,
        mode=run_mode.value,
        scenario=scenario.value,
        fixture=fixture,
    )

    if cancelled():
        logger.event(Stage.CANCELLED.value, "ok", "before intake")
        return DemoResult(
            ok=False,
            mode=run_mode.value,
            scenario_id=scenario.value,
            project_dir=project_dir,
            final_stage=Stage.CANCELLED.value,
            message="Cancelled",
            stages=stages_hit,
            log_jsonl=logger.jsonl_path,
            log_human=logger.human_path,
        )

    progress(Stage.INTAKE, "ok", scenario.value)
    logger.event(Stage.INTAKE.value, "ok", f"scenario={scenario.value}")

    result = DemoResult(
        ok=False,
        mode=run_mode.value,
        scenario_id=scenario.value,
        project_dir=project_dir,
        final_stage=Stage.INIT.value,
        dry_run=not live_desktop,
        stages=stages_hit,
        log_jsonl=logger.jsonl_path,
        log_human=logger.human_path,
    )

    # --- PLAN spine (research → review) ---
    attempts = 1 + max(0, policy.max_plan_retries)
    plan_error: Exception | None = None
    plan_result = None
    for attempt in range(1, attempts + 1):
        if cancelled():
            logger.event(Stage.CANCELLED.value, "ok", "during plan")
            result.final_stage = Stage.CANCELLED.value
            result.message = "Cancelled"
            return result
        try:
            logger.event(Stage.RESEARCH.value, "enter", f"attempt={attempt} fixture={fixture}")
            plan_result = run_plan(
                project_dir,
                settings=settings,
                force_fixture=fixture,
                force_live=False,
                golden_root=assets,
            )
            # Map bundled plan to finer stages for logs
            for st in (
                Stage.RESEARCH,
                Stage.ROUTE,
                Stage.ELEVATION_PROFILE,
                Stage.CAMERA_PLAN,
                Stage.CONSTRAINT_CHECK,
                Stage.TIMELINE_REVIEW,
                Stage.VIDEO_REVIEW,
            ):
                progress(st, "ok")
                logger.event(st.value, "ok", "via run_plan")
            result.timeline_score = plan_result.timeline_review.overall_score
            result.timeline_gate = plan_result.timeline_review.gate_label
            result.video_score = plan_result.video_review.overall_score
            result.extras["plan_live"] = plan_result.live
            result.extras["llm_name"] = plan_result.llm_name
            logger.event(
                Stage.TIMELINE_REVIEW.value,
                "score",
                f"{plan_result.timeline_review.overall_score:.1f} "
                f"[{plan_result.timeline_review.gate_label}]",
            )
            # Soft gates: Demo never deadlocks on score
            if (
                not policy.soft_review_gates
                and plan_result.timeline_review.overall_score < 70
            ):
                logger.event(
                    Stage.HUMAN_REVIEW.value,
                    "warn",
                    "Lab score <70 — continuing with best artifact (no hard kill)",
                )
            plan_error = None
            break
        except Exception as exc:  # noqa: BLE001
            plan_error = exc
            soft = friendly_error(exc, stage=Stage.RESEARCH.value)
            logger.event(Stage.FAILED.value, "error", soft, attempt=attempt, detail=str(exc))
            if attempt >= attempts:
                break

    if plan_error is not None or plan_result is None:
        soft = friendly_error(plan_error or RuntimeError("plan failed"), stage="PLAN")
        if policy.allow_golden_fallback:
            manifest = _attach_demo_fallback(
                project_dir, scenario, assets, logger, soft
            )
            result.used_fallback = True
            result.extras["fallback"] = manifest
            progress(Stage.DEMO_FALLBACK, "ok")
            progress(Stage.DELIVER, "ok")
            progress(Stage.COMPLETE, "ok")
            logger.event(Stage.DELIVER.value, "ok", "fallback deliver")
            logger.event(Stage.COMPLETE.value, "ok")
            result.ok = True
            result.final_stage = Stage.COMPLETE.value
            result.message = f"Demo fallback — {soft}"
            return result
        progress(Stage.FAILED, "error", soft)
        result.final_stage = Stage.FAILED.value
        result.message = soft
        return result

    if cancelled():
        logger.event(Stage.CANCELLED.value, "ok", "after plan")
        result.final_stage = Stage.CANCELLED.value
        result.message = "Cancelled"
        return result

    # --- PRODUCT brief ---
    if policy.write_product_brief:
        brief_path = _write_product_brief(project_dir, logger)
        result.extras["product_brief"] = str(brief_path)
        progress(Stage.PRODUCT_BRIEF, "ok")
        progress(Stage.DELIVER, "ok")
        progress(Stage.COMPLETE, "ok")
        logger.event(Stage.DELIVER.value, "ok", "product brief")
        logger.event(Stage.COMPLETE.value, "ok")
        result.ok = True
        result.final_stage = Stage.COMPLETE.value
        result.message = "Product brief written (desktop CU skipped)"
        return result

    # --- EXECUTE ---
    if skip_execute or policy.execute_desktop_mode == "none":
        progress(Stage.DELIVER, "ok", "execute skipped")
        progress(Stage.COMPLETE, "ok")
        logger.event(Stage.DELIVER.value, "ok", "execute skipped")
        logger.event(Stage.COMPLETE.value, "ok")
        result.ok = True
        result.final_stage = Stage.COMPLETE.value
        result.message = "Plan+review complete; execute skipped"
        return result

    execute_mode = policy.execute_desktop_mode
    progress(Stage.DESKTOP_SETUP, "enter")
    logger.event(Stage.DESKTOP_SETUP.value, "enter", f"mode={execute_mode}")
    try:
        # Finer labels for Demo import vs Lab keyframe apply
        if execute_mode == "lab":
            progress(Stage.DESKTOP_APPLY_KEYFRAMES, "enter")
            logger.event(Stage.DESKTOP_APPLY_KEYFRAMES.value, "enter")
        else:
            progress(Stage.DESKTOP_IMPORT, "enter")
            logger.event(Stage.DESKTOP_IMPORT.value, "enter")

        ex = run_execute(
            project_dir,
            execute_mode=execute_mode,
            force_dry_run=False if live_desktop else True,
            settings=settings,
        )
        result.dry_run = ex.dry_run
        result.blocked = ex.blocked
        result.validation_decision = ex.validation.decision.value
        result.extras["execute"] = {
            "blocked": ex.blocked,
            "dry_run": ex.dry_run,
            "holo_found": ex.holo_found,
            "validation": ex.validation.decision.value,
            "message": ex.validation.message,
        }
        logger.event(
            Stage.DESKTOP_VERIFY.value,
            "ok" if not ex.blocked else "blocked",
            f"validation={ex.validation.decision.value} dry_run={ex.dry_run}",
        )
        progress(Stage.DESKTOP_VERIFY, "ok" if not ex.blocked else "blocked")

        if ex.blocked:
            soft = friendly_error(
                RuntimeError(f"validation blocked: {ex.validation.message}"),
                stage=Stage.DESKTOP_VERIFY.value,
            )
            if policy.allow_golden_fallback:
                manifest = _attach_demo_fallback(
                    project_dir,
                    scenario,
                    assets,
                    logger,
                    soft,
                )
                result.used_fallback = True
                result.extras["fallback"] = manifest
                progress(Stage.DEMO_FALLBACK, "ok")
            else:
                result.final_stage = Stage.FAILED.value
                result.message = soft
                progress(Stage.FAILED, "error", result.message)
                return result
    except Exception as exc:  # noqa: BLE001
        soft = friendly_error(exc, stage=Stage.DESKTOP_VERIFY.value)
        logger.event(Stage.DESKTOP_VERIFY.value, "error", soft, detail=str(exc))
        if policy.allow_golden_fallback:
            manifest = _attach_demo_fallback(
                project_dir, scenario, assets, logger, soft
            )
            result.used_fallback = True
            result.extras["fallback"] = manifest
            progress(Stage.DEMO_FALLBACK, "ok")
        else:
            result.final_stage = Stage.FAILED.value
            result.message = soft
            progress(Stage.FAILED, "error", soft)
            return result

    progress(Stage.DELIVER, "ok")
    progress(Stage.COMPLETE, "ok")
    logger.event(Stage.DELIVER.value, "ok")
    logger.event(Stage.COMPLETE.value, "ok")
    result.ok = True
    result.final_stage = Stage.COMPLETE.value
    result.message = "Orchestrated run complete"
    if result.used_fallback:
        result.message += " (with Demo fallback)"
    return result
