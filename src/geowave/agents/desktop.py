"""Desktop execution pipeline — HoloDesktop CLI for Earth Studio."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from geowave.artifacts.store import ArtifactStore
from geowave.config import SCENARIO_DURATION_S, Settings, get_settings
from geowave.models.common import ArtifactKind, ScenarioId
from geowave.models.desktop import ExecutionTrace
from geowave.models.keyframes import KeyframesArtifact
from geowave.models.project import ProjectConfig
from geowave.ports import ValidationDecision, ValidationRequest, ValidationResult
from geowave.ports.mock_executor import MockExecutor
from geowave.tools_hcompany.holo_adapter import HoloDesktopExecutor, holo_available
from geowave.tools_hcompany.tasks import (
    demo_ops_placeholder,
    demo_task_cycling_my_maps,
    demo_task_yosemite_import,
    lab_task_apply_keyframes,
)
from geowave.validation import build_validation_port


@dataclass
class ExecuteResult:
    project_dir: Path
    mode: str
    dry_run: bool
    holo_found: bool
    task: str
    esp_path: Path
    trace_path: Path | None
    task_path: Path
    validation_path: Path
    validation: ValidationResult
    trace: ExecutionTrace | None
    blocked: bool


def resolve_esp_path(scenario: ScenarioId, assets_root: Path) -> Path:
    if scenario == ScenarioId.YOSEMITE_BACKUP:
        return assets_root / "yosemite_backup" / "Yosemite.esp"
    return assets_root / "cycling_downtown" / "Cycling downtown.esp"


def resolve_kmz_path(scenario: ScenarioId, assets_root: Path) -> Path | None:
    if scenario == ScenarioId.YOSEMITE_BACKUP:
        p = assets_root / "yosemite_backup" / "route.kmz"
        return p if p.exists() else None
    return None


def run_execute(
    project_dir: Path,
    *,
    execute_mode: str = "demo",
    settings: Settings | None = None,
    force_dry_run: bool | None = None,
    skip_validation: bool = False,
) -> ExecuteResult:
    settings = settings or get_settings()
    store = ArtifactStore(project_dir)
    store.ensure_layout()

    config_path = store.latest(ArtifactKind.PROJECT_CONFIG, "project_config")
    if config_path is None:
        raise FileNotFoundError("Missing project_config; run geowave init first")
    config = store.read_model(config_path, ProjectConfig)

    assets = settings.geowave_assets_root
    if not assets.is_absolute():
        assets = Path.cwd() / assets

    esp_path = resolve_esp_path(config.scenario_id, assets)
    duration = SCENARIO_DURATION_S.get(config.scenario_id.value, 20.0)
    dry = settings.dry_run if force_dry_run is None else force_dry_run
    found = holo_available()

    ops = demo_ops_placeholder(config.scenario_id)

    if execute_mode == "lab":
        kf_path = store.latest(ArtifactKind.KEYFRAMES, "keyframes")
        if kf_path is None:
            raise FileNotFoundError("No keyframes; run geowave plan/compile first")
        keyframes = store.read_model(kf_path, KeyframesArtifact)
        lab_style = (
            "first_person"
            if config.scenario_id == ScenarioId.YOSEMITE_BACKUP
            else "generic"
        )
        task = lab_task_apply_keyframes(
            esp_path=esp_path, keyframes=keyframes, style=lab_style
        )
        ops = [
            *ops,
            type(ops[0])(
                op="KEYFRAME_UPSERT_BATCH",
                args={"count": min(12, len(keyframes.samples)), "style": lab_style},
            ),
        ]
        action = "execute_lab"
    elif config.scenario_id == ScenarioId.YOSEMITE_BACKUP:
        kmz = resolve_kmz_path(config.scenario_id, assets)
        if kmz is None:
            raise FileNotFoundError(
                "Yosemite route.kmz missing under assets/golden/yosemite_backup/"
            )
        task = demo_task_yosemite_import(
            esp_path=esp_path, kmz_path=kmz, duration_s=duration
        )
        action = "execute_demo"
    else:
        task = demo_task_cycling_my_maps(esp_path=esp_path, duration_s=duration)
        action = "execute_demo"

    if skip_validation:
        validation = ValidationResult(
            decision=ValidationDecision.APPROVE,
            adapter="skipped",
            message="validation skipped",
        )
    else:
        gate = build_validation_port(settings)
        validation = gate.evaluate(
            ValidationRequest(
                action=action,
                reason=f"geowave execute --mode {execute_mode}",
                irreversible=True,
                metadata={
                    "scenario": config.scenario_id.value,
                    "esp": str(esp_path),
                    "dry_run": dry,
                },
            )
        )

    validation_path = project_dir / "logs" / "last_validation.json"
    validation_path.parent.mkdir(parents=True, exist_ok=True)
    validation_path.write_text(validation.model_dump_json(indent=2) + "\n", encoding="utf-8")

    task_path = project_dir / "logs" / "last_holo_task.txt"
    task_path.write_text(task + "\n", encoding="utf-8")

    if validation.decision != ValidationDecision.APPROVE:
        return ExecuteResult(
            project_dir=project_dir,
            mode=execute_mode,
            dry_run=True,
            holo_found=found,
            task=task,
            esp_path=esp_path,
            trace_path=None,
            task_path=task_path,
            validation_path=validation_path,
            validation=validation,
            trace=None,
            blocked=True,
        )

    if dry or not found:
        trace = MockExecutor().execute(
            ops,
            dry_run=True,
            project_id=config.project_id,
            scenario_id=config.scenario_id,
            mode=config.mode,
        )
        trace.meta.extra = {
            **trace.meta.extra,
            "task": task[:500],
            "holo_found": found,
            "execute_mode": execute_mode,
            "esp": str(esp_path),
            "validation": validation.model_dump(mode="json"),
            "note": "dry_run or holo not on PATH — no desktop control",
        }
    else:
        holo = HoloDesktopExecutor(
            max_steps=100,
            max_time_s=900,
            runs_dir=project_dir / "logs" / "holo_runs",
        )
        trace = holo.execute(
            ops,
            dry_run=False,
            project_id=config.project_id,
            scenario_id=config.scenario_id,
            mode=config.mode,
            task_override=task,
        )
        trace.meta.extra = {
            **trace.meta.extra,
            "execute_mode": execute_mode,
            "esp": str(esp_path),
            "validation": validation.model_dump(mode="json"),
        }

    trace_path = store.write_model(ArtifactKind.EXECUTION_TRACE, "execution_trace", trace)
    return ExecuteResult(
        project_dir=project_dir,
        mode=execute_mode,
        dry_run=trace.dry_run,
        holo_found=found,
        task=task,
        esp_path=esp_path,
        trace_path=trace_path,
        task_path=task_path,
        validation_path=validation_path,
        validation=validation,
        trace=trace,
        blocked=False,
    )
