"""Project root discovery helpers (shared by API + orchestrator)."""

from __future__ import annotations

from pathlib import Path

from geowave.artifacts.store import ArtifactStore
from geowave.config import Settings, get_settings
from geowave.models.common import ArtifactKind
from geowave.models.project import ProjectConfig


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


def _read_config(project_dir: Path) -> ProjectConfig | None:
    store = ArtifactStore(project_dir)
    path = store.latest(ArtifactKind.PROJECT_CONFIG, "project_config")
    if path is None:
        return None
    try:
        return store.read_model(path, ProjectConfig)
    except Exception:
        return None


def latest_project_dir(root: Path, *, scenario_id: str | None = None) -> Path | None:
    for path in list_project_dirs(root):
        if scenario_id is None:
            return path
        cfg = _read_config(path)
        if cfg and cfg.scenario_id.value == scenario_id:
            return path
    return None
