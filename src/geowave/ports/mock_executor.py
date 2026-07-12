"""Mock DesktopExecutor for CI / DRY_RUN."""

from __future__ import annotations

from uuid import uuid4

from geowave.models.common import (
    ArtifactKind,
    ArtifactMeta,
    RunMode,
    ScenarioId,
)
from geowave.models.desktop import DesktopOp, ExecutionTrace, ExecutionTraceEvent


class MockExecutor:
    def execute(
        self,
        ops: list[DesktopOp],
        *,
        dry_run: bool = True,
        project_id: str = "dry-run",
        scenario_id: ScenarioId = ScenarioId.CYCLING_DOWNTOWN,
        mode: RunMode = RunMode.DEMO,
    ) -> ExecutionTrace:
        events = [
            ExecutionTraceEvent(
                op=op.op,
                args=op.args,
                ok=True,
                adapter="mock",
                evidence_paths=[],
            )
            for op in ops
        ]
        meta = ArtifactMeta(
            id=str(uuid4()),
            project_id=project_id,
            kind=ArtifactKind.EXECUTION_TRACE,
            created_by="mock_executor",
            scenario_id=scenario_id,
            mode=mode,
        )
        return ExecutionTrace(meta=meta, events=events, dry_run=dry_run)
