from __future__ import annotations

from fastapi import FastAPI

from geowave import __version__
from geowave.config import get_settings

app = FastAPI(title="GeoWave", version=__version__)


@app.get("/health")
def health() -> dict[str, str]:
    settings = get_settings()
    return {
        "status": "ok",
        "version": __version__,
        "mode": settings.geowave_mode.value,
        "dry_run": str(settings.dry_run).lower(),
    }


@app.get("/scenarios")
def scenarios() -> dict[str, list[dict[str, str]]]:
    return {
        "scenarios": [
            {
                "id": "cycling_downtown",
                "title": "Cycling downtown",
                "prompt": (
                    "Cycling downtown from Picnic Lookout, Presidio Park "
                    "to Arguello Blvd & Geary Blvd"
                ),
            },
            {
                "id": "yosemite_backup",
                "title": "Yosemite wingsuit",
                "prompt": "Yosemite wingsuit from Clouds Rest Peak to Tunnel View",
            },
        ]
    }
