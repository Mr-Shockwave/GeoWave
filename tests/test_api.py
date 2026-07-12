from __future__ import annotations

import time
from pathlib import Path

from fastapi.testclient import TestClient

from geowave.api.app import app
from geowave.api.runs import RUN_MANAGER
from geowave.models.common import RunMode, ScenarioId
from geowave.project.init import init_project


def test_health() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_scenarios_include_cycling_downtown() -> None:
    client = TestClient(app)
    response = client.get("/scenarios")
    ids = {item["id"] for item in response.json()["scenarios"]}
    assert "cycling_downtown" in ids
    assert "yosemite_backup" in ids


def test_projects_latest_and_bootstrap(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GEOWAVE_PROJECT_ROOT", str(tmp_path / "project"))
    # settings cached? get_settings creates new each call — ok
    root = tmp_path / "project"
    project_dir, _ = init_project(
        root,
        scenario_id=ScenarioId.CYCLING_DOWNTOWN,
        project_id="2026-07-12-ui-test",
        mode=RunMode.DEMO,
    )
    # copy isn't needed — empty project still status 200
    client = TestClient(app)
    latest = client.get("/projects/latest")
    assert latest.status_code == 200
    assert latest.json()["project_id"] == project_dir.name

    boot = client.get("/ui/bootstrap")
    assert boot.status_code == 200
    body = boot.json()
    assert body["project"]["project_id"] == project_dir.name
    assert "prospects" in body
    assert len(body["prospects"]) >= 3

    settings = client.get("/settings/summary")
    assert settings.status_code == 200
    assert "dry_run" in settings.json()


def test_run_plan_fixture(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GEOWAVE_PROJECT_ROOT", str(tmp_path / "project"))
    # Point golden assets to repo golden packs
    repo = Path(__file__).resolve().parents[1]
    monkeypatch.setenv("GEOWAVE_ASSETS_ROOT", str(repo / "assets" / "golden"))

    client = TestClient(app)
    res = client.post(
        "/runs",
        json={
            "scenario_id": "cycling_downtown",
            "actions": ["plan"],
            "fixture": True,
            "reuse_latest": False,
        },
    )
    assert res.status_code == 200
    run_id = res.json()["id"]

    deadline = time.time() + 60
    final = None
    while time.time() < deadline:
        final = client.get(f"/runs/{run_id}").json()
        if final["status"] in {"succeeded", "failed", "cancelled"}:
            break
        time.sleep(0.2)

    assert final is not None
    assert final["status"] == "succeeded", final.get("error") or final
    assert final["project_id"]

    status = client.get(f"/projects/{final['project_id']}")
    assert status.status_code == 200
    data = status.json()
    assert data["timeline_review"] is not None
    assert data["timeline_review"]["overall_score"] >= 0
    assert "gate_label" in data["timeline_review"]

    # cancel endpoint exists (no-op if already done)
    cancel = client.post(f"/runs/{run_id}/cancel")
    assert cancel.status_code == 200
    assert RUN_MANAGER.get(run_id) is not None
