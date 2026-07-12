from pathlib import Path

from geowave.agents.desktop import run_execute
from geowave.compiler.keyframes import compile_keyframes
from geowave.config import Settings
from geowave.golden import load_golden_pack
from geowave.models.common import RunMode, ScenarioId
from geowave.project.init import init_project
from geowave.tools_hcompany.holo_adapter import holo_available
from geowave.tools_hcompany.tasks import demo_task_cycling_my_maps


ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "assets" / "golden"


def test_yosemite_compile_is_first_person_on_path() -> None:
    pack = load_golden_pack("yosemite_backup", golden_root=GOLDEN)
    artifact, ops = compile_keyframes(
        pack.camera_plan,
        pack.route,
        pack.elevation,
        project_id="golden-yosemite_backup",
        scenario_id=ScenarioId.YOSEMITE_BACKUP,
        mode=RunMode.DEMO,
        settings=Settings(keyframe_density="sparse"),
    )
    assert artifact.meta.extra.get("style_primary") == "first_person"
    # On-path: camera lat/lon should match target (POV)
    s0 = artifact.samples[0]
    assert s0.target_latitude is not None
    assert abs(s0.latitude - s0.target_latitude) < 1e-9
    assert abs(s0.longitude - (s0.target_longitude or 0)) < 1e-9
    assert ops and ops[0].op == "KEYFRAME_UPSERT"
    assert abs(artifact.samples[-1].time_s - 30.0) < 0.05


def test_cycling_demo_task_mentions_my_maps() -> None:
    esp = GOLDEN / "cycling_downtown" / "Cycling downtown.esp"
    task = demo_task_cycling_my_maps(esp_path=esp, duration_s=15)
    assert "My Maps" in task
    assert "Arguello" in task
    assert str(esp.resolve()) in task or "Cycling downtown.esp" in task
    assert "CYCLING" in task or "cycling" in task
    assert "Never change the start or finish" in task
    assert "SEARCH BAR" in task
    assert "Microsoft Edge" in task
    assert "NOT Google Chrome" in task or "not Chrome" in task.lower()


def test_execute_demo_dry_run(tmp_path: Path) -> None:
    project_dir, _ = init_project(
        tmp_path,
        scenario_id=ScenarioId.CYCLING_DOWNTOWN,
        project_id="prompt5-exec",
    )
    # plan fixture artifacts not strictly required for demo task text, but execute needs config only
    result = run_execute(project_dir, execute_mode="demo", force_dry_run=True)
    assert result.dry_run is True
    assert result.blocked is False
    assert result.validation.decision.value == "approve"
    assert result.task_path.exists()
    assert result.validation_path.exists()
    assert "My Maps" in result.task_path.read_text(encoding="utf-8")
    assert result.trace_path is not None and result.trace_path.exists()


def test_holo_availability_is_bool() -> None:
    assert isinstance(holo_available(), bool)
