"""Decision pipeline: Research → Route → Elevation → Camera → Keyframes → Review."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from geowave.agents.camera import run_camera
from geowave.agents.compile import run_compile
from geowave.agents.research import run_research
from geowave.agents.review import run_review
from geowave.agents.route import run_route
from geowave.artifacts.store import ArtifactStore
from geowave.config import Settings, get_settings
from geowave.elevation.service import build_elevation_profile
from geowave.llm import LlmNotConfiguredError, build_llm
from geowave.models.common import ArtifactKind
from geowave.models.project import ProjectConfig
from geowave.models.review import TimelineReview, VideoReview
from geowave.models.route import RouteArtifact


@dataclass
class PlanResult:
    project_dir: Path
    live: bool
    llm_name: str | None
    research_path: Path
    route_path: Path
    elevation_path: Path
    camera_path: Path
    keyframes_path: Path
    studio_ops_path: Path
    timeline_review_path: Path
    video_review_path: Path
    timeline_review: TimelineReview
    video_review: VideoReview


def resolve_live(settings: Settings, *, force_fixture: bool = False, force_live: bool = False) -> bool:
    if force_fixture:
        return False
    if force_live:
        return True
    return settings.llm_live_ready()


def run_plan(
    project_dir: Path,
    *,
    settings: Settings | None = None,
    force_fixture: bool = False,
    force_live: bool = False,
    golden_root: Path | None = None,
) -> PlanResult:
    settings = settings or get_settings()
    store = ArtifactStore(project_dir)
    store.ensure_layout()

    config_path = store.latest(ArtifactKind.PROJECT_CONFIG, "project_config")
    if config_path is None:
        raise FileNotFoundError(f"No project_config in {project_dir}; run geowave init first")
    config = store.read_model(config_path, ProjectConfig)

    live = resolve_live(settings, force_fixture=force_fixture, force_live=force_live)
    llm = None
    llm_name = None
    if live:
        try:
            llm = build_llm(settings)
            llm_name = llm.name
        except LlmNotConfiguredError:
            live = False

    research_path = run_research(
        config,
        store,
        llm=llm,
        use_live=live,
        golden_root=golden_root,
    )
    route_path = run_route(
        config,
        store,
        use_live=live,
        settings=settings,
        golden_root=golden_root,
        prefer_prepared_kmz_for_yosemite=True,
    )
    route = store.read_model(route_path, RouteArtifact)
    elevation = build_elevation_profile(
        route,
        scenario_id=config.scenario_id,
        mode=config.mode,
        settings=settings,
        project_id=config.project_id,
        use_live=live,
        golden_root=golden_root,
    )
    elevation_path = store.write_model(ArtifactKind.ELEVATION, "elevation_profile", elevation)
    camera_path = run_camera(
        config,
        store,
        route,
        elevation,
        llm=llm,
        use_live=live,
        golden_root=golden_root,
    )
    keyframes_path, studio_ops_path = run_compile(project_dir, settings=settings)

    # Auto review at end of plan: prefer same LLM when live; else heuristic.
    timeline_path, video_path, timeline, video = run_review(
        project_dir,
        settings=settings,
        llm=llm,
        prefer_llm=live,
    )
    return PlanResult(
        project_dir=project_dir,
        live=live,
        llm_name=llm_name,
        research_path=research_path,
        route_path=route_path,
        elevation_path=elevation_path,
        camera_path=camera_path,
        keyframes_path=keyframes_path,
        studio_ops_path=studio_ops_path,
        timeline_review_path=timeline_path,
        video_review_path=video_path,
        timeline_review=timeline,
        video_review=video,
    )
