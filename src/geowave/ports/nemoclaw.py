"""NemoClaw ValidationPort adapter — mandatory integration surface.

Full client wiring lands in Prompt 6 (https://github.com/NVIDIA/NemoClaw).
This module must exist and be preferred; LocalAllowlistGate is fallback.
"""

from __future__ import annotations

from geowave.ports import ValidationDecision, ValidationRequest, ValidationResult
from geowave.ports.local_allowlist import LocalAllowlistGate


class NemoClawAdapter:
    """Preferred ValidationPort.

    When `configured` is False or the remote call fails and fallback is allowed,
    delegates to LocalAllowlistGate.
    """

    def __init__(
        self,
        *,
        endpoint: str | None = None,
        api_key: str | None = None,
        allow_fallback: bool = True,
        fallback: LocalAllowlistGate | None = None,
    ) -> None:
        self.endpoint = endpoint
        self.api_key = api_key
        self.allow_fallback = allow_fallback
        self.fallback = fallback or LocalAllowlistGate()

    @property
    def configured(self) -> bool:
        return bool(self.endpoint)

    def evaluate(self, request: ValidationRequest) -> ValidationResult:
        if not self.configured:
            if not self.allow_fallback:
                return ValidationResult(
                    decision=ValidationDecision.ESCALATE,
                    adapter="nemoclaw",
                    message="NemoClaw not configured and fallback disabled",
                )
            result = self.fallback.evaluate(request)
            result.fallback_used = True
            result.message = f"NemoClaw unconfigured; fallback: {result.message}"
            return result

        # Prompt 6: replace with real NVIDIA/NemoClaw client call.
        # For now, fail closed to fallback so scaffolding tests stay offline.
        if self.allow_fallback:
            result = self.fallback.evaluate(request)
            result.fallback_used = True
            result.adapter = "nemoclaw"
            result.message = (
                f"NemoClaw adapter present (stub); fallback decision: {result.decision.value}"
            )
            return result

        return ValidationResult(
            decision=ValidationDecision.ESCALATE,
            adapter="nemoclaw",
            message="NemoClaw remote call not implemented yet (Prompt 6)",
        )
