from __future__ import annotations

from pydantic import BaseModel, Field

from geowave.models.common import ArtifactMeta


class LatLon(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class RoutePoint(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    elevation_m: float | None = None
    name: str | None = None


class RouteArtifact(BaseModel):
    meta: ArtifactMeta
    points: list[RoutePoint] = Field(min_length=1)
    distance_m: float | None = Field(default=None, ge=0)
    estimated_duration_s: float | None = Field(default=None, gt=0)
    source: str = "unknown"
    kmz_path: str | None = None
    confidence: float | None = Field(default=None, ge=0, le=1)
