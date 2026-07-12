"""Export JSON Schemas from Pydantic models into schemas/."""

from __future__ import annotations

import json
from pathlib import Path

from geowave.models.camera import CameraPlan
from geowave.models.desktop import DesktopOp, ExecutionTrace
from geowave.models.elevation import ElevationProfile
from geowave.models.keyframes import KeyframesArtifact
from geowave.models.mod import ModIntent
from geowave.models.project import ProjectConfig
from geowave.models.review import TimelineReview, VideoReview
from geowave.models.route import RouteArtifact

EXPORTS: list[tuple[str, type]] = [
    ("project.schema.json", ProjectConfig),
    ("route.schema.json", RouteArtifact),
    ("camera_plan.schema.json", CameraPlan),
    ("keyframes.schema.json", KeyframesArtifact),
    ("elevation_profile.schema.json", ElevationProfile),
    ("timeline_review.schema.json", TimelineReview),
    ("video_review.schema.json", VideoReview),
    ("desktop_op.schema.json", DesktopOp),
    ("execution_trace.schema.json", ExecutionTrace),
    ("mod_intent.schema.json", ModIntent),
]


def export_schemas(out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for filename, model in EXPORTS:
        path = out_dir / filename
        path.write_text(
            json.dumps(model.model_json_schema(), indent=2) + "\n",
            encoding="utf-8",
        )
        written.append(path)
    return written


if __name__ == "__main__":
    export_schemas(Path("schemas"))
