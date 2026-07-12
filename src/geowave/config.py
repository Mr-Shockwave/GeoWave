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


class LlmPreferred(str, Enum):
    HCOMPANY = "hcompany"
    OPENAI = "openai"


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
    # Phase 1a default sparse; dense is supported for later smoother paths.
    keyframe_density: str = "sparse"  # sparse | dense
    keyframe_dense_interval_s: float = 0.5

    validation_preferred: ValidationPreferred = ValidationPreferred.NEMOCLAW
    nemoclaw_enabled: bool = True
    nemoclaw_allow_fallback: bool = True

    llm_preferred: LlmPreferred = LlmPreferred.HCOMPANY
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    anthropic_api_key: str | None = None
    google_maps_api_key: str | None = None
    google_search_api_key: str | None = None

    # Terrarium-compatible DEM template. Default = public AWS elevation tiles (no key).
    maplibre_dem_url: str = (
        "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
    )
    elevation_fixture_dir: Path = Path("assets/golden")
    # Open-TopoData fallback (usually no key). Example: https://api.opentopodata.org/v1/ned10m
    opentopodata_url: str = "https://api.opentopodata.org/v1/ned10m"
    opentopodata_api_key: str | None = None

    hcompany_api_key: str | None = None
    hcompany_base_url: str | None = None

    nemoclaw_endpoint: str | None = None
    nemoclaw_api_key: str | None = None
    # Docker-free demo: policy file + optional NVIDIA Build inference
    nemoclaw_use_inference: bool = True
    nvidia_api_key: str | None = None  # build.nvidia.com / integrate.api.nvidia.com
    nvidia_model: str = "meta/llama-3.1-8b-instruct"

    repo_root: Path = Field(default_factory=lambda: Path.cwd())

    def llm_live_ready(self) -> bool:
        if self.llm_preferred == LlmPreferred.HCOMPANY and self.hcompany_base_url:
            return True
        return bool(self.openai_api_key)


def get_settings() -> Settings:
    return Settings()


# Stable ESP-aligned durations (do not change casually — video slots are fixed).
SCENARIO_DURATION_S = {
    "cycling_downtown": 15.0,
    "yosemite_backup": 30.0,
    "lab": 20.0,
}
