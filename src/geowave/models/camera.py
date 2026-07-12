from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field

from geowave.models.common import ArtifactMeta


class Movement(str, Enum):
    ZOOM = "zoom"
    ORBIT = "orbit"
    POINT_TO_POINT = "point_to_point"
    FOLLOW_TRAIL = "follow_trail"


class Shot(BaseModel):
    shot_id: str
    movement: Movement
    duration_s: float = Field(gt=0)
    target: str
    altitude_m: float | None = None
    heading_deg: float | None = None
    pitch_deg: float | None = None
    roll_deg: float | None = 0.0
    transition: str = "ease_in_out"
    expected_goal: str = ""
    review_target: str = ""


class CameraPlan(BaseModel):
    meta: ArtifactMeta
    shots: list[Shot] = Field(min_length=1)
    total_duration_s: float | None = Field(default=None, gt=0)
    notes: str = ""
