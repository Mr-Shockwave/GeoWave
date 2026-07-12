"""Elevation profile service: Terrarium primary → Open-TopoData → golden fixture."""

from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from geowave.config import Settings, get_settings
from geowave.elevation.opentopodata import OpenTopoDataSampler
from geowave.elevation.terrarium import TerrariumDemSampler
from geowave.golden import load_golden_pack
from geowave.models.common import ArtifactKind, ArtifactMeta, RunMode, ScenarioId
from geowave.models.elevation import ElevationProfile, ElevationSample
from geowave.models.route import RouteArtifact


def build_elevation_profile(
    route: RouteArtifact,
    *,
    scenario_id: ScenarioId,
    mode: RunMode,
    settings: Settings | None = None,
    project_id: str,
    use_live: bool = True,
    golden_root: Path | None = None,
) -> ElevationProfile:
    settings = settings or get_settings()
    meta = ArtifactMeta(
        id=str(uuid4()),
        project_id=project_id,
        kind=ArtifactKind.ELEVATION,
        created_by="elevation_service",
        scenario_id=scenario_id,
        mode=mode,
    )

    if use_live:
        points = [(p.latitude, p.longitude) for p in route.points]
        try:
            dem = TerrariumDemSampler(settings.maplibre_dem_url)
            samples = [
                ElevationSample(
                    latitude=s.latitude,
                    longitude=s.longitude,
                    terrain_elev_m=s.terrain_elev_m,
                    along_track_m=None,
                )
                for s in (dem.sample(lat, lon) for lat, lon in points)
            ]
            return ElevationProfile(
                meta=meta.model_copy(update={"extra": {"provider": "terrarium"}}),
                samples=samples,
                source="terrarium",
                min_clearance_m=settings.min_clearance_m,
            )
        except Exception:
            try:
                oto = OpenTopoDataSampler(
                    settings.opentopodata_url,
                    settings.opentopodata_api_key,
                )
                elevs = oto.sample_many(points)
                samples = [
                    ElevationSample(
                        latitude=s.latitude,
                        longitude=s.longitude,
                        terrain_elev_m=s.terrain_elev_m,
                        along_track_m=None,
                    )
                    for s in elevs
                ]
                if samples:
                    return ElevationProfile(
                        meta=meta.model_copy(update={"extra": {"provider": "opentopodata"}}),
                        samples=samples,
                        source="opentopodata",
                        min_clearance_m=settings.min_clearance_m,
                    )
            except Exception:
                pass

    pack = load_golden_pack(scenario_id.value, golden_root=golden_root)
    fixture = pack.elevation
    return ElevationProfile(
        meta=meta.model_copy(
            update={
                "extra": {"provider": "golden_fixture", "from": fixture.meta.id},
                "confidence": fixture.meta.confidence,
            }
        ),
        samples=fixture.samples,
        source=f"fixture:{fixture.source}",
        min_clearance_m=settings.min_clearance_m,
    )
