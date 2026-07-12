from __future__ import annotations

from pydantic import BaseModel, Field

from geowave.models.common import ArtifactMeta


class RubricScores(BaseModel):
    target_visibility: float = Field(ge=0, le=100)
    camera_motion: float = Field(ge=0, le=100)
    composition: float = Field(ge=0, le=100)
    cinematic_language: float = Field(ge=0, le=100)
    story_continuity: float = Field(ge=0, le=100)
    technical_quality: float = Field(ge=0, le=100)

    def overall(self) -> float:
        return (
            self.target_visibility * 0.25
            + self.camera_motion * 0.20
            + self.composition * 0.15
            + self.cinematic_language * 0.15
            + self.story_continuity * 0.15
            + self.technical_quality * 0.10
        )


def gate_label_for_score(overall: float) -> str:
    """Numeric-threshold labels (Demo does not hard-block on these)."""
    if overall >= 90:
        return "AUTONOMY_READY"  # Phase 2 aspirational
    if overall >= 80:
        return "DEMO_PRESENT"  # soft Demo present
    if overall >= 70:
        return "LAB_RETRY"
    return "MAJOR_REVISION"


class TimelineReview(BaseModel):
    meta: ArtifactMeta
    scores: RubricScores
    overall_score: float = Field(ge=0, le=100)
    problems: list[str] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)
    retry_recommended: bool = False
    gate_mode: str = "demo_present"
    gate_label: str = "DEMO_PRESENT"


class VideoReview(BaseModel):
    meta: ArtifactMeta
    scores: RubricScores
    overall_score: float = Field(ge=0, le=100)
    visual_stability: float | None = Field(default=None, ge=0, le=100)
    smoothness: float | None = Field(default=None, ge=0, le=100)
    source: str = "golden_mp4"
    gate_label: str = "DEMO_PRESENT"
    problems: list[str] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)
