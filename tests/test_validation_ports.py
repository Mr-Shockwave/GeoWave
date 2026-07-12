from geowave.ports import ValidationDecision, ValidationRequest
from geowave.ports.local_allowlist import LocalAllowlistGate
from geowave.ports.nemoclaw import NemoClawAdapter


def test_local_allowlist_approves_import() -> None:
    gate = LocalAllowlistGate()
    result = gate.evaluate(ValidationRequest(action="import_kmz"))
    assert result.decision == ValidationDecision.APPROVE
    assert result.adapter == "local_allowlist"


def test_local_allowlist_rejects_delete() -> None:
    gate = LocalAllowlistGate()
    result = gate.evaluate(ValidationRequest(action="delete_project"))
    assert result.decision == ValidationDecision.REJECT


def test_nemoclaw_adapter_mandatory_surface_falls_back() -> None:
    adapter = NemoClawAdapter(endpoint=None, allow_fallback=True)
    result = adapter.evaluate(ValidationRequest(action="import_kmz"))
    assert result.decision == ValidationDecision.APPROVE
    assert result.fallback_used is True
