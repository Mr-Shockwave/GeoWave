"""Yosemite Holo task guidelines."""

from __future__ import annotations

from pathlib import Path

from geowave.models.common import ArtifactKind, ArtifactMeta, RunMode, ScenarioId
from geowave.models.keyframes import KeyframeSample, KeyframesArtifact
from geowave.tools_hcompany.tasks import (
    demo_task_yosemite_import,
    lab_task_apply_keyframes,
)


def test_yosemite_demo_task_fpv_guidelines() -> None:
    text = demo_task_yosemite_import(
        esp_path=Path("Yosemite.esp"),
        kmz_path=Path("route.kmz"),
        duration_s=30.0,
    )
    assert "FIRST-PERSON" in text or "first-person" in text.lower()
    assert "route.kmz" in text
    assert "30" in text
    assert "2975" in text
    assert "1400" in text
    assert "Clouds Rest" in text
    assert "Tunnel View" in text
    assert "off-trail" in text.lower() or "ON the trail" in text
    assert "5" in text  # align loop budget
    assert "yosemite_fpv_studio" in text
    assert "orbit" in text.lower()  # forbidden wording present as NO orbit
    assert "Yosemite.esp" in text
    assert "after the last" in text.lower()
    assert "1 frame" in text.lower()


def test_yosemite_lab_task_fpv_style() -> None:
    kf = KeyframesArtifact(
        meta=ArtifactMeta(
            id="t",
            project_id="t",
            kind=ArtifactKind.KEYFRAMES,
            created_by="test",
            scenario_id=ScenarioId.YOSEMITE_BACKUP,
            mode=RunMode.DEMO,
        ),
        samples=[
            KeyframeSample(
                time_s=0.0,
                latitude=37.9,
                longitude=-119.5,
                altitude_m=2800,
                heading_deg=180,
                tilt_deg=-12,
                roll_deg=0,
            )
        ],
        total_duration_s=30.0,
    )
    text = lab_task_apply_keyframes(
        esp_path=Path("Yosemite.esp"), keyframes=kf, style="first_person"
    )
    assert "FIRST-PERSON" in text
    assert "ease" in text.lower()
    assert "2800" in text
    assert "yosemite_fpv_studio" in text or "2975" in text
