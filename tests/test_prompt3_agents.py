from pathlib import Path

from geowave.agents.camera import _parse_llm_plan, _template_plan
from geowave.agents.pipeline import resolve_live, run_plan
from geowave.config import Settings
from geowave.elevation.terrarium import decode_terrarium_rgb
from geowave.models.common import RunMode, ScenarioId
from geowave.project.init import init_project


ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "assets" / "golden"


def test_terrarium_rgb_sea_levelish() -> None:
    # Terrarium: elev = R*256 + G + B/256 - 32768; mid gray ~0
    assert decode_terrarium_rgb(128, 0, 0) == 0.0


def test_resolve_live_defaults() -> None:
    s = Settings(openai_api_key="sk-test", hcompany_base_url=None)
    assert resolve_live(s) is True
    assert resolve_live(s, force_fixture=True) is False
    empty = Settings(openai_api_key=None, hcompany_base_url=None)
    assert resolve_live(empty) is False


def test_template_durations_locked() -> None:
    from geowave.models.common import ArtifactKind, ArtifactMeta
    from geowave.models.project import ProjectConfig

    meta = ArtifactMeta(
        id="x",
        project_id="p",
        kind=ArtifactKind.PROJECT_CONFIG,
        created_by="t",
        scenario_id=ScenarioId.CYCLING_DOWNTOWN,
        mode=RunMode.DEMO,
    )
    cfg = ProjectConfig(
        meta=meta,
        title="Cycling downtown",
        prompt="Cycling downtown",
        scenario_id=ScenarioId.CYCLING_DOWNTOWN,
        mode=RunMode.DEMO,
    )
    plan = _template_plan(cfg, 15.0)
    assert abs(sum(s.duration_s for s in plan.shots) - 15.0) < 1e-6


def test_llm_camera_rescale_to_locked_duration() -> None:
    from geowave.models.common import ArtifactKind, ArtifactMeta
    from geowave.models.project import ProjectConfig

    meta = ArtifactMeta(
        id="x",
        project_id="p",
        kind=ArtifactKind.PROJECT_CONFIG,
        created_by="t",
        scenario_id=ScenarioId.CYCLING_DOWNTOWN,
        mode=RunMode.DEMO,
    )
    cfg = ProjectConfig(
        meta=meta,
        title="Cycling downtown",
        prompt="Cycling downtown",
        scenario_id=ScenarioId.CYCLING_DOWNTOWN,
        mode=RunMode.DEMO,
    )
    raw = """
    {
      "shots": [
        {"shot_id": "a", "movement": "follow_trail", "duration_s": 10, "target": "t"},
        {"shot_id": "b", "movement": "orbit", "duration_s": 10, "target": "t"}
      ],
      "notes": "test"
    }
    """
    plan = _parse_llm_plan(cfg, 15.0, raw, "test")
    assert abs(plan.total_duration_s - 15.0) < 1e-6
    assert abs(sum(s.duration_s for s in plan.shots) - 15.0) < 1e-6


def test_plan_fixture_pipeline(tmp_path: Path) -> None:
    project_dir, _ = init_project(
        tmp_path,
        scenario_id=ScenarioId.CYCLING_DOWNTOWN,
        project_id="prompt3-fixture",
    )
    result = run_plan(
        project_dir,
        force_fixture=True,
        golden_root=GOLDEN,
    )
    assert result.live is False
    assert result.research_path.exists()
    assert result.route_path.exists()
    assert result.elevation_path.exists()
    assert result.camera_path.exists()
    assert result.keyframes_path.exists()
    assert result.studio_ops_path.exists()
