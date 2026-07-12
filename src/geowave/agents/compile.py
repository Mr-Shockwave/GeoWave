from __future__ import annotations

import json
from pathlib import Path

from geowave.artifacts.store import ArtifactStore
from geowave.compiler.keyframes import compile_keyframes
from geowave.config import Settings, get_settings
from geowave.models.camera import CameraPlan
from geowave.models.common import ArtifactKind
from geowave.models.elevation import ElevationProfile
from geowave.models.project import ProjectConfig
from geowave.models.route import RouteArtifact


def run_compile(
    project_dir: Path,
    *,
    settings: Settings | None = None,
) -> tuple[Path, Path]:
    """Compile latest camera/route/elevation into keyframes + studio_ops."""
    settings = settings or get_settings()
    store = ArtifactStore(project_dir)
    store.ensure_layout()

    config_path = store.latest(ArtifactKind.PROJECT_CONFIG, "project_config")
    camera_path = store.latest(ArtifactKind.CAMERA_PLAN, "camera_plan", suffix=".yaml")
    if camera_path is None:
        camera_path = store.latest(ArtifactKind.CAMERA_PLAN, "camera_plan", suffix=".json")
    route_path = store.latest(ArtifactKind.ROUTE, "route")
    elev_path = store.latest(ArtifactKind.ELEVATION, "elevation_profile")
    if not all([config_path, camera_path, route_path, elev_path]):
        raise FileNotFoundError(
            "Missing artifacts for compile; run geowave plan first "
            "(need project_config, camera_plan, route, elevation_profile)"
        )

    config = store.read_model(config_path, ProjectConfig)
    camera = store.read_model(camera_path, CameraPlan)
    route = store.read_model(route_path, RouteArtifact)
    elevation = store.read_model(elev_path, ElevationProfile)

    artifact, ops = compile_keyframes(
        camera,
        route,
        elevation,
        project_id=config.project_id,
        scenario_id=config.scenario_id,
        mode=config.mode,
        settings=settings,
    )
    keyframes_path = store.write_model(ArtifactKind.KEYFRAMES, "keyframes", artifact)
    ops_path = store.next_version_path(ArtifactKind.DESKTOP_OP, "studio_ops", ".json")
    ops_path.write_text(
        json.dumps([op.model_dump(mode="json") for op in ops], indent=2) + "\n",
        encoding="utf-8",
    )
    return keyframes_path, ops_path
