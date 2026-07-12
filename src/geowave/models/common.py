"""Shared enums and artifact metadata."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class ScenarioId(str, Enum):
    CYCLING_DOWNTOWN = "cycling_downtown"
    YOSEMITE_BACKUP = "yosemite_backup"
    LAB = "lab"


class RunMode(str, Enum):
    DEMO = "demo"
    LAB = "lab"
    PRODUCT = "product"


class ArtifactStatus(str, Enum):
    CREATED = "created"
    REVIEWED = "reviewed"
    APPROVED = "approved"
    CONSUMED = "consumed"
    ARCHIVED = "archived"


class ArtifactKind(str, Enum):
    PROJECT_CONFIG = "project_config"
    RESEARCH = "research"
    ROUTE = "route"
    ELEVATION = "elevation"
    CAMERA_PLAN = "camera_plan"
    KEYFRAMES = "keyframes"
    EARTHSTUDIO = "earthstudio"
    TIMELINE_REVIEW = "timeline_review"
    VIDEO_REVIEW = "video_review"
    RENDER = "render"
    EXECUTION_TRACE = "execution_trace"
    MOD_INTENT = "mod_intent"
    DESKTOP_OP = "desktop_op"


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class ArtifactMeta(BaseModel):
    id: str
    project_id: str
    kind: ArtifactKind
    parent_version: str | None = None
    created_by: str
    created_at: datetime = Field(default_factory=utc_now)
    version: str = "v1"
    status: ArtifactStatus = ArtifactStatus.CREATED
    confidence: float | None = Field(default=None, ge=0.0, le=1.0)
    review_score: float | None = Field(default=None, ge=0.0, le=100.0)
    dependencies: list[str] = Field(default_factory=list)
    scenario_id: ScenarioId
    mode: RunMode
    extra: dict[str, Any] = Field(default_factory=dict)
