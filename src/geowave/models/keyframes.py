from __future__ import annotations

from pydantic import BaseModel, Field

from geowave.models.common import ArtifactMeta


class KeyframeSample(BaseModel):
    time_s: float = Field(ge=0)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    altitude_m: float
    heading_deg: float = 0.0
    tilt_deg: float = 60.0
    roll_deg: float = 0.0
    target_latitude: float | None = None
    target_longitude: float | None = None
    target_altitude_m: float | None = None
    ease: str = "ease_in_out"


class KeyframesArtifact(BaseModel):
    meta: ArtifactMeta
    samples: list[KeyframeSample] = Field(min_length=1)
    compiler_version: str = "0.1.0"
    source_camera_plan_version: str | None = None
    source_route_version: str | None = None
    altitude_inferred: bool = False
