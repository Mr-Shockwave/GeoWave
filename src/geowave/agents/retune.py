"""Camera retune — adjust altitudes / density and recompile without full plan."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from uuid import uuid4

from geowave.agents.compile import run_compile
from geowave.agents.review import run_review
from geowave.artifacts.store import ArtifactStore
from geowave.config import Settings, get_settings
from geowave.models.camera import CameraPlan
from geowave.models.common import ArtifactKind
from geowave.models.project import ProjectConfig
from geowave.models.review import TimelineReview, VideoReview


def run_retune(
    project_dir: Path,
    *,
    altitude_boost_m: float = 0.0,
    dense: bool = False,
    review: bool = True,
    settings: Settings | None = None,
) -> tuple[Path, Path, Path | None, TimelineReview | None, VideoReview | None]:
    """
    Load latest camera plan, optionally boost altitudes, write new version,
    recompile keyframes (optionally dense), optionally re-run review.
    """
    settings = settings or get_settings()
    if dense:
        settings = settings.model_copy(update={"keyframe_density": "dense"})

    store = ArtifactStore(project_dir)
    store.ensure_layout()
    config_path = store.latest(ArtifactKind.PROJECT_CONFIG, "project_config")
    camera_path = store.latest(ArtifactKind.CAMERA_PLAN, "camera_plan", suffix=".yaml")
    if camera_path is None:
        camera_path = store.latest(ArtifactKind.CAMERA_PLAN, "camera_plan", suffix=".json")
    if config_path is None or camera_path is None:
        raise FileNotFoundError(
            "Need project_config + camera_plan. Run geowave plan (or copy golden) first."
        )

    config = store.read_model(config_path, ProjectConfig)
    camera = store.read_model(camera_path, CameraPlan)
    tuned = deepcopy(camera)
    tuned.meta = camera.meta.model_copy(
        update={
            "id": str(uuid4()),
            "created_by": "camera_retune",
            "extra": {
                **dict(camera.meta.extra or {}),
                "retune": {
                    "altitude_boost_m": altitude_boost_m,
                    "dense": dense,
                    "source": camera_path.name,
                },
            },
        }
    )
    if altitude_boost_m:
        new_shots = []
        for shot in tuned.shots:
            alt = shot.altitude_m
            if alt is not None:
                shot = shot.model_copy(update={"altitude_m": alt + altitude_boost_m})
            new_shots.append(shot)
        tuned.shots = new_shots
        note = tuned.notes or ""
        tuned.notes = (note + f"\n[retune] altitude_boost_m={altitude_boost_m}").strip()

    new_camera_path = store.write_model(
        ArtifactKind.CAMERA_PLAN, "camera_plan", tuned, fmt="yaml"
    )
    kf_path, ops_path = run_compile(project_dir, settings=settings)

    timeline = video = None
    review_paths: Path | None = None
    if review:
        t_path, v_path, timeline, video = run_review(
            project_dir, settings=settings, prefer_llm=False
        )
        review_paths = t_path
        _ = v_path

    return new_camera_path, kf_path, review_paths, timeline, video
