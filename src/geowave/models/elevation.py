from __future__ import annotations

from pydantic import BaseModel, Field

from geowave.models.common import ArtifactMeta


class ElevationSample(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    terrain_elev_m: float
    along_track_m: float | None = Field(default=None, ge=0)


class ElevationProfile(BaseModel):
    meta: ArtifactMeta
    samples: list[ElevationSample] = Field(min_length=1)
    source: str = "fixture"
    min_clearance_m: float = Field(default=10.0, gt=0)
