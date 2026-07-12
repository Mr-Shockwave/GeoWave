"""Local allowlist ValidationPort — always available fallback."""

from __future__ import annotations

from geowave.ports import ValidationDecision, ValidationRequest, ValidationResult

DEFAULT_ALLOWLIST = frozenset(
    {
        "import_kmz",
        "project_save",
        "project_open",
        "keyframe_upsert",
        "render_start",
        "export",
        "network_research",
    }
)

DEFAULT_DENY = frozenset({"delete_project", "overwrite_project"})


class LocalAllowlistGate:
    def __init__(
        self,
        allowlist: frozenset[str] | None = None,
        denylist: frozenset[str] | None = None,
    ) -> None:
        self.allowlist = allowlist or DEFAULT_ALLOWLIST
        self.denylist = denylist or DEFAULT_DENY

    def evaluate(self, request: ValidationRequest) -> ValidationResult:
        action = request.action.lower().strip()
        if action in self.denylist:
            return ValidationResult(
                decision=ValidationDecision.REJECT,
                adapter="local_allowlist",
                message=f"Action '{action}' is denylisted",
            )
        if action in self.allowlist or not request.irreversible:
            return ValidationResult(
                decision=ValidationDecision.APPROVE,
                adapter="local_allowlist",
                message=f"Action '{action}' allowlisted",
            )
        return ValidationResult(
            decision=ValidationDecision.ESCALATE,
            adapter="local_allowlist",
            message=f"Action '{action}' requires human review",
        )
