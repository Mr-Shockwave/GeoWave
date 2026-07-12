"""Build HoloDesktop task prompts for Demo vs Lab Studio execution."""

from __future__ import annotations

from pathlib import Path

from geowave.models.common import ScenarioId
from geowave.models.desktop import DesktopOp
from geowave.models.keyframes import KeyframesArtifact


def demo_task_cycling_my_maps(
    *,
    esp_path: Path,
    duration_s: float = 15.0,
) -> str:
    """Cycling: H Company draws route in Google My Maps, then Studio import/play/save."""
    esp = esp_path.resolve()
    return f"""
GeoWave Demo — Cycling downtown (warm session preferred).

Goal: Produce / refresh an Earth Studio project for a downhill CYCLING route and leave it playable.

1) Open Chrome (or Edge) and go to Google My Maps (mymaps.google.com). Sign in if needed.
2) Create or open a map named "GeoWave Cycling downtown".
3) Draw a CYCLING / bike path (not car/vehicle driving directions) from Picnic Lookout /
   Immigrant Point area in the Presidio (San Francisco) to Arguello Blvd & Geary Blvd.
   Prefer bike lanes, multi-use paths, and quiet roads downhill when possible.
   CRITICAL: Keep BOTH endpoints fixed. Never change the start or finish to a different
   place if routing fails — retry with a different cycling path between the SAME two points,
   or draw the line manually along real streets. Wrong destinations break the trail.
4) Export / download the layer as KMZ (or KML) to the Desktop or Downloads folder.
   Remember the exact file name and path.
5) Open Google Earth Studio (browser app) — it may already be open. Focus it.
6) Open this existing project file (overwrite / save into it): {esp}
7) Set timeline duration to about {duration_s} seconds if editable.
8) Import the KMZ/KML you exported into the Earth Studio project.
   If you cannot find the file by scrolling the import file explorer, use the SEARCH BAR
   at the bottom of the import page file explorer and type the file name. Do not stall
   waiting for the file to appear visually.
9) Scrub or press Play so motion is visible along the path.
10) Save the project, overwriting {esp}.

Do not invent unrelated locations. Prefer real Presidio → Richmond cycling-friendly roads.
If a dialog blocks you, dismiss or confirm the safe default and continue.
""".strip()


def demo_task_yosemite_import(
    *,
    esp_path: Path,
    kmz_path: Path,
    duration_s: float = 30.0,
) -> str:
    esp = esp_path.resolve()
    kmz = kmz_path.resolve()
    return f"""
GeoWave Demo — Yosemite backup (FIRST-PERSON wingsuit view).

1) Focus Google Earth Studio (warm session OK).
2) Open existing project: {esp}
3) Set timeline duration near {duration_s}s if possible.
4) Import this KMZ path file: {kmz}
5) Prefer a first-person / POV style along the path (camera on the trail looking forward),
   not an F1 chase drone orbiting around the subject.
6) Play or scrub so motion is visible.
7) Save, overwriting {esp}.
""".strip()


def lab_task_apply_keyframes(
    *,
    esp_path: Path,
    keyframes: KeyframesArtifact,
    max_keyframes: int = 12,
) -> str:
    """Lab: attempt KEYFRAME_UPSERT-style edits from compiled samples."""
    esp = esp_path.resolve()
    samples = keyframes.samples[:max_keyframes]
    lines = [
        "GeoWave Lab — Apply compiled keyframes in Google Earth Studio.",
        f"Open project: {esp}",
        "For each keyframe below, go to that time on the timeline and set camera attributes",
        "(lat/lon/altitude/heading/tilt/roll) as closely as the UI allows. Then save.",
        f"Apply up to {len(samples)} keyframes:",
    ]
    for i, s in enumerate(samples, 1):
        lines.append(
            f"{i}. t={s.time_s}s lat={s.latitude:.6f} lon={s.longitude:.6f} "
            f"alt_m={s.altitude_m:.1f} heading={s.heading_deg:.1f} tilt={s.tilt_deg:.1f} "
            f"roll={s.roll_deg:.1f} ease={s.ease}"
        )
    lines.append(f"Save overwriting {esp}. Do not change the story locations.")
    return "\n".join(lines)


def demo_ops_placeholder(scenario: ScenarioId) -> list[DesktopOp]:
    if scenario == ScenarioId.YOSEMITE_BACKUP:
        return [
            DesktopOp(op="STUDIO_SESSION_ENSURE"),
            DesktopOp(op="PROJECT_OPEN", args={"path": "Yosemite.esp"}),
            DesktopOp(op="IMPORT_KMZ", args={"path": "route.kmz"}),
            DesktopOp(op="PROJECT_SAVE"),
        ]
    return [
        DesktopOp(op="STUDIO_SESSION_ENSURE"),
        DesktopOp(op="MY_MAPS_DRAW_ROUTE", args={"name": "GeoWave Cycling downtown"}),
        DesktopOp(op="PROJECT_OPEN", args={"path": "Cycling downtown.esp"}),
        DesktopOp(op="IMPORT_KMZ", args={"path": "from_my_maps_export"}),
        DesktopOp(op="PROJECT_SAVE"),
    ]
