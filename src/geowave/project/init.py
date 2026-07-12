"""Create a versioned project folder and initial project_config artifact."""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from uuid import uuid4

from geowave.artifacts.store import ArtifactStore
from geowave.models.common import ArtifactKind, ArtifactMeta, RunMode, ScenarioId
from geowave.models.project import ProjectConfig

SCENARIO_TITLES: dict[ScenarioId, str] = {
    ScenarioId.CYCLING_DOWNTOWN: "Cycling downtown",
    ScenarioId.YOSEMITE_BACKUP: "Yosemite wingsuit",
    ScenarioId.LAB: "Lab run",
}

SCENARIO_PROMPTS: dict[ScenarioId, str] = {
    ScenarioId.CYCLING_DOWNTOWN: (
        "Cycling downtown from Picnic Lookout, Presidio Park "
        "to Arguello Blvd & Geary Blvd"
    ),
    ScenarioId.YOSEMITE_BACKUP: (
        "Yosemite wingsuit from Clouds Rest Peak to Tunnel View"
    ),
    ScenarioId.LAB: "Lab scenario",
}


def slugify(text: str) -> str:
    slug = text.lower().strip()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    return slug.strip("-") or "project"


def make_project_id(title: str, when: date | None = None) -> str:
    day = (when or date.today()).isoformat()
    return f"{day}-{slugify(title)}"


def init_project(
    root: Path,
    *,
    scenario_id: ScenarioId = ScenarioId.CYCLING_DOWNTOWN,
    mode: RunMode = RunMode.DEMO,
    title: str | None = None,
    prompt: str | None = None,
    project_id: str | None = None,
) -> tuple[Path, ProjectConfig]:
    resolved_title = title or SCENARIO_TITLES[scenario_id]
    resolved_prompt = prompt or SCENARIO_PROMPTS[scenario_id]
    pid = project_id or make_project_id(resolved_title)
    project_dir = root / pid
    if project_dir.exists():
        raise FileExistsError(f"Project already exists: {project_dir}")

    store = ArtifactStore(project_dir)
    store.ensure_layout()

    meta = ArtifactMeta(
        id=str(uuid4()),
        project_id=pid,
        kind=ArtifactKind.PROJECT_CONFIG,
        created_by="geowave.init",
        version="v1",
        scenario_id=scenario_id,
        mode=mode,
    )
    config = ProjectConfig(
        meta=meta,
        title=resolved_title,
        prompt=resolved_prompt,
        scenario_id=scenario_id,
        mode=mode,
    )
    store.write_model(ArtifactKind.PROJECT_CONFIG, "project_config", config, fmt="json")
    (project_dir / "logs" / "init.log").write_text(
        f"initialized scenario={scenario_id.value} mode={mode.value}\n",
        encoding="utf-8",
    )
    return project_dir, config
