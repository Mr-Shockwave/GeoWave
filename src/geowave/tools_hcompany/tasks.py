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

1) Open Microsoft Edge (NOT Google Chrome) and go to Google My Maps (mymaps.google.com).
   Sign in if needed. Do all My Maps research / draw / export steps in Edge only.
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
    """Yosemite Demo: ESP + prepared KMZ → first-person wingsuit along route."""
    esp = esp_path.resolve()
    kmz = kmz_path.resolve()
    return f"""
GeoWave Demo — Yosemite wingsuit FIRST-PERSON (warm Earth Studio session).

Authority guideline: guidelines/yosemite_fpv_studio.md

INPUTS (do not invent other files):
- Earth Studio project: {esp}
- Route KMZ (already prepared): {kmz}
- Timeline length: about {duration_s} seconds

GOAL
True FPV / first-person wingsuit along the trail — NOT a distant zoom-in view.
Camera ON the path looking FORWARD; track points ON the trail (never off-trail);
steady descent Clouds Rest (~2975 m) → Tunnel View (~1400 m).

WORKFLOW (follow in order)
1) Focus Google Earth Studio. Open project: {esp}
2) Set timeline duration near {duration_s}s if editable.
   CRITICAL: Never drag/shrink the video or timeline view down to 1 frame —
   that makes Play/preview impossible. Keep the full ~{duration_s}s span.
3) Import exact KMZ: {kmz}
   If the file picker does not show it, use the SEARCH BAR and type the file name.
4) ZOOM IN to the trail at the start: search Clouds Rest / Clouds Rest Peak until the
   trail is close and readable (not a regional overview). Confirm KMZ path is visible.
5) Camera targets — LAST first, then FIRST (mandatory order):
   Opening/creating camera targets is SLOW (especially last, then first). Wait for each
   create to finish; do not spam clicks or reopen the panel.
   a) Create LAST camera target ON the trail at Tunnel View, altitude 1400 m. Wait.
   b) Only AFTER the last target exists, create FIRST camera target ON the trail at
      Clouds Rest / Clouds Rest Peak, altitude 2975 m. Wait.
   The first camera target must be created after the last camera target was created.
   Do not move these places.
6) Fit the real curved path (not a straight line between endpoints):
   - Prefer a moving camera target along the path, OR add targets/track points at
     midpoints and major turns along the trail.
   - All points ON the trail / KMZ path — never off-trail shortcuts.
   - Camera position on (or slightly above) the path looking forward.
   - CRITICAL: camera view must NEVER sit on / coincide with a camera target —
     keep the target ahead on the path.
   - NO orbit, NO chase drone, NO top-down map spin.
7) Align loop — at most 5 iterations:
   Play/scrub the FULL timeline → fix off-trail points, wrong heading, or zoom-only
   framing → keep smooth descent 2975→1400 → repeat until FPV is mostly aligned
   (or 5 passes used; then save best). Never collapse timeline to 1 frame while iterating.
8) Prefer ease-in-out / smooth interpolation. Save, overwriting {esp}.

If a dialog blocks you, confirm the safe default and continue.
""".strip()


def lab_task_apply_keyframes(
    *,
    esp_path: Path,
    keyframes: KeyframesArtifact,
    max_keyframes: int = 12,
    style: str = "generic",
) -> str:
    """Lab: attempt KEYFRAME_UPSERT-style edits from compiled samples."""
    esp = esp_path.resolve()
    samples = keyframes.samples[:max_keyframes]
    if style == "first_person":
        header = [
            "GeoWave Lab — Yosemite FIRST-PERSON keyframe apply.",
            "Follow guidelines/yosemite_fpv_studio.md: points ON trail, FPV not zoom-in,",
            "camera never coincides with its target; descent ~2975m → ~1400m.",
            "Create LAST camera target before FIRST (order mandatory). Camera-target UI is slow — wait.",
            "Never shrink timeline/video view to 1 frame (preview must stay possible).",
            f"Open project: {esp}",
            "Style lock: camera ON path, look FORWARD, steady descent, smooth easing.",
            "Do NOT orbit or chase from the side. Prefer fluent interpolation between poses.",
            "For each keyframe: jump to time t, set lat/lon/altitude/heading/tilt/roll,",
            "use smooth/ease transitions when the UI offers them, then advance.",
            f"Apply up to {len(samples)} keyframes in time order:",
        ]
    else:
        header = [
            "GeoWave Lab — Apply compiled keyframes in Google Earth Studio.",
            f"Open project: {esp}",
            "For each keyframe below, go to that time on the timeline and set camera attributes",
            "(lat/lon/altitude/heading/tilt/roll) as closely as the UI allows. Then save.",
            f"Apply up to {len(samples)} keyframes:",
        ]
    lines = list(header)
    for i, s in enumerate(samples, 1):
        ease = getattr(s, "ease", None) or "ease_in_out"
        lines.append(
            f"{i}. t={s.time_s}s lat={s.latitude:.6f} lon={s.longitude:.6f} "
            f"alt_m={s.altitude_m:.1f} heading={s.heading_deg:.1f} tilt={s.tilt_deg:.1f} "
            f"roll={s.roll_deg:.1f} ease={ease}"
        )
    if style == "first_person":
        lines.append(
            "After the last keyframe: Play full timeline — motion should be one smooth "
            "descending POV flight. Fix any obvious jump, then save."
        )
    lines.append(f"Save overwriting {esp}. Do not change the story locations.")
    return "\n".join(lines)


def demo_ops_placeholder(scenario: ScenarioId) -> list[DesktopOp]:
    if scenario == ScenarioId.YOSEMITE_BACKUP:
        return [
            DesktopOp(op="STUDIO_SESSION_ENSURE"),
            DesktopOp(op="PROJECT_OPEN", args={"path": "Yosemite.esp"}),
            DesktopOp(op="IMPORT_KMZ", args={"path": "route.kmz"}),
            DesktopOp(op="CAMERA_STYLE_FIRST_PERSON", args={"descent": "steady"}),
            DesktopOp(op="PROJECT_SAVE"),
        ]
    return [
        DesktopOp(op="STUDIO_SESSION_ENSURE"),
        DesktopOp(op="MY_MAPS_DRAW_ROUTE", args={"name": "GeoWave Cycling downtown"}),
        DesktopOp(op="PROJECT_OPEN", args={"path": "Cycling downtown.esp"}),
        DesktopOp(op="IMPORT_KMZ", args={"path": "from_my_maps_export"}),
        DesktopOp(op="PROJECT_SAVE"),
    ]
