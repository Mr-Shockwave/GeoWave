"""Prompt 7: Timeline + Video review with numeric thresholds."""

from __future__ import annotations

from pathlib import Path

from geowave.agents.pipeline import run_plan
from geowave.agents.review import run_review
from geowave.models.review import gate_label_for_score
from geowave.models.common import ScenarioId
from geowave.project.init import init_project

GOLDEN = Path(__file__).resolve().parents[1] / "assets" / "golden"


def test_gate_label_thresholds() -> None:
    assert gate_label_for_score(90) == "AUTONOMY_READY"
    assert gate_label_for_score(80) == "DEMO_PRESENT"
    assert gate_label_for_score(79.9) == "LAB_RETRY"
    assert gate_label_for_score(70) == "LAB_RETRY"
    assert gate_label_for_score(69.9) == "MAJOR_REVISION"


def test_plan_auto_writes_reviews(tmp_path: Path) -> None:
    project_dir, _ = init_project(
        tmp_path,
        scenario_id=ScenarioId.CYCLING_DOWNTOWN,
        project_id="prompt7-auto",
    )
    result = run_plan(project_dir, force_fixture=True, golden_root=GOLDEN)
    assert result.timeline_review_path.exists()
    assert result.video_review_path.exists()
    assert 0 <= result.timeline_review.overall_score <= 100
    assert result.timeline_review.gate_label in {
        "AUTONOMY_READY",
        "DEMO_PRESENT",
        "LAB_RETRY",
        "MAJOR_REVISION",
    }
    # Fixture path should clear soft Demo bar for cycling golden-ish compile
    assert result.timeline_review.overall_score >= 70
    assert result.timeline_review.retry_recommended == (
        result.timeline_review.overall_score < 80
    )


def test_review_cli_path_heuristic(tmp_path: Path) -> None:
    project_dir, _ = init_project(
        tmp_path,
        scenario_id=ScenarioId.YOSEMITE_BACKUP,
        project_id="prompt7-review",
    )
    run_plan(project_dir, force_fixture=True, golden_root=GOLDEN)
    t_path, v_path, timeline, video = run_review(project_dir, prefer_llm=False)
    assert t_path.exists()
    assert v_path.exists()
    assert timeline.gate_label == gate_label_for_score(timeline.overall_score)
    assert video.gate_label == gate_label_for_score(video.overall_score)
    assert timeline.meta.extra.get("source") in {"heuristic", "heuristic_fallback"}
