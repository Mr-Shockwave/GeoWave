"""Open-TopoData elevation fallback."""

from __future__ import annotations

import httpx

from geowave.elevation.terrarium import ElevSample


class OpenTopoDataSampler:
    name = "opentopodata"

    def __init__(self, base_url: str, api_key: str | None = None) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key

    def sample_many(self, points: list[tuple[float, float]]) -> list[ElevSample]:
        """points as (lat, lon)."""
        if not points:
            return []
        locations = "|".join(f"{lat},{lon}" for lat, lon in points)
        params: dict[str, str] = {"locations": locations}
        if self.api_key:
            params["key"] = self.api_key
        with httpx.Client(timeout=60.0) as client:
            response = client.get(self.base_url, params=params)
            response.raise_for_status()
            data = response.json()
        results = data.get("results") or []
        out: list[ElevSample] = []
        for (lat, lon), row in zip(points, results, strict=False):
            elev = row.get("elevation")
            if elev is None:
                continue
            out.append(
                ElevSample(
                    latitude=lat,
                    longitude=lon,
                    terrain_elev_m=float(elev),
                    source=self.name,
                    zoom_used=0,
                )
            )
        return out

    def sample(self, latitude: float, longitude: float) -> ElevSample:
        rows = self.sample_many([(latitude, longitude)])
        if not rows:
            raise RuntimeError("Open-TopoData returned no elevation")
        return rows[0]
