from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class LlmPort(Protocol):
    name: str

    def complete(self, system: str, user: str) -> str: ...

    def configured(self) -> bool: ...
