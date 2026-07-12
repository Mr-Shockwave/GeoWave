"""NemoClaw-shaped validation without requiring Docker OpenShell.

Full NVIDIA/NemoClaw sandbox: https://github.com/NVIDIA/NemoClaw
Windows Home without Docker: use this policy adapter + optional NVIDIA inference.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import httpx
import yaml

from geowave.ports import ValidationDecision, ValidationRequest, ValidationResult
from geowave.ports.local_allowlist import LocalAllowlistGate


def load_policy(path: Path) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


class NemoClawPolicyAdapter:
    """Preferred ValidationPort for Phase 1a without Docker.

    1) Apply demo allowlist policy (NemoClaw-shaped Auto Approval)
    2) Optional NVIDIA Build inference for escalate / ambiguous actions
    3) Fall back to LocalAllowlistGate if enabled
    """

    name = "nemoclaw_policy"

    def __init__(
        self,
        *,
        policy_path: Path,
        nvidia_api_key: str | None = None,
        nvidia_model: str = "meta/llama-3.1-8b-instruct",
        openai_api_key: str | None = None,
        allow_fallback: bool = True,
        use_inference: bool = True,
        fallback: LocalAllowlistGate | None = None,
    ) -> None:
        self.policy_path = policy_path
        self.policy = load_policy(policy_path) if policy_path.exists() else {}
        self.nvidia_api_key = nvidia_api_key
        self.nvidia_model = nvidia_model
        self.openai_api_key = openai_api_key
        self.allow_fallback = allow_fallback
        self.use_inference = use_inference
        self.fallback = fallback or LocalAllowlistGate()

    @property
    def configured(self) -> bool:
        return self.policy_path.exists()

    def evaluate(self, request: ValidationRequest) -> ValidationResult:
        action = request.action.lower().strip()
        allow = {a.lower() for a in (self.policy.get("allow") or [])}
        deny = {a.lower() for a in (self.policy.get("deny") or [])}

        if action in deny:
            return ValidationResult(
                decision=ValidationDecision.REJECT,
                adapter=self.name,
                message=f"NemoClaw demo policy DENY: '{action}'",
                fallback_used=False,
            )

        if action in allow or not request.irreversible:
            return ValidationResult(
                decision=ValidationDecision.APPROVE,
                adapter=self.name,
                message=f"NemoClaw demo Auto Approval: '{action}'",
                fallback_used=False,
            )

        # Ambiguous irreversible → optional inference, else escalate/fallback
        if self.use_inference:
            inferred = self._infer_decision(request)
            if inferred is not None:
                return inferred

        if self.allow_fallback:
            result = self.fallback.evaluate(request)
            result.fallback_used = True
            result.adapter = self.name
            result.message = f"NemoClaw policy escalate→local: {result.message}"
            return result

        return ValidationResult(
            decision=ValidationDecision.ESCALATE,
            adapter=self.name,
            message=f"NemoClaw policy requires human review for '{action}'",
        )

    def _infer_decision(self, request: ValidationRequest) -> ValidationResult | None:
        prompt = (
            "You are a NemoClaw-style irreversible-action gate for GeoWave.\n"
            "Reply with exactly one word: APPROVE, REJECT, or ESCALATE.\n"
            f"Action: {request.action}\n"
            f"Reason: {request.reason}\n"
            f"Metadata: {request.metadata}\n"
        )
        text: str | None = None
        provider = None
        if self.nvidia_api_key:
            text = self._nvidia_complete(prompt)
            provider = "nvidia_build"
        elif self.openai_api_key:
            text = self._openai_complete(prompt)
            provider = "openai"

        if not text:
            return None
        token = text.strip().split()[0].upper().replace(".", "")
        mapping = {
            "APPROVE": ValidationDecision.APPROVE,
            "REJECT": ValidationDecision.REJECT,
            "ESCALATE": ValidationDecision.ESCALATE,
        }
        decision = mapping.get(token)
        if decision is None:
            return None
        return ValidationResult(
            decision=decision,
            adapter=self.name,
            message=f"NemoClaw inference ({provider}): {decision.value} for '{request.action}'",
            fallback_used=False,
        )

    def _nvidia_complete(self, prompt: str) -> str | None:
        # Free-tier friendly NVIDIA Integrate API (build.nvidia.com)
        url = "https://integrate.api.nvidia.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.nvidia_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.nvidia_model,
            "messages": [
                {"role": "system", "content": "Reply with one word only: APPROVE REJECT or ESCALATE."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0,
            "max_tokens": 8,
        }
        try:
            with httpx.Client(timeout=45.0) as client:
                response = client.post(url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
            return data["choices"][0]["message"]["content"]
        except Exception:
            return None

    def _openai_complete(self, prompt: str) -> str | None:
        try:
            from openai import OpenAI

            client = OpenAI(api_key=self.openai_api_key)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "Reply with one word only: APPROVE REJECT or ESCALATE.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0,
                max_tokens=8,
            )
            return response.choices[0].message.content
        except Exception:
            return None
