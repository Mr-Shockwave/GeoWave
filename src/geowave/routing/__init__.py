"""Road routing ports — interim straight line; real roads are the product end-state."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from geowave.models.route import LatLon, RoutePoint


@runtime_checkable
class RoadRouter(Protocol):
    name: str

    def route(self, start: LatLon, end: LatLon) -> list[RoutePoint]: ...


class StraightLineRouter:
    """Interim router for Prompt 3. Replace with OSRM / Maps-via-H-Company later."""

    name = "straight_line"

    def __init__(self, segments: int = 8) -> None:
        self.segments = segments

    def route(self, start: LatLon, end: LatLon) -> list[RoutePoint]:
        points: list[RoutePoint] = []
        for i in range(self.segments + 1):
            t = i / self.segments
            points.append(
                RoutePoint(
                    latitude=start.latitude + (end.latitude - start.latitude) * t,
                    longitude=start.longitude + (end.longitude - start.longitude) * t,
                    name="start" if i == 0 else ("end" if i == self.segments else f"mid_{i}"),
                )
            )
        return points
