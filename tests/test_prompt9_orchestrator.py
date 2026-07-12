"""Prompt 9 — orchestrated Demo E2E."""

from __future__ import annotations

from pathlib import Path

from geowave.config import Settings
from geowave.models.common import RunMode
from geowave.orchestrator import run_orchestrated
from geowave.orchestrator.policy import ModePolicy
from geowave.orchestrator.states import Stage


def test_mode_policy() -> None:
    demo = ModePolicy.for_mode(RunMode.DEMO)
    assert demo.allow_golden_fallback is True
    assert demo.execute_desktop_mode == "demo"
    lab = ModePolicy.for_mode(RunMode.LAB)
    assert lab.allow_golden_fallback is False
    assert lab.execute_desktop_mode == "lab"
    product = ModePolicy.for_mode(RunMode.PRODUCT)
    assert product.write_product_brief is True
    assert product.execute_desktop_mode == "none"


def test_demo_e2e_fixture_dry_run(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GEOWAVE_PROJECT_ROOT", str(tmp_path / "project"))
    repo = Path(__file__).resolve().parents[1]
    monkeypatch.setenv("GEOWAVE_ASSETS_ROOT", str(repo / "assets" / "golden"))
    settings = Settings(
        geowave_project_root=tmp_path / "project",
        geowave_assets_root=repo / "assets" / "golden",
        dry_run=True,
        repo_root=repo,
        nemoclaw_use_inference=False,
    )

    result = run_orchestrated(
        scenario_id="cycling_downtown",
        mode=RunMode.DEMO,
        fixture=True,
        live_desktop=False,
        reuse_latest=False,
        settings=settings,
    )
    assert result.ok
    assert result.final_stage == Stage.COMPLETE.value
    assert result.dry_run is True
    assert result.timeline_score is not None
    assert result.validation_decision == "approve"
    assert result.log_jsonl and result.log_jsonl.exists()
    assert result.log_human and result.log_human.exists()
    text = result.log_human.read_text(encoding="utf-8")
    assert "TIMELINE_REVIEW" in text
    assert "COMPLETE" in text
    jsonl = result.log_jsonl.read_text(encoding="utf-8")
    assert '"stage": "INIT"' in jsonl


def test_product_brief_path(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    repo = Path(__file__).resolve().parents[1]
    settings = Settings(
        geowave_project_root=tmp_path / "project",
        geowave_assets_root=repo / "assets" / "golden",
        dry_run=True,
        repo_root=repo,
        nemoclaw_use_inference=False,
    )
    result = run_orchestrated(
        scenario_id="cycling_downtown",
        mode=RunMode.PRODUCT,
        fixture=True,
        reuse_latest=False,
        settings=settings,
    )
    assert result.ok
    assert result.final_stage == Stage.COMPLETE.value
    brief = result.project_dir / "artifacts" / "product_brief.json"
    assert brief.exists()


def test_plan_only_skips_execute(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    repo = Path(__file__).resolve().parents[1]
    settings = Settings(
        geowave_project_root=tmp_path / "project",
        geowave_assets_root=repo / "assets" / "golden",
        repo_root=repo,
        nemoclaw_use_inference=False,
    )
    result = run_orchestrated(
        scenario_id="yosemite_backup",
        mode=RunMode.DEMO,
        fixture=True,
        reuse_latest=False,
        skip_execute=True,
        settings=settings,
    )
    assert result.ok
    assert result.validation_decision is None
    assert "execute skipped" in result.message.lower() or result.final_stage == "COMPLETE"
