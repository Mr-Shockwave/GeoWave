"""Timeline + Video reviewers — LLM preferred, heuristic fallback."""

from __future__ import annotations

import json
import re
from pathlib import Path
from uuid import uuid4

from geowave.artifacts.store import ArtifactStore
from geowave.config import SCENARIO_DURATION_S, Settings, get_settings
from geowave.constraints.clearance import validate_clearance
from geowave.llm import LlmNotConfiguredError, build_llm
from geowave.llm.port import LlmPort
from geowave.models.camera import CameraPlan
from geowave.models.common import ArtifactKind, ArtifactMeta
from geowave.models.elevation import ElevationProfile
from geowave.models.keyframes import KeyframesArtifact
from geowave.models.project import ProjectConfig
from geowave.models.review import (
    RubricScores,
    TimelineReview,
    VideoReview,
    gate_label_for_score,
)
from geowave.models.route import RouteArtifact


TIMELINE_SYSTEM = """You are GeoWave Timeline Reviewer for Google Earth Studio camera plans.
Score 0-100 for each rubric. Return ONLY JSON:
{
  "scores": {
    "target_visibility": 80,
    "camera_motion": 80,
    "composition": 80,
    "cinematic_language": 80,
    "story_continuity": 80,
    "technical_quality": 80
  },
  "problems": ["..."],
  "suggestions": ["..."]
}
Weights conceptually: visibility 25%, motion 20%, composition 15%, cinematic 15%, story 15%, technical 10%.
Be realistic mid-80s for solid Demo plans; reserve 90+ for excellent.
"""


def _parse_scores_json(raw: str) -> tuple[RubricScores, list[str], list[str]]:
    match = re.search(r"\{[\s\S]*\}", raw)
    if not match:
        raise ValueError("no json")
    data = json.loads(match.group(0))
    scores = RubricScores.model_validate(data["scores"])
    problems = [str(p) for p in (data.get("problems") or [])]
    suggestions = [str(s) for s in (data.get("suggestions") or [])]
    return scores, problems, suggestions


def _heuristic_timeline(
    config: ProjectConfig,
    camera: CameraPlan,
    keyframes: KeyframesArtifact,
    elevation: ElevationProfile,
    settings: Settings,
) -> tuple[RubricScores, list[str], list[str]]:
    problems: list[str] = []
    suggestions: list[str] = []
    duration = SCENARIO_DURATION_S.get(config.scenario_id.value, 20.0)
    shot_dur = sum(s.duration_s for s in camera.shots)
    tech = 88.0
    motion = 82.0
    cinematic = 84.0
    visibility = 83.0
    composition = 81.0
    story = 82.0

    if abs(shot_dur - duration) > 0.2:
        tech -= 8
        problems.append(f"Shot durations sum {shot_dur:.1f}s vs locked {duration}s")
        suggestions.append("Rescale shots to ESP-locked duration")
    if abs((keyframes.samples[-1].time_s if keyframes.samples else 0) - duration) > 0.2:
        tech -= 5
        problems.append("Last keyframe time drifts from locked duration")

    report = validate_clearance(
        keyframes.samples, elevation, min_clearance_m=settings.min_clearance_m
    )
    if not report.ok:
        tech -= 15
        visibility -= 5
        problems.append(f"{len(report.violations)} clearance violations remain")
        suggestions.append("Recompile with enforce_clearance / raise altitude")
    else:
        tech = min(95, tech + 2)

    style = str(camera.meta.extra.get("style_primary") or "")
    if config.scenario_id.value == "yosemite_backup" and style != "first_person":
        cinematic -= 10
        problems.append("Yosemite should use first_person style")
    if config.scenario_id.value == "cycling_downtown" and style not in {
        "f1_drone",
        "first_person",
    }:
        cinematic -= 4

    if len(camera.shots) < 3:
        story -= 6
        problems.append("Fewer than 3 shots")
    if len(keyframes.samples) < 2:
        motion -= 10
        problems.append("Too few keyframes")

    scores = RubricScores(
        target_visibility=max(0, min(100, visibility)),
        camera_motion=max(0, min(100, motion)),
        composition=max(0, min(100, composition)),
        cinematic_language=max(0, min(100, cinematic)),
        story_continuity=max(0, min(100, story)),
        technical_quality=max(0, min(100, tech)),
    )
    if not problems:
        suggestions.append("Ready for Demo present; Lab can densify keyframes")
    return scores, problems, suggestions


def review_timeline(
    config: ProjectConfig,
    camera: CameraPlan,
    route: RouteArtifact,
    elevation: ElevationProfile,
    keyframes: KeyframesArtifact,
    *,
    llm: LlmPort | None,
    settings: Settings | None = None,
) -> TimelineReview:
    settings = settings or get_settings()
    source = "heuristic"
    try:
        if llm is not None:
            user = (
                f"Scenario: {config.scenario_id.value}\n"
                f"Prompt: {config.prompt}\n"
                f"Style: {camera.meta.extra}\n"
                f"Shots: {json.dumps([s.model_dump(mode='json') for s in camera.shots])}\n"
                f"Keyframe count: {len(keyframes.samples)} "
                f"t0={keyframes.samples[0].time_s if keyframes.samples else None} "
                f"tN={keyframes.samples[-1].time_s if keyframes.samples else None}\n"
                f"Route points: {len(route.points)} source={route.source}\n"
                f"Elevation source: {elevation.source} clearance={elevation.min_clearance_m}\n"
            )
            scores, problems, suggestions = _parse_scores_json(
                llm.complete(TIMELINE_SYSTEM, user)
            )
            source = f"llm:{llm.name}"
        else:
            scores, problems, suggestions = _heuristic_timeline(
                config, camera, keyframes, elevation, settings
            )
    except Exception:
        scores, problems, suggestions = _heuristic_timeline(
            config, camera, keyframes, elevation, settings
        )
        source = "heuristic_fallback"

    overall = round(scores.overall(), 2)
    label = gate_label_for_score(overall)
    meta = ArtifactMeta(
        id=str(uuid4()),
        project_id=config.project_id,
        kind=ArtifactKind.TIMELINE_REVIEW,
        created_by="timeline_reviewer",
        scenario_id=config.scenario_id,
        mode=config.mode,
        review_score=overall,
        confidence=0.75 if source.startswith("llm") else 0.6,
        extra={"source": source, "thresholds": {"demo_present": 80, "lab_retry": 70, "autonomy": 90}},
    )
    return TimelineReview(
        meta=meta,
        scores=scores,
        overall_score=overall,
        problems=problems,
        suggestions=suggestions,
        retry_recommended=overall < 80,
        gate_mode="demo_present" if overall >= 80 else "lab_soft",
        gate_label=label,
    )


def review_video(
    config: ProjectConfig,
    timeline: TimelineReview,
    *,
    mp4_path: Path | None,
    llm: LlmPort | None,
) -> VideoReview:
    """Without pixels, derive a slightly softer score from timeline; bump if MP4 exists."""
    source = "derived_from_timeline"
    scores = timeline.scores.model_copy()
    problems: list[str] = []
    suggestions: list[str] = []

    if mp4_path and mp4_path.exists() and mp4_path.stat().st_size > 1000:
        source = f"file:{mp4_path.name}"
        # slight bump — file present
        scores = RubricScores(
            target_visibility=min(100, scores.target_visibility + 1),
            camera_motion=min(100, scores.camera_motion + 1),
            composition=scores.composition,
            cinematic_language=scores.cinematic_language,
            story_continuity=scores.story_continuity,
            technical_quality=min(100, scores.technical_quality + 2),
        )
        if llm is not None:
            try:
                user = (
                    f"Video file exists at {mp4_path} (size={mp4_path.stat().st_size}). "
                    f"Timeline overall was {timeline.overall_score}. "
                    "Without frame access, estimate video review JSON scores conservatively."
                )
                scores, problems, suggestions = _parse_scores_json(
                    llm.complete(TIMELINE_SYSTEM.replace("Timeline", "Video"), user)
                )
                source = f"llm:{llm.name}+file"
            except Exception:
                pass
    else:
        problems.append("No local MP4 yet — video review derived from timeline")
        suggestions.append("Drop final.mp4 under assets/golden/.../render/ or project renders/")
        scores = RubricScores(
            target_visibility=max(0, scores.target_visibility - 2),
            camera_motion=max(0, scores.camera_motion - 2),
            composition=scores.composition,
            cinematic_language=scores.cinematic_language,
            story_continuity=scores.story_continuity,
            technical_quality=max(0, scores.technical_quality - 3),
        )

    overall = round(scores.overall(), 2)
    meta = ArtifactMeta(
        id=str(uuid4()),
        project_id=config.project_id,
        kind=ArtifactKind.VIDEO_REVIEW,
        created_by="video_reviewer",
        scenario_id=config.scenario_id,
        mode=config.mode,
        review_score=overall,
        extra={"source": source},
    )
    return VideoReview(
        meta=meta,
        scores=scores,
        overall_score=overall,
        visual_stability=scores.camera_motion,
        smoothness=scores.camera_motion,
        source=source,
        gate_label=gate_label_for_score(overall),
        problems=problems,
        suggestions=suggestions,
    )


def run_review(
    project_dir: Path,
    *,
    settings: Settings | None = None,
    llm: LlmPort | None = None,
    prefer_llm: bool = True,
) -> tuple[Path, Path, TimelineReview, VideoReview]:
    settings = settings or get_settings()
    store = ArtifactStore(project_dir)
    store.ensure_layout()

    config_path = store.latest(ArtifactKind.PROJECT_CONFIG, "project_config")
    if config_path is None:
        raise FileNotFoundError(f"No project_config in {project_dir}")
    config = store.read_model(config_path, ProjectConfig)
    camera_path = store.latest(ArtifactKind.CAMERA_PLAN, "camera_plan", suffix=".yaml")
    if camera_path is None:
        camera_path = store.latest(ArtifactKind.CAMERA_PLAN, "camera_plan", suffix=".json")
    route_path = store.latest(ArtifactKind.ROUTE, "route")
    elev_path = store.latest(ArtifactKind.ELEVATION, "elevation_profile")
    kf_path = store.latest(ArtifactKind.KEYFRAMES, "keyframes")
    if not all([camera_path, route_path, elev_path, kf_path]):
        raise FileNotFoundError("Missing camera/route/elevation/keyframes — run geowave plan first")

    camera = store.read_model(camera_path, CameraPlan)
    route = store.read_model(route_path, RouteArtifact)
    elevation = store.read_model(elev_path, ElevationProfile)
    keyframes = store.read_model(kf_path, KeyframesArtifact)

    active_llm = llm
    if prefer_llm and active_llm is None:
        try:
            active_llm = build_llm(settings)
        except LlmNotConfiguredError:
            active_llm = None

    timeline = review_timeline(
        config,
        camera,
        route,
        elevation,
        keyframes,
        llm=active_llm,
        settings=settings,
    )
    assets = settings.geowave_assets_root
    if not assets.is_absolute():
        assets = Path.cwd() / assets
    mp4 = assets / config.scenario_id.value / "render" / "final.mp4"
    alt = project_dir / "renders" / "final.mp4"
    video = review_video(
        config,
        timeline,
        mp4_path=mp4 if mp4.exists() else alt,
        llm=active_llm,
    )

    t_path = store.write_model(ArtifactKind.TIMELINE_REVIEW, "timeline_review", timeline)
    v_path = store.write_model(ArtifactKind.VIDEO_REVIEW, "video_review", video)
    return t_path, v_path, timeline, video
