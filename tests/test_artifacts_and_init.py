from pathlib import Path

from geowave.artifacts.store import ArtifactStore
from geowave.models.camera import CameraPlan, Movement, Shot
from geowave.models.common import ArtifactKind, ArtifactMeta, RunMode, ScenarioId
from geowave.models.route import RouteArtifact, RoutePoint
from geowave.project.init import init_project, make_project_id, slugify


def test_slugify_and_project_id() -> None:
    assert slugify("Cycling downtown") == "cycling-downtown"
    assert make_project_id("Cycling downtown", when=__import__("datetime").date(2026, 7, 12)) == (
        "2026-07-12-cycling-downtown"
    )


def test_init_project_creates_layout_and_config(tmp_path: Path) -> None:
    project_dir, config = init_project(
        tmp_path,
        scenario_id=ScenarioId.CYCLING_DOWNTOWN,
        mode=RunMode.DEMO,
        project_id="2026-07-12-cycling-downtown",
    )
    assert project_dir.exists()
    assert (project_dir / "artifacts" / "camera").is_dir()
    assert (project_dir / "artifacts" / "routes").is_dir()
    assert config.scenario_id == ScenarioId.CYCLING_DOWNTOWN
    assert "Picnic Lookout" in config.prompt

    store = ArtifactStore(project_dir)
    latest = store.latest(ArtifactKind.PROJECT_CONFIG, "project_config")
    assert latest is not None
    loaded = store.read_model(latest, type(config))
    assert loaded.project_id == "2026-07-12-cycling-downtown"


def test_artifact_store_versions_never_overwrite(tmp_path: Path) -> None:
    project_dir, _ = init_project(
        tmp_path,
        scenario_id=ScenarioId.CYCLING_DOWNTOWN,
        project_id="test-route-versions",
    )
    store = ArtifactStore(project_dir)
    meta = ArtifactMeta(
        id="r1",
        project_id="test-route-versions",
        kind=ArtifactKind.ROUTE,
        created_by="test",
        scenario_id=ScenarioId.CYCLING_DOWNTOWN,
        mode=RunMode.DEMO,
    )
    route = RouteArtifact(
        meta=meta,
        points=[
            RoutePoint(latitude=37.791, longitude=-122.455, name="Picnic Lookout"),
            RoutePoint(latitude=37.781, longitude=-122.447, name="Arguello & Geary"),
        ],
        source="test",
    )
    p1 = store.write_model(ArtifactKind.ROUTE, "route", route)
    p2 = store.write_model(ArtifactKind.ROUTE, "route", route)
    assert p1.name == "route_v1.json"
    assert p2.name == "route_v2.json"
    assert p1.exists() and p2.exists()


def test_camera_plan_yaml_roundtrip(tmp_path: Path) -> None:
    project_dir, _ = init_project(
        tmp_path,
        scenario_id=ScenarioId.CYCLING_DOWNTOWN,
        project_id="test-camera-yaml",
    )
    store = ArtifactStore(project_dir)
    meta = ArtifactMeta(
        id="c1",
        project_id="test-camera-yaml",
        kind=ArtifactKind.CAMERA_PLAN,
        created_by="test",
        scenario_id=ScenarioId.CYCLING_DOWNTOWN,
        mode=RunMode.DEMO,
    )
    plan = CameraPlan(
        meta=meta,
        shots=[
            Shot(
                shot_id="s1",
                movement=Movement.FOLLOW_TRAIL,
                duration_s=20,
                target="descent",
                altitude_m=180,
            )
        ],
        total_duration_s=20,
    )
    path = store.write_model(ArtifactKind.CAMERA_PLAN, "camera_plan", plan, fmt="yaml")
    loaded = store.read_model(path, CameraPlan)
    assert loaded.shots[0].movement == Movement.FOLLOW_TRAIL
    assert path.suffix == ".yaml"
