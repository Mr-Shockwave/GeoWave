from __future__ import annotations

from pydantic import BaseModel, Field

from geowave.models.common import ArtifactMeta, RunMode, ScenarioId


class ProjectConfig(BaseModel):
    """Root project configuration written at init time."""

    meta: ArtifactMeta
    title: str
    prompt: str
    scenario_id: ScenarioId
    mode: RunMode
    duration_s: float | None = Field(default=None, gt=0)
    movement_constraints: list[str] = Field(default_factory=list)
    notes: str = ""

    @property
    def project_id(self) -> str:
        return self.meta.project_id
