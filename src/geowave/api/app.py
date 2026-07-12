from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from geowave import __version__
from geowave.api.projects import (
    build_project_status,
    latest_project_dir,
    list_project_dirs,
    project_root,
    read_artifact_payload,
)
from geowave.api.runs import RUN_MANAGER, Action
from geowave.config import get_settings

app = FastAPI(title="GeoWave", version=__version__)


class RunRequest(BaseModel):
    scenario_id: Literal["cycling_downtown", "yosemite_backup"] = "cycling_downtown"
    actions: list[Action] = Field(default_factory=lambda: ["plan", "execute"])
    fixture: bool = True
    execute_mode: Literal["demo", "lab"] = "demo"
    mode: Literal["demo", "lab", "product"] | None = None
    live_desktop: bool = False
    reuse_latest: bool = True


@app.get("/health")
def health() -> dict[str, str]:
    settings = get_settings()
    return {
        "status": "ok",
        "version": __version__,
        "mode": settings.geowave_mode.value,
        "dry_run": str(settings.dry_run).lower(),
    }


@app.get("/scenarios")
def scenarios() -> dict[str, list[dict[str, str]]]:
    return {
        "scenarios": [
            {
                "id": "cycling_downtown",
                "title": "Cycling downtown",
                "prompt": (
                    "Cycling downtown from Picnic Lookout, Presidio Park "
                    "to Arguello Blvd & Geary Blvd"
                ),
            },
            {
                "id": "yosemite_backup",
                "title": "Yosemite wingsuit",
                "prompt": "Yosemite wingsuit from Clouds Rest Peak to Tunnel View",
            },
        ]
    }


@app.get("/projects")
def projects() -> dict[str, Any]:
    root = project_root()
    items = []
    for path in list_project_dirs(root):
        try:
            status = build_project_status(path)
            items.append(
                {
                    "project_id": status["project_id"],
                    "title": status["title"],
                    "scenario_id": status["scenario_id"],
                    "mode": status["mode"],
                    "stage": status["stage"],
                }
            )
        except Exception:
            items.append({"project_id": path.name, "path": str(path)})
    return {"root": str(root), "projects": items}


@app.get("/projects/latest")
def project_latest(scenario_id: str | None = None) -> dict[str, Any]:
    root = project_root()
    path = latest_project_dir(root, scenario_id=scenario_id)
    if path is None:
        raise HTTPException(status_code=404, detail="No projects found")
    return build_project_status(path)


@app.get("/projects/{project_id}")
def project_status(project_id: str) -> dict[str, Any]:
    path = project_root() / project_id
    if not path.is_dir():
        raise HTTPException(status_code=404, detail="Project not found")
    return build_project_status(path)


@app.get("/projects/{project_id}/artifacts/{key}")
def project_artifact(project_id: str, key: str) -> dict[str, Any]:
    path = project_root() / project_id
    if not path.is_dir():
        raise HTTPException(status_code=404, detail="Project not found")
    try:
        return read_artifact_payload(path, key)
    except KeyError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/settings/summary")
def settings_summary() -> dict[str, Any]:
    s = get_settings()
    return {
        "mode": s.geowave_mode.value,
        "dry_run": s.dry_run,
        "nemoclaw_enabled": s.nemoclaw_enabled,
        "nemoclaw_allow_fallback": s.nemoclaw_allow_fallback,
        "validation_preferred": s.validation_preferred.value,
        "min_clearance_m": s.min_clearance_m,
        "keyframe_density": s.keyframe_density,
        "llm_live_ready": s.llm_live_ready(),
        "note": "Prompt 8 Settings are read-mostly; edit .env for durable changes.",
    }


@app.post("/runs")
def start_run(body: RunRequest) -> dict[str, Any]:
    if not body.actions:
        raise HTTPException(status_code=400, detail="actions required")
    run = RUN_MANAGER.start(
        scenario_id=body.scenario_id,
        actions=body.actions,
        fixture=body.fixture,
        execute_mode=body.execute_mode,
        live_desktop=body.live_desktop,
        reuse_latest=body.reuse_latest,
        mode=body.mode,
    )
    return run.to_dict()


@app.get("/runs/latest")
def latest_run() -> dict[str, Any]:
    run = RUN_MANAGER.latest()
    if run is None:
        raise HTTPException(status_code=404, detail="No runs yet")
    return run.to_dict()


@app.get("/runs/{run_id}")
def get_run(run_id: str) -> dict[str, Any]:
    run = RUN_MANAGER.get(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return run.to_dict()


@app.post("/runs/{run_id}/cancel")
def cancel_run(run_id: str) -> dict[str, Any]:
    run = RUN_MANAGER.request_cancel(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return run.to_dict()


@app.get("/ui/bootstrap")
def ui_bootstrap() -> dict[str, Any]:
    """Single poll payload for the Project page."""
    settings = get_settings()
    root = project_root(settings)
    latest = latest_project_dir(root)
    project = build_project_status(latest) if latest else None
    run = RUN_MANAGER.latest()
    return {
        "health": {
            "status": "ok",
            "version": __version__,
            "mode": settings.geowave_mode.value,
            "dry_run": settings.dry_run,
        },
        "project": project,
        "run": run.to_dict() if run else None,
        "prospects": [
            {
                "id": "terrain_maplibre",
                "title": "Terrain corridor preview",
                "status": "phase2",
                "blurb": "MapLibre DEM skim corridor — not wired in Phase 1a",
            },
            {
                "id": "voice",
                "title": "Voice director",
                "status": "phase2",
                "blurb": "Gradium / voice control belongs in Phase 2",
            },
            {
                "id": "storyboard",
                "title": "Storyboard timeline",
                "status": "phase2",
                "blurb": "Interactive shot timeline for Lab edits",
            },
            {
                "id": "mod_blend",
                "title": "Interactive modify → blend",
                "status": "phase1a_stretch",
                "blurb": "In scope docs; not Demo-critical for judging",
            },
        ],
    }
