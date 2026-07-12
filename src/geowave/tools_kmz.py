"""Minimal KMZ / KML helpers for golden packs and later agents."""

from __future__ import annotations

import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from geowave.models.route import RoutePoint

KML_NS = {
    "kml": "http://www.opengis.net/kml/2.2",
    "gx": "http://www.google.com/kml/ext/2.2",
}


def _parse_kml_root(path: Path) -> ET.Element:
    if path.suffix.lower() == ".kmz":
        with zipfile.ZipFile(path) as zf:
            kml_name = next(n for n in zf.namelist() if n.lower().endswith(".kml"))
            return ET.fromstring(zf.read(kml_name))
    return ET.fromstring(path.read_text(encoding="utf-8"))


def extract_lookat_points(path: Path) -> list[RoutePoint]:
    """Extract ordered points from gx:Tour LookAt entries or LineString coordinates."""
    root = _parse_kml_root(path)
    points: list[RoutePoint] = []

    for lookat in root.findall(".//kml:LookAt", KML_NS):
        lat_el = lookat.find("kml:latitude", KML_NS)
        lon_el = lookat.find("kml:longitude", KML_NS)
        alt_el = lookat.find("kml:altitude", KML_NS)
        if lat_el is None or lon_el is None or lat_el.text is None or lon_el.text is None:
            continue
        alt = float(alt_el.text) if alt_el is not None and alt_el.text else None
        if alt == 0:
            alt = None
        points.append(
            RoutePoint(
                latitude=float(lat_el.text),
                longitude=float(lon_el.text),
                elevation_m=alt,
            )
        )

    if points:
        return points

    for coords_el in root.findall(".//kml:coordinates", KML_NS):
        if not coords_el.text:
            continue
        for token in coords_el.text.strip().split():
            parts = token.split(",")
            if len(parts) < 2:
                continue
            lon, lat = float(parts[0]), float(parts[1])
            elev = float(parts[2]) if len(parts) > 2 else None
            if elev == 0:
                elev = None
            points.append(RoutePoint(latitude=lat, longitude=lon, elevation_m=elev))
    return points


def subsample(points: list[RoutePoint], max_points: int) -> list[RoutePoint]:
    if len(points) <= max_points:
        return points
    if max_points == 1:
        return [points[0]]
    step = (len(points) - 1) / (max_points - 1)
    idxs = [round(i * step) for i in range(max_points)]
    return [points[i] for i in idxs]
