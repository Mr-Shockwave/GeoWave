"""Project discovery + status payloads for the thin UI."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

from geowave.artifacts.store import ArtifactStore
from geowave.config import Settings, get_settings
from geowave.golden import load_golden_pack
from geowave.models.common import ArtifactKind
from geowave.models.project import ProjectConfig
from geowave.models.review import TimelineReview, VideoReview, gate_label_for_score

ARTIFACT_CATALOG: list[tuple[str, ArtifactKind, str, str]] = [
    ("project_config", ArtifactKind.PROJECT_CONFIG, "project_config", ".json"),
    ("research", ArtifactKind.RESEARCH, "research", ".md"),
    ("route", ArtifactKind.ROUTE, "route", ".json"),
    ("elevation", ArtifactKind.ELEVATION, "elevation_profile", ".json"),
    ("camera_plan", ArtifactKind.CAMERA_PLAN, "camera_plan", ".yaml"),
    ("keyframes", ArtifactKind.KEYFRAMES, "keyframes", ".json"),
    ("studio_ops", ArtifactKind.DESKTOP_OP, "studio_ops", ".json"),
    ("timeline_review", ArtifactKind.TIMELINE_REVIEW, "timeline_review", ".json"),
    ("video_review", ArtifactKind.VIDEO_REVIEW, "video_review", ".json"),
    ("execution_trace", ArtifactKind.EXECUTION_TRACE, "execution_trace", ".json"),
]

STAGE_ORDER = [
    ("idle", []),
    ("research", ["research"]),
    ("route", ["route"]),
    ("elevation", ["elevation"]),
    ("camera", ["camera_plan"]),
    ("keyframes", ["keyframes"]),
    ("reviewed", ["timeline_review"]),
    ("executed", ["execution_trace"]),
]


def project_root(settings: Settings | None = None) -> Path:
    settings = settings or get_settings()
    root = settings.geowave_project_root
    if not root.is_absolute():
        root = Path.cwd() / root
    return root


def list_project_dirs(root: Path) -> list[Path]:
    if not root.exists():
        return []
    dirs = [p for p in root.iterdir() if p.is_dir() and (p / "artifacts").exists()]
    return sorted(dirs, key=lambda p: p.stat().st_mtime, reverse=True)


def latest_project_dir(root: Path, *, scenario_id: str | None = None) -> Path | None:
    for path in list_project_dirs(root):
        if scenario_id is None:
            return path
        cfg = _read_config(path)
        if cfg and cfg.scenario_id.value == scenario_id:
            return path
    return None


def _read_config(project_dir: Path) -> ProjectConfig | None:
    store = ArtifactStore(project_dir)
    path = store.latest(ArtifactKind.PROJECT_CONFIG, "project_config")
    if path is None:
        return None
    try:
        return store.read_model(path, ProjectConfig)
    except Exception:
        return None


def _load_jsonish(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    if path.suffix in {".yaml", ".yml"}:
        return yaml.safe_load(text)
    if path.suffix == ".md":
        return {"markdown": text, "preview": text[:1200]}
    return json.loads(text)


def _infer_stage(present: set[str]) -> str:
    stage = "idle"
    for name, needs in STAGE_ORDER:
        if needs and all(n in present for n in needs):
            stage = name
    return stage


def _review_summary(review: TimelineReview | VideoReview) -> dict[str, Any]:
    data = {
        "overall_score": review.overall_score,
        "gate_label": getattr(review, "gate_label", gate_label_for_score(review.overall_score)),
        "scores": review.scores.model_dump(),
        "problems": getattr(review, "problems", []),
        "suggestions": getattr(review, "suggestions", []),
    }
    if isinstance(review, TimelineReview):
        data["retry_recommended"] = review.retry_recommended
        data["gate_mode"] = review.gate_mode
    return data


def _load_reviews(
    store: ArtifactStore,
    scenario_id: str,
    *,
    golden_root: Path | None,
) -> tuple[dict[str, Any] | None, dict[str, Any] | None, str]:
    t_path = store.latest(ArtifactKind.TIMELINE_REVIEW, "timeline_review")
    v_path = store.latest(ArtifactKind.VIDEO_REVIEW, "video_review")
    source = "project"
    timeline = None
    video = None
    if t_path:
        try:
            timeline = _review_summary(store.read_model(t_path, TimelineReview))
        except Exception:
            timeline = None
    if v_path:
        try:
            video = _review_summary(store.read_model(v_path, VideoReview))
        except Exception:
            video = None
    if timeline is None or video is None:
        try:
            pack = load_golden_pack(scenario_id, golden_root=golden_root)
            if timeline is None:
                timeline = _review_summary(pack.timeline_review)
            if video is None:
                video = _review_summary(pack.video_review)
            source = "golden_fallback" if (t_path is None and v_path is None) else "project+golden"
        except Exception:
            pass
    return timeline, video, source


def _tail_logs(project_dir: Path, *, limit: int = 40) -> list[str]:
    log_dir = project_dir / "logs"
    if not log_dir.exists():
        return []
    lines: list[str] = []
    for path in sorted(log_dir.glob("*.log"), key=lambda p: p.stat().st_mtime):
        try:
            for line in path.read_text(encoding="utf-8").splitlines():
                lines.append(f"[{path.stem}] {line}")
        except Exception:
            continue
    return lines[-limit:]


def _last_validation(store: ArtifactStore) -> dict[str, Any] | None:
    last = store.project_dir / "logs" / "last_validation.json"
    if last.exists():
        try:
            return json.loads(last.read_text(encoding="utf-8"))
        except Exception:
            pass
    trace = store.latest(ArtifactKind.EXECUTION_TRACE, "execution_trace")
    if trace:
        try:
            data = _load_jsonish(trace)
            if isinstance(data, dict) and "validation" in data:
                return data["validation"]
            return {
                "trace": str(trace.name),
                "status": data.get("status") if isinstance(data, dict) else None,
            }
        except Exception:
            return None
    return None


def build_project_status(
    project_dir: Path,
    *,
    settings: Settings | None = None,
) -> dict[str, Any]:
    settings = settings or get_settings()
    store = ArtifactStore(project_dir)
    config = _read_config(project_dir)
    artifacts: list[dict[str, str]] = []
    present: set[str] = set()
    for key, kind, stem, suffix in ARTIFACT_CATALOG:
        path = store.latest(kind, stem, suffix=suffix)
        if path is None and kind == ArtifactKind.CAMERA_PLAN and suffix == ".yaml":
            path = store.latest(kind, stem, suffix=".json")
        if path is None:
            continue
        present.add(key)
        artifacts.append(
            {
                "key": key,
                "kind": kind.value,
                "name": path.name,
                "relpath": str(path.relative_to(project_dir)).replace("\\", "/"),
            }
        )

    scenario_id = config.scenario_id.value if config else "unknown"
    assets = settings.geowave_assets_root
    if not assets.is_absolute():
        assets = Path.cwd() / assets
    timeline, video, review_source = _load_reviews(
        store, scenario_id, golden_root=assets
    )

    return {
        "project_id": project_dir.name,
        "path": str(project_dir),
        "title": config.title if config else project_dir.name,
        "prompt": config.prompt if config else "",
        "scenario_id": scenario_id,
        "mode": config.mode.value if config else settings.geowave_mode.value,
        "stage": _infer_stage(present),
        "artifacts": artifacts,
        "timeline_review": timeline,
        "video_review": video,
        "review_source": review_source,
        "validation": _last_validation(store),
        "logs": _tail_logs(project_dir),
        "settings": {
            "dry_run": settings.dry_run,
            "mode": settings.geowave_mode.value,
            "nemoclaw_enabled": settings.nemoclaw_enabled,
        },
    }


def read_artifact_payload(project_dir: Path, key: str) -> dict[str, Any]:
    store = ArtifactStore(project_dir)
    match = next((row for row in ARTIFACT_CATALOG if row[0] == key), None)
    if match is None:
        raise KeyError(f"Unknown artifact key: {key}")
    _, kind, stem, suffix = match
    path = store.latest(kind, stem, suffix=suffix)
    if path is None and kind == ArtifactKind.CAMERA_PLAN:
        path = store.latest(kind, stem, suffix=".json")
    if path is None:
        raise FileNotFoundError(f"No artifact for key={key}")
    return {
        "key": key,
        "path": str(path),
        "name": path.name,
        "content": _load_jsonish(path),
    }
