"""Load golden scenario packs from assets/golden/<scenario_id>/."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import yaml

from geowave.models.camera import CameraPlan
from geowave.models.elevation import ElevationProfile
from geowave.models.review import TimelineReview, VideoReview
from geowave.models.route import RouteArtifact


@dataclass(frozen=True)
class GoldenPack:
    scenario_id: str
    root: Path
    research_md: str
    route: RouteArtifact | None
    elevation: ElevationProfile
    camera_plan: CameraPlan
    timeline_review: TimelineReview
    video_review: VideoReview
    kmz_path: Path | None
    esp_paths: tuple[Path, ...]
    earthstudio_dir: Path
    render_dir: Path


def default_golden_root(repo_root: Path | None = None) -> Path:
    base = repo_root or Path.cwd()
    return base / "assets" / "golden"


def load_golden_pack(scenario_id: str, *, golden_root: Path | None = None) -> GoldenPack:
    root = (golden_root or default_golden_root()) / scenario_id
    if not root.is_dir():
        raise FileNotFoundError(f"Golden pack not found: {root}")

    research_path = root / "research.md"
    research_md = research_path.read_text(encoding="utf-8") if research_path.exists() else ""

    route: RouteArtifact | None = None
    route_json = root / "route.json"
    if route_json.exists():
        route = RouteArtifact.model_validate(json.loads(route_json.read_text(encoding="utf-8")))

    kmz_path = root / "route.kmz"
    if not kmz_path.exists():
        kmz_path = root / "route.kml"
    if not kmz_path.exists():
        kmz_path = None

    elevation = ElevationProfile.model_validate(
        json.loads((root / "elevation_profile.json").read_text(encoding="utf-8"))
    )
    camera_plan = CameraPlan.model_validate(
        yaml.safe_load((root / "camera_plan.yaml").read_text(encoding="utf-8"))
    )
    timeline_review = TimelineReview.model_validate(
        json.loads((root / "reviews" / "timeline_review.json").read_text(encoding="utf-8"))
    )
    video_review = VideoReview.model_validate(
        json.loads((root / "reviews" / "video_review.json").read_text(encoding="utf-8"))
    )

    esp_paths = tuple(sorted(root.glob("*.esp"))) + tuple(
        sorted((root / "earthstudio").glob("*.esp"))
    )

    return GoldenPack(
        scenario_id=scenario_id,
        root=root,
        research_md=research_md,
        route=route,
        elevation=elevation,
        camera_plan=camera_plan,
        timeline_review=timeline_review,
        video_review=video_review,
        kmz_path=kmz_path,
        esp_paths=esp_paths,
        earthstudio_dir=root / "earthstudio",
        render_dir=root / "render",
    )
