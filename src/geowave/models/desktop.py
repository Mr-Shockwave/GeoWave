from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from geowave.models.common import ArtifactMeta, utc_now


class DesktopOp(BaseModel):
    """Layer-A semantic Studio op (see desktop_execution_contract.md)."""

    op: str
    args: dict[str, Any] = Field(default_factory=dict)
    time_s: float | None = None
    attrs: dict[str, Any] = Field(default_factory=dict)
    ease: str | None = None
    tolerance: dict[str, float] = Field(default_factory=dict)


class ExecutionTraceEvent(BaseModel):
    op: str
    args: dict[str, Any] = Field(default_factory=dict)
    ok: bool
    error_code: str | None = None
    evidence_paths: list[str] = Field(default_factory=list)
    adapter: str = "mock"
    at: datetime = Field(default_factory=utc_now)


class ExecutionTrace(BaseModel):
    meta: ArtifactMeta
    events: list[ExecutionTraceEvent] = Field(default_factory=list)
    dry_run: bool = True
