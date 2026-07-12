"""Sponsor ports — adapters live under tools/; core never imports sponsor SDKs."""

from __future__ import annotations

from enum import Enum
from typing import Any, Protocol, runtime_checkable

from pydantic import BaseModel, Field

from geowave.models.desktop import DesktopOp, ExecutionTrace


class ValidationDecision(str, Enum):
    APPROVE = "approve"
    REJECT = "reject"
    ESCALATE = "escalate"


class ValidationRequest(BaseModel):
    action: str
    reason: str = ""
    irreversible: bool = True
    metadata: dict[str, Any] = Field(default_factory=dict)


class ValidationResult(BaseModel):
    decision: ValidationDecision
    adapter: str
    message: str = ""
    fallback_used: bool = False


@runtime_checkable
class ValidationPort(Protocol):
    def evaluate(self, request: ValidationRequest) -> ValidationResult: ...


@runtime_checkable
class DesktopExecutor(Protocol):
    def execute(self, ops: list[DesktopOp], *, dry_run: bool = True) -> ExecutionTrace: ...
