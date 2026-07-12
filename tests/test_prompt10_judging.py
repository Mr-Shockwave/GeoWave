"""Prompt 10 — judging polish + camera retune."""

from __future__ import annotations

from pathlib import Path

from geowave.agents.pipeline import run_plan
from geowave.agents.retune import run_retune
from geowave.config import Settings
from geowave.models.camera import CameraPlan
from geowave.models.common import ArtifactKind, ScenarioId
from geowave.orchestrator.errors import friendly_error
from geowave.project.init import init_project


def test_friendly_error_holo() -> None:
    msg = friendly_error(RuntimeError("holo not found on PATH"), stage="DESKTOP")
    assert "HoloDesktop" in msg
    assert "recordings" in msg


def test_friendly_error_truncates() -> None:
    msg = friendly_error(RuntimeError("x" * 500))
    assert len(msg) <= 200


def test_retune_altitude_and_dense(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    repo = Path(__file__).resolve().parents[1]
    settings = Settings(
        geowave_project_root=tmp_path / "project",
        geowave_assets_root=repo / "assets" / "golden",
        repo_root=repo,
        dry_run=True,
        keyframe_density="sparse",
    )
    project_dir, _ = init_project(
        tmp_path / "project",
        scenario_id=ScenarioId.CYCLING_DOWNTOWN,
        project_id="retune-test",
    )
    run_plan(project_dir, force_fixture=True, golden_root=repo / "assets" / "golden", settings=settings)

    from geowave.artifacts.store import ArtifactStore

    store = ArtifactStore(project_dir)
    before = store.read_model(
        store.latest(ArtifactKind.CAMERA_PLAN, "camera_plan", suffix=".yaml"),  # type: ignore[arg-type]
        CameraPlan,
    )
    base_alt = before.shots[0].altitude_m or 0.0

    cam_path, kf_path, _, timeline, _ = run_retune(
        project_dir,
        altitude_boost_m=5.0,
        dense=True,
        review=True,
        settings=settings,
    )
    assert cam_path.exists()
    assert kf_path.exists()
    tuned = store.read_model(cam_path, CameraPlan)
    assert tuned.shots[0].altitude_m == base_alt + 5.0
    assert timeline is not None
    assert timeline.overall_score >= 0
