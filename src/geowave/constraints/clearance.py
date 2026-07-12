"""Terrain clearance constraints — illegal skims never reach H Company."""

from __future__ import annotations

from dataclasses import dataclass, field

from geowave.models.elevation import ElevationProfile
from geowave.models.keyframes import KeyframeSample, KeyframesArtifact


@dataclass
class ClearanceViolation:
    time_s: float
    latitude: float
    longitude: float
    camera_alt_m: float
    terrain_elev_m: float
    clearance_m: float
    min_clearance_m: float


@dataclass
class ConstraintReport:
    ok: bool
    violations: list[ClearanceViolation] = field(default_factory=list)
    repaired: list[ClearanceViolation] = field(default_factory=list)


def terrain_at(
    elevation: ElevationProfile,
    latitude: float,
    longitude: float,
) -> float:
    """Nearest-neighbor terrain sample (adequate for Phase 1a sparse compiles)."""
    if not elevation.samples:
        raise ValueError("Elevation profile has no samples")
    best = elevation.samples[0]
    best_d = (best.latitude - latitude) ** 2 + (best.longitude - longitude) ** 2
    for sample in elevation.samples[1:]:
        d = (sample.latitude - latitude) ** 2 + (sample.longitude - longitude) ** 2
        if d < best_d:
            best = sample
            best_d = d
    return best.terrain_elev_m


def validate_clearance(
    samples: list[KeyframeSample],
    elevation: ElevationProfile,
    *,
    min_clearance_m: float,
) -> ConstraintReport:
    violations: list[ClearanceViolation] = []
    for sample in samples:
        terrain = terrain_at(elevation, sample.latitude, sample.longitude)
        clearance = sample.altitude_m - terrain
        if clearance < min_clearance_m:
            violations.append(
                ClearanceViolation(
                    time_s=sample.time_s,
                    latitude=sample.latitude,
                    longitude=sample.longitude,
                    camera_alt_m=sample.altitude_m,
                    terrain_elev_m=terrain,
                    clearance_m=clearance,
                    min_clearance_m=min_clearance_m,
                )
            )
    return ConstraintReport(ok=not violations, violations=violations)


def enforce_clearance(
    artifact: KeyframesArtifact,
    elevation: ElevationProfile,
    *,
    min_clearance_m: float,
    margin_m: float = 2.0,
) -> tuple[KeyframesArtifact, ConstraintReport]:
    """Auto-raise illegal altitudes to terrain + min_clearance + margin (Demo path)."""
    report = validate_clearance(
        artifact.samples,
        elevation,
        min_clearance_m=min_clearance_m,
    )
    if report.ok:
        return artifact, report

    repaired: list[ClearanceViolation] = []
    new_samples: list[KeyframeSample] = []
    viol_by_time = {v.time_s: v for v in report.violations}
    for sample in artifact.samples:
        if sample.time_s in viol_by_time:
            v = viol_by_time[sample.time_s]
            safe = v.terrain_elev_m + min_clearance_m + margin_m
            repaired.append(v)
            new_samples.append(sample.model_copy(update={"altitude_m": safe}))
        else:
            # Also raise if nearest terrain would violate even when not exact match
            terrain = terrain_at(elevation, sample.latitude, sample.longitude)
            if sample.altitude_m < terrain + min_clearance_m:
                safe = terrain + min_clearance_m + margin_m
                repaired.append(
                    ClearanceViolation(
                        time_s=sample.time_s,
                        latitude=sample.latitude,
                        longitude=sample.longitude,
                        camera_alt_m=sample.altitude_m,
                        terrain_elev_m=terrain,
                        clearance_m=sample.altitude_m - terrain,
                        min_clearance_m=min_clearance_m,
                    )
                )
                new_samples.append(sample.model_copy(update={"altitude_m": safe}))
            else:
                new_samples.append(sample)

    updated = artifact.model_copy(
        update={
            "samples": new_samples,
            "altitude_inferred": True,
            "meta": artifact.meta.model_copy(
                update={
                    "extra": {
                        **artifact.meta.extra,
                        "clearance_repairs": len(repaired),
                        "min_clearance_m": min_clearance_m,
                    }
                }
            ),
        }
    )
    final = validate_clearance(updated.samples, elevation, min_clearance_m=min_clearance_m)
    return updated, ConstraintReport(ok=final.ok, violations=final.violations, repaired=repaired)
