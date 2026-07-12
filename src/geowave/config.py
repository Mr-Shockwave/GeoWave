from __future__ import annotations

from enum import Enum
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class RunMode(str, Enum):
    DEMO = "demo"
    LAB = "lab"
    PRODUCT = "product"


class ValidationPreferred(str, Enum):
    NEMOCLAW = "nemoclaw"
    LOCAL = "local"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    geowave_env: str = "dev"
    dry_run: bool = True
    geowave_mode: RunMode = RunMode.DEMO
    geowave_project_root: Path = Path("project")
    geowave_assets_root: Path = Path("assets/golden")
    min_clearance_m: float = 10.0

    validation_preferred: ValidationPreferred = ValidationPreferred.NEMOCLAW
    nemoclaw_enabled: bool = True
    nemoclaw_allow_fallback: bool = True

    openai_api_key: str | None = None
    anthropic_api_key: str | None = None
    google_maps_api_key: str | None = None
    google_search_api_key: str | None = None

    maplibre_dem_url: str | None = None
    elevation_fixture_dir: Path = Path("assets/golden")

    hcompany_api_key: str | None = None
    hcompany_base_url: str | None = None

    nemoclaw_endpoint: str | None = None
    nemoclaw_api_key: str | None = None

    repo_root: Path = Field(default_factory=lambda: Path.cwd())


def get_settings() -> Settings:
    return Settings()
