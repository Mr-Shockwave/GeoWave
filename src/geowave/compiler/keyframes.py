"""Keyframe Compiler — camera_plan + route + elevation → keyframes.json + Layer-A ops.

Phase 1a default density: sparse (shot endpoints / orbit joins).
Dense sampling is implemented and selected via Settings.keyframe_density=dense.
"""

from __future__ import annotations

import math
from enum import Enum
from uuid import uuid4

from geowave.config import Settings, get_settings
from geowave.constraints.clearance import enforce_clearance, terrain_at
from geowave.models.camera import CameraPlan, Movement, Shot
from geowave.models.common import ArtifactKind, ArtifactMeta, RunMode, ScenarioId
from geowave.models.desktop import DesktopOp
from geowave.models.elevation import ElevationProfile
from geowave.models.keyframes import KeyframeSample, KeyframesArtifact
from geowave.models.route import RouteArtifact, RoutePoint


class KeyframeDensity(str, Enum):
    SPARSE = "sparse"
    DENSE = "dense"


COMPILER_VERSION = "0.2.0"


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _route_point_at(points: list[RoutePoint], t: float) -> RoutePoint:
    """t in [0, 1] along polyline (vertex-parameterized)."""
    t = max(0.0, min(1.0, t))
    if len(points) == 1:
        return points[0]
    pos = t * (len(points) - 1)
    i = int(math.floor(pos))
    if i >= len(points) - 1:
        return points[-1]
    frac = pos - i
    a, b = points[i], points[i + 1]
    return RoutePoint(
        latitude=_lerp(a.latitude, b.latitude, frac),
        longitude=_lerp(a.longitude, b.longitude, frac),
        elevation_m=(
            None
            if a.elevation_m is None or b.elevation_m is None
            else _lerp(a.elevation_m, b.elevation_m, frac)
        ),
        name=a.name or b.name,
    )


def _path_heading_deg(points: list[RoutePoint], t: float) -> float:
    t0 = max(0.0, t - 0.01)
    t1 = min(1.0, t + 0.01)
    a = _route_point_at(points, t0)
    b = _route_point_at(points, t1)
    dlat = b.latitude - a.latitude
    dlon = b.longitude - a.longitude
    return (math.degrees(math.atan2(dlon, dlat)) + 360.0) % 360.0


def _offset_latlon(
    lat: float,
    lon: float,
    bearing_deg: float,
    distance_m: float,
) -> tuple[float, float]:
    br = math.radians(bearing_deg)
    dlat = (distance_m * math.cos(br)) / 111_320.0
    dlon = (distance_m * math.sin(br)) / (111_320.0 * max(0.2, math.cos(math.radians(lat))))
    return lat + dlat, lon + dlon


def _relative_bearing_for_shot(shot: Shot, shot_index: int, local_t: float) -> float:
    """F1-drone relative bearing from target: 180=rear, 0=front."""
    # Cycle pattern across shots: rear → CW to front → top reverse → CCW
    pattern = shot_index % 4
    if shot.movement == Movement.ORBIT:
        if pattern == 1:
            return _lerp(180.0, 0.0, local_t)  # CW back→front
        if pattern == 3:
            return _lerp(0.0, 180.0, local_t)  # CCW front→back (other way via negative)
        return _lerp(180.0, 0.0, local_t)
    if shot.movement == Movement.FOLLOW_TRAIL:
        if pattern == 2:
            return 0.0  # high front-ish for top pass start
        return 180.0  # rear chase
    if shot.movement == Movement.ZOOM:
        return 160.0
    return 180.0


def _horizontal_range_m(shot: Shot, shot_index: int) -> float:
    if shot.movement == Movement.FOLLOW_TRAIL and shot_index % 4 == 2:
        return 25.0  # top-down closer
    if shot.movement == Movement.ZOOM:
        return 120.0
    if shot.movement == Movement.ORBIT:
        return 70.0
    return 55.0


def _sample_times(shot: Shot, density: KeyframeDensity, dense_interval_s: float) -> list[float]:
    """Local times within shot [0, duration]."""
    if density == KeyframeDensity.DENSE:
        times = [0.0]
        t = dense_interval_s
        while t < shot.duration_s - 1e-9:
            times.append(round(t, 4))
            t += dense_interval_s
        if times[-1] < shot.duration_s:
            times.append(shot.duration_s)
        return times
    # sparse: endpoints; orbit gets a midpoint for bearing swing
    if shot.movement == Movement.ORBIT and shot.duration_s >= 2.0:
        return [0.0, shot.duration_s / 2.0, shot.duration_s]
    return [0.0, shot.duration_s]


def compile_keyframes(
    camera_plan: CameraPlan,
    route: RouteArtifact,
    elevation: ElevationProfile,
    *,
    project_id: str,
    scenario_id: ScenarioId,
    mode: RunMode,
    settings: Settings | None = None,
    density: KeyframeDensity | None = None,
) -> tuple[KeyframesArtifact, list[DesktopOp]]:
    settings = settings or get_settings()
    density = density or KeyframeDensity(
        (settings.keyframe_density or "sparse").lower()
    )
    min_clearance = settings.min_clearance_m
    dense_interval = settings.keyframe_dense_interval_s

    total = camera_plan.total_duration_s or sum(s.duration_s for s in camera_plan.shots)
    style = str(camera_plan.meta.extra.get("style_primary") or "f1_drone").lower()
    first_person = style in {"first_person", "fpv", "pov"} or scenario_id == ScenarioId.YOSEMITE_BACKUP

    samples: list[KeyframeSample] = []
    t_cursor = 0.0
    altitude_inferred = False

    for shot_index, shot in enumerate(camera_plan.shots):
        local_times = _sample_times(shot, density, dense_interval)
        for local_t_abs in local_times:
            local_t = 0.0 if shot.duration_s <= 0 else local_t_abs / shot.duration_s
            global_t = t_cursor + local_t_abs
            path_t = 0.0 if total <= 0 else global_t / total
            target = _route_point_at(route.points, path_t)
            path_heading = _path_heading_deg(route.points, path_t)

            if first_person:
                # On-path POV looking forward along the trail.
                cam_lat, cam_lon = target.latitude, target.longitude
                heading = path_heading
                rng = 0.0
                rel = 0.0
            else:
                rel = _relative_bearing_for_shot(shot, shot_index, local_t)
                cam_bearing = (path_heading + rel) % 360.0
                rng = _horizontal_range_m(shot, shot_index)
                cam_lat, cam_lon = _offset_latlon(
                    target.latitude, target.longitude, cam_bearing, rng
                )
                heading = path_heading if abs(rel) < 90 or rel > 270 else (path_heading + 180) % 360

            terrain = terrain_at(elevation, cam_lat, cam_lon)
            if shot.altitude_m is not None:
                alt = shot.altitude_m
            else:
                # FPV: eye/craft height above terrain; drone: higher default standoff
                standoff = 8.0 if first_person else 40.0
                alt = terrain + min_clearance + standoff
                altitude_inferred = True

            tilt = shot.pitch_deg if shot.pitch_deg is not None else (-12.0 if first_person else -25.0)
            tilt_studio = abs(tilt) if tilt < 0 else tilt

            samples.append(
                KeyframeSample(
                    time_s=round(global_t, 4),
                    latitude=cam_lat,
                    longitude=cam_lon,
                    altitude_m=alt,
                    heading_deg=heading,
                    tilt_deg=tilt_studio,
                    roll_deg=shot.roll_deg or 0.0,
                    target_latitude=target.latitude,
                    target_longitude=target.longitude,
                    target_altitude_m=terrain,
                    ease=shot.transition or "ease_in_out",
                )
            )
        t_cursor += shot.duration_s

    # Deduplicate identical timestamps keeping last
    by_t: dict[float, KeyframeSample] = {}
    for s in samples:
        by_t[s.time_s] = s
    samples = [by_t[k] for k in sorted(by_t)]

    meta = ArtifactMeta(
        id=str(uuid4()),
        project_id=project_id,
        kind=ArtifactKind.KEYFRAMES,
        created_by="keyframe_compiler",
        scenario_id=scenario_id,
        mode=mode,
        extra={
            "density": density.value,
            "dense_interval_s": dense_interval,
            "style_primary": "first_person" if first_person else "f1_drone",
            "note": "Phase 1a sparse default; set KEYFRAME_DENSITY=dense for denser path samples",
        },
    )
    artifact = KeyframesArtifact(
        meta=meta,
        samples=samples,
        compiler_version=COMPILER_VERSION,
        source_camera_plan_version=camera_plan.meta.version,
        source_route_version=route.meta.version,
        altitude_inferred=altitude_inferred,
    )
    artifact, _report = enforce_clearance(
        artifact,
        elevation,
        min_clearance_m=min_clearance,
    )

    ops = [
        DesktopOp(
            op="KEYFRAME_UPSERT",
            time_s=s.time_s,
            attrs={
                "latitude": s.latitude,
                "longitude": s.longitude,
                "altitude_m": s.altitude_m,
                "heading_deg": s.heading_deg,
                "tilt_deg": s.tilt_deg,
                "roll_deg": s.roll_deg,
                "target_latitude": s.target_latitude,
                "target_longitude": s.target_longitude,
                "target_altitude_m": s.target_altitude_m,
            },
            ease=s.ease,
            tolerance={"altitude_m": 25, "angle_deg": 2, "time_s": 0.1},
        )
        for s in artifact.samples
    ]
    return artifact, ops
