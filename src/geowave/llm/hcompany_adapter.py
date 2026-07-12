"""H Company LLM adapter — used when native chat endpoint is configured.

Until H Company exposes a stable chat API base URL, this reports unconfigured
and the factory falls through to OpenAI.
"""

from __future__ import annotations

import httpx


class HCompanyLlm:
    name = "hcompany"

    def __init__(self, base_url: str, api_key: str | None = None) -> None:
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key

    def configured(self) -> bool:
        return bool(self._base_url)

    def complete(self, system: str, user: str) -> str:
        headers = {"Content-Type": "application/json"}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"
        payload = {
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ]
        }
        with httpx.Client(timeout=60.0) as client:
            response = client.post(
                f"{self._base_url}/chat/completions",
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
            data = response.json()
        return data["choices"][0]["message"]["content"]
