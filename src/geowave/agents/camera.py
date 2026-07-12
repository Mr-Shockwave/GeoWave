from __future__ import annotations

import json
import re
from pathlib import Path
from uuid import uuid4

from geowave.artifacts.store import ArtifactStore
from geowave.config import SCENARIO_DURATION_S
from geowave.golden import load_golden_pack
from geowave.llm.port import LlmPort
from geowave.models.camera import CameraPlan, Movement, Shot
from geowave.models.common import ArtifactKind, ArtifactMeta, ScenarioId
from geowave.models.elevation import ElevationProfile
from geowave.models.project import ProjectConfig
from geowave.models.route import RouteArtifact


SYSTEM = """You are the GeoWave Camera Planner.
Return ONLY valid JSON for a camera plan with this shape:
{
  "shots": [
    {
      "shot_id": "s1",
      "movement": "follow_trail|orbit|zoom|point_to_point",
      "duration_s": 4.0,
      "target": "...",
      "altitude_m": 100,
      "heading_deg": null,
      "pitch_deg": -20,
      "roll_deg": 0,
      "transition": "ease_in_out",
      "expected_goal": "...",
      "review_target": "..."
    }
  ],
  "notes": "..."
}
Rules:
- Total duration_s of shots MUST equal the required total exactly.
- Trail style: F1 race drone — target moves with trail; camera relative bearing
  cycles back→front clockwise, high front→back, then counterclockwise if time remains.
- First-person is referenced only unless total time allows a short insert.
- Prefer 3-6 shots.
"""


def _template_plan(
    config: ProjectConfig,
    duration: float,
) -> CameraPlan:
    meta = ArtifactMeta(
        id=str(uuid4()),
        project_id=config.project_id,
        kind=ArtifactKind.CAMERA_PLAN,
        created_by="camera_planner",
        scenario_id=config.scenario_id,
        mode=config.mode,
        extra={"style_primary": "f1_drone", "source": "template"},
    )
    if duration <= 15:
        shots = [
            Shot(
                shot_id="t1",
                movement=Movement.FOLLOW_TRAIL,
                duration_s=4,
                target="along_trail",
                altitude_m=55,
                pitch_deg=-18,
                expected_goal="rear chase",
                review_target="stable follow",
            ),
            Shot(
                shot_id="t2",
                movement=Movement.ORBIT,
                duration_s=4,
                target="along_trail",
                altitude_m=65,
                pitch_deg=-22,
                expected_goal="CW back to front",
                review_target="smooth bearing",
            ),
            Shot(
                shot_id="t3",
                movement=Movement.FOLLOW_TRAIL,
                duration_s=4,
                target="along_trail",
                altitude_m=95,
                pitch_deg=-55,
                expected_goal="top front to back",
                review_target="clearance",
            ),
            Shot(
                shot_id="t4",
                movement=Movement.ORBIT,
                duration_s=3,
                target="along_trail",
                altitude_m=60,
                pitch_deg=-20,
                expected_goal="CCW re-chase",
                review_target="arrival",
            ),
        ]
    else:
        # 30s template
        shots = [
            Shot(
                shot_id="t1",
                movement=Movement.ZOOM,
                duration_s=5,
                target="start",
                altitude_m=3200,
                pitch_deg=-25,
                expected_goal="reveal",
                review_target="establish",
            ),
            Shot(
                shot_id="t2",
                movement=Movement.FOLLOW_TRAIL,
                duration_s=7,
                target="along_trail",
                altitude_m=2900,
                pitch_deg=-20,
                expected_goal="rear chase",
                review_target="follow",
            ),
            Shot(
                shot_id="t3",
                movement=Movement.ORBIT,
                duration_s=6,
                target="along_trail",
                altitude_m=3000,
                pitch_deg=-28,
                expected_goal="CW front",
                review_target="bearing",
            ),
            Shot(
                shot_id="t4",
                movement=Movement.FOLLOW_TRAIL,
                duration_s=6,
                target="along_trail",
                altitude_m=3400,
                pitch_deg=-60,
                expected_goal="top reverse",
                review_target="valley",
            ),
            Shot(
                shot_id="t5",
                movement=Movement.ORBIT,
                duration_s=6,
                target="finish",
                altitude_m=2800,
                pitch_deg=-30,
                expected_goal="CCW settle",
                review_target="iconic end",
            ),
        ]
    return CameraPlan(
        meta=meta,
        shots=shots,
        total_duration_s=duration,
        notes="F1 drone template; ESP duration locked",
    )


def _parse_llm_plan(config: ProjectConfig, duration: float, raw: str, llm_name: str) -> CameraPlan:
    match = re.search(r"\{[\s\S]*\}", raw)
    if not match:
        raise ValueError("LLM camera plan missing JSON object")
    data = json.loads(match.group(0))
    shots = [Shot.model_validate(s) for s in data["shots"]]
    total = sum(s.duration_s for s in shots)
    if abs(total - duration) > 0.05:
        # rescale to locked ESP duration
        scale = duration / total
        shots = [
            s.model_copy(update={"duration_s": round(s.duration_s * scale, 3)}) for s in shots
        ]
        # fix rounding drift on last shot
        drift = duration - sum(s.duration_s for s in shots)
        shots[-1] = shots[-1].model_copy(
            update={"duration_s": round(shots[-1].duration_s + drift, 3)}
        )
    meta = ArtifactMeta(
        id=str(uuid4()),
        project_id=config.project_id,
        kind=ArtifactKind.CAMERA_PLAN,
        created_by="camera_planner",
        scenario_id=config.scenario_id,
        mode=config.mode,
        extra={"style_primary": "f1_drone", "source": f"llm:{llm_name}"},
    )
    return CameraPlan(
        meta=meta,
        shots=shots,
        total_duration_s=duration,
        notes=data.get("notes", ""),
    )


def run_camera(
    config: ProjectConfig,
    store: ArtifactStore,
    route: RouteArtifact,
    elevation: ElevationProfile,
    *,
    llm: LlmPort | None,
    use_live: bool,
    golden_root: Path | None = None,
) -> Path:
    duration = SCENARIO_DURATION_S[config.scenario_id.value]

    if use_live and llm is not None:
        user = (
            f"Required total duration_s: {duration} (LOCKED — match ESP video slots)\n"
            f"Scenario: {config.scenario_id.value}\n"
            f"Prompt: {config.prompt}\n"
            f"Route points: {len(route.points)} source={route.source}\n"
            f"Elevation source: {elevation.source} samples={len(elevation.samples)}\n"
            f"Min clearance m: {elevation.min_clearance_m}\n"
        )
        try:
            plan = _parse_llm_plan(config, duration, llm.complete(SYSTEM, user), llm.name)
            return store.write_model(ArtifactKind.CAMERA_PLAN, "camera_plan", plan, fmt="yaml")
        except Exception:
            plan = _template_plan(config, duration)
            return store.write_model(ArtifactKind.CAMERA_PLAN, "camera_plan", plan, fmt="yaml")

    pack = load_golden_pack(config.scenario_id.value, golden_root=golden_root)
    plan = pack.camera_plan.model_copy(
        update={
            "meta": ArtifactMeta(
                id=str(uuid4()),
                project_id=config.project_id,
                kind=ArtifactKind.CAMERA_PLAN,
                created_by="camera_planner",
                scenario_id=config.scenario_id,
                mode=config.mode,
                extra={"style_primary": "f1_drone", "source": "golden_fixture"},
            ),
            "total_duration_s": duration,
        }
    )
    return store.write_model(ArtifactKind.CAMERA_PLAN, "camera_plan", plan, fmt="yaml")
