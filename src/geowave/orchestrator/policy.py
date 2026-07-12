"""Mode policy for orchestrated runs."""

from __future__ import annotations

from dataclasses import dataclass

from geowave.models.common import RunMode


@dataclass(frozen=True)
class ModePolicy:
    mode: RunMode
    soft_review_gates: bool
    allow_golden_fallback: bool
    execute_desktop_mode: str  # demo | lab | none
    max_plan_retries: int
    write_product_brief: bool

    @classmethod
    def for_mode(cls, mode: RunMode) -> ModePolicy:
        if mode == RunMode.LAB:
            return cls(
                mode=mode,
                soft_review_gates=False,
                allow_golden_fallback=False,
                execute_desktop_mode="lab",
                max_plan_retries=1,
                write_product_brief=False,
            )
        if mode == RunMode.PRODUCT:
            return cls(
                mode=mode,
                soft_review_gates=True,
                allow_golden_fallback=True,
                execute_desktop_mode="none",
                max_plan_retries=0,
                write_product_brief=True,
            )
        # Demo (default)
        return cls(
            mode=RunMode.DEMO,
            soft_review_gates=True,
            allow_golden_fallback=True,
            execute_desktop_mode="demo",
            max_plan_retries=0,
            write_product_brief=False,
        )
