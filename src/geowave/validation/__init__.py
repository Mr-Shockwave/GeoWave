"""Build the preferred ValidationPort for GeoWave."""

from __future__ import annotations

from pathlib import Path

from geowave.config import Settings, ValidationPreferred, get_settings
from geowave.ports import ValidationPort
from geowave.ports.local_allowlist import LocalAllowlistGate
from geowave.ports.nemoclaw import NemoClawPolicyAdapter


def default_policy_path(settings: Settings | None = None) -> Path:
    settings = settings or get_settings()
    root = settings.repo_root if settings.repo_root.exists() else Path.cwd()
    return root / "guidelines" / "validation_demo_policy.yaml"


def build_validation_port(settings: Settings | None = None) -> ValidationPort:
    settings = settings or get_settings()
    local = LocalAllowlistGate()

    if not settings.nemoclaw_enabled or settings.validation_preferred == ValidationPreferred.LOCAL:
        return local

    policy = default_policy_path(settings)
    return NemoClawPolicyAdapter(
        policy_path=policy,
        nvidia_api_key=settings.nvidia_api_key or settings.nemoclaw_api_key,
        nvidia_model=settings.nvidia_model,
        openai_api_key=settings.openai_api_key,
        allow_fallback=settings.nemoclaw_allow_fallback,
        use_inference=settings.nemoclaw_use_inference,
        fallback=local,
    )
