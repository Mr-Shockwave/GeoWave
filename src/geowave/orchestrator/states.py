"""Orchestrator stages — real spine + stubs where code does not exist yet."""

from __future__ import annotations

from enum import Enum


class Stage(str, Enum):
    INIT = "INIT"
    INTAKE = "INTAKE"
    RESEARCH = "RESEARCH"
    ROUTE = "ROUTE"
    ELEVATION_PROFILE = "ELEVATION_PROFILE"
    CAMERA_PLAN = "CAMERA_PLAN"
    CONSTRAINT_CHECK = "CONSTRAINT_CHECK"
    TIMELINE_REVIEW = "TIMELINE_REVIEW"
    VIDEO_REVIEW = "VIDEO_REVIEW"
    DESKTOP_SETUP = "DESKTOP_SETUP"
    DESKTOP_IMPORT = "DESKTOP_IMPORT"
    DESKTOP_APPLY_KEYFRAMES = "DESKTOP_APPLY_KEYFRAMES"
    DESKTOP_VERIFY = "DESKTOP_VERIFY"
    RENDER_APPROVAL = "RENDER_APPROVAL"
    RENDERING = "RENDERING"
    PRODUCT_BRIEF = "PRODUCT_BRIEF"
    DEMO_FALLBACK = "DEMO_FALLBACK"
    DELIVER = "DELIVER"
    COMPLETE = "COMPLETE"
    HUMAN_REVIEW = "HUMAN_REVIEW"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


# Simplified linear Demo spine (implemented). MOD_* left for Prompt stretch / Phase 1a later.
DEMO_SPINE: list[Stage] = [
    Stage.INIT,
    Stage.INTAKE,
    Stage.RESEARCH,
    Stage.ROUTE,
    Stage.ELEVATION_PROFILE,
    Stage.CAMERA_PLAN,
    Stage.CONSTRAINT_CHECK,
    Stage.TIMELINE_REVIEW,
    Stage.VIDEO_REVIEW,
    Stage.DESKTOP_SETUP,
    Stage.DESKTOP_IMPORT,
    Stage.DESKTOP_VERIFY,
    Stage.DELIVER,
    Stage.COMPLETE,
]
