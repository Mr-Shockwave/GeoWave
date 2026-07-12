from geowave.ports import ValidationDecision, ValidationRequest
from geowave.ports.local_allowlist import LocalAllowlistGate
from geowave.ports.nemoclaw import NemoClawPolicyAdapter
from geowave.validation import build_validation_port, default_policy_path


def test_local_allowlist_approves_import() -> None:
    gate = LocalAllowlistGate()
    result = gate.evaluate(ValidationRequest(action="import_kmz"))
    assert result.decision == ValidationDecision.APPROVE
    assert result.adapter == "local_allowlist"


def test_local_allowlist_rejects_delete() -> None:
    gate = LocalAllowlistGate()
    result = gate.evaluate(ValidationRequest(action="delete_project"))
    assert result.decision == ValidationDecision.REJECT


def test_nemoclaw_policy_auto_approves_execute_demo() -> None:
    adapter = NemoClawPolicyAdapter(
        policy_path=default_policy_path(),
        use_inference=False,
        allow_fallback=True,
    )
    result = adapter.evaluate(
        ValidationRequest(action="execute_demo", reason="judging", irreversible=True)
    )
    assert result.decision == ValidationDecision.APPROVE
    assert result.fallback_used is False
    assert "Auto Approval" in result.message


def test_nemoclaw_policy_denies_delete() -> None:
    adapter = NemoClawPolicyAdapter(
        policy_path=default_policy_path(),
        use_inference=False,
    )
    result = adapter.evaluate(ValidationRequest(action="delete_project", irreversible=True))
    assert result.decision == ValidationDecision.REJECT


def test_build_validation_port_prefers_nemoclaw_policy() -> None:
    port = build_validation_port()
    result = port.evaluate(ValidationRequest(action="import_kmz", irreversible=True))
    assert result.decision == ValidationDecision.APPROVE
