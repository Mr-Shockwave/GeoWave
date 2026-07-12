"""Versioned artifact IO — never overwrite; always write new versions."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import TypeVar

import yaml
from pydantic import BaseModel

from geowave.models.common import ArtifactKind

T = TypeVar("T", bound=BaseModel)

ARTIFACT_SUBDIRS: dict[ArtifactKind, str] = {
    ArtifactKind.PROJECT_CONFIG: "artifacts",
    ArtifactKind.RESEARCH: "artifacts/research",
    ArtifactKind.ROUTE: "artifacts/routes",
    ArtifactKind.ELEVATION: "artifacts/elevation",
    ArtifactKind.CAMERA_PLAN: "artifacts/camera",
    ArtifactKind.KEYFRAMES: "artifacts/keyframes",
    ArtifactKind.EARTHSTUDIO: "artifacts/earthstudio",
    ArtifactKind.TIMELINE_REVIEW: "reviews",
    ArtifactKind.VIDEO_REVIEW: "reviews",
    ArtifactKind.RENDER: "renders",
    ArtifactKind.EXECUTION_TRACE: "artifacts/execution",
    ArtifactKind.MOD_INTENT: "artifacts/mods",
    ArtifactKind.DESKTOP_OP: "artifacts/execution",
}


class ArtifactStore:
    def __init__(self, project_dir: Path) -> None:
        self.project_dir = project_dir

    def ensure_layout(self) -> None:
        for rel in (
            "inputs",
            "artifacts/research",
            "artifacts/routes",
            "artifacts/elevation",
            "artifacts/camera",
            "artifacts/keyframes",
            "artifacts/earthstudio",
            "artifacts/execution",
            "artifacts/mods",
            "logs",
            "renders",
            "reviews",
            "memory",
        ):
            (self.project_dir / rel).mkdir(parents=True, exist_ok=True)

    def _dir_for(self, kind: ArtifactKind) -> Path:
        return self.project_dir / ARTIFACT_SUBDIRS[kind]

    def next_version_path(self, kind: ArtifactKind, stem: str, suffix: str) -> Path:
        directory = self._dir_for(kind)
        directory.mkdir(parents=True, exist_ok=True)
        pattern = re.compile(rf"^{re.escape(stem)}_v(\d+){re.escape(suffix)}$")
        max_v = 0
        for path in directory.glob(f"{stem}_v*{suffix}"):
            match = pattern.match(path.name)
            if match:
                max_v = max(max_v, int(match.group(1)))
        return directory / f"{stem}_v{max_v + 1}{suffix}"

    def write_model(
        self,
        kind: ArtifactKind,
        stem: str,
        model: BaseModel,
        *,
        fmt: str = "json",
    ) -> Path:
        suffix = ".yaml" if fmt == "yaml" else ".json"
        path = self.next_version_path(kind, stem, suffix)
        payload = model.model_dump(mode="json")
        if fmt == "yaml":
            path.write_text(
                yaml.safe_dump(payload, sort_keys=False, allow_unicode=True),
                encoding="utf-8",
            )
        else:
            path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        return path

    def read_model(self, path: Path, model_type: type[T]) -> T:
        text = path.read_text(encoding="utf-8")
        if path.suffix in {".yaml", ".yml"}:
            data = yaml.safe_load(text)
        else:
            data = json.loads(text)
        return model_type.model_validate(data)

    def latest(self, kind: ArtifactKind, stem: str, suffix: str = ".json") -> Path | None:
        directory = self._dir_for(kind)
        if not directory.exists():
            return None
        pattern = re.compile(rf"^{re.escape(stem)}_v(\d+){re.escape(suffix)}$")
        best: tuple[int, Path] | None = None
        for path in directory.glob(f"{stem}_v*{suffix}"):
            match = pattern.match(path.name)
            if not match:
                continue
            version = int(match.group(1))
            if best is None or version > best[0]:
                best = (version, path)
        return best[1] if best else None
