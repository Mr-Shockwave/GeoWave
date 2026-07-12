"""Nominatim geocoding — no Google Maps key; H Company Maps web is the long-term path."""

from __future__ import annotations

import httpx

from geowave.models.route import LatLon

USER_AGENT = "GeoWave/0.1 (hackathon; local-dev)"


def geocode(query: str, *, limit: int = 1) -> list[LatLon]:
    params = {"q": query, "format": "json", "limit": str(limit)}
    headers = {"User-Agent": USER_AGENT}
    with httpx.Client(timeout=30.0, headers=headers) as client:
        response = client.get("https://nominatim.openstreetmap.org/search", params=params)
        response.raise_for_status()
        rows = response.json()
    out: list[LatLon] = []
    for row in rows:
        out.append(LatLon(latitude=float(row["lat"]), longitude=float(row["lon"])))
    return out
