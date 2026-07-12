"""Terrarium DEM tile sampler — primary elevation source (no API key)."""

from __future__ import annotations

import io
import math
from dataclasses import dataclass

import httpx
from PIL import Image


@dataclass(frozen=True)
class ElevSample:
    latitude: float
    longitude: float
    terrain_elev_m: float
    source: str
    zoom_used: int


def _lonlat_to_tile(lon: float, lat: float, zoom: int) -> tuple[float, float]:
    lat_rad = math.radians(lat)
    n = 2.0**zoom
    x = (lon + 180.0) / 360.0 * n
    y = (1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n
    return x, y


def decode_terrarium_rgb(r: int, g: int, b: int) -> float:
    return (r * 256.0 + g + b / 256.0) - 32768.0


class TerrariumDemSampler:
    name = "terrarium"

    def __init__(self, url_template: str, zoom: int = 12) -> None:
        self.url_template = url_template
        self.zoom = zoom
        self._tile_cache: dict[tuple[int, int, int], Image.Image] = {}

    def sample(self, latitude: float, longitude: float) -> ElevSample:
        x, y = _lonlat_to_tile(longitude, latitude, self.zoom)
        tx, ty = int(math.floor(x)), int(math.floor(y))
        image = self._get_tile(self.zoom, tx, ty)
        px = (x - tx) * image.width
        py = (y - ty) * image.height
        # bilinear via nearest for MVP stability
        ix = min(max(int(px), 0), image.width - 1)
        iy = min(max(int(py), 0), image.height - 1)
        r, g, b = image.convert("RGB").getpixel((ix, iy))[:3]
        elev = decode_terrarium_rgb(r, g, b)
        return ElevSample(
            latitude=latitude,
            longitude=longitude,
            terrain_elev_m=elev,
            source=self.name,
            zoom_used=self.zoom,
        )

    def _get_tile(self, z: int, x: int, y: int) -> Image.Image:
        key = (z, x, y)
        if key in self._tile_cache:
            return self._tile_cache[key]
        url = self.url_template.format(z=z, x=x, y=y)
        with httpx.Client(timeout=30.0) as client:
            response = client.get(url)
            response.raise_for_status()
            image = Image.open(io.BytesIO(response.content))
            image.load()
        self._tile_cache[key] = image
        return image
