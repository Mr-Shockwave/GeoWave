from __future__ import annotations

from pydantic import BaseModel, Field

from geowave.models.common import ArtifactMeta


class ModIntent(BaseModel):
    """Natural-language modification request before patch/blend."""

    meta: ArtifactMeta
    user_text: str
    target_section: str | None = None
    t0_s: float | None = Field(default=None, ge=0)
    t1_s: float | None = Field(default=None, ge=0)
    blend_window_s: float = Field(default=2.0, gt=0)
