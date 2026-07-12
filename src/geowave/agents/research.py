from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from geowave.artifacts.store import ArtifactStore
from geowave.golden import load_golden_pack
from geowave.llm.port import LlmPort
from geowave.models.common import ArtifactKind, ArtifactMeta, RunMode, ScenarioId
from geowave.models.project import ProjectConfig


SYSTEM = """You are the GeoWave Research Agent for geographic cinematography.
Write a concise research.md for Google Earth Studio planning.
Include: story angle, named endpoints with best-effort lat/lon if known,
camera targets, risks, and confidence notes.
Do not invent survey-grade precision; mark estimates clearly.
Never create a route polyline — only research.
"""


def run_research(
    config: ProjectConfig,
    store: ArtifactStore,
    *,
    llm: LlmPort | None,
    use_live: bool,
    golden_root: Path | None = None,
) -> Path:
    if use_live and llm is not None:
        user = (
            f"Scenario: {config.scenario_id.value}\n"
            f"Title: {config.title}\n"
            f"Prompt: {config.prompt}\n"
            f"Mode: {config.mode.value}\n"
            "Produce research.md markdown only."
        )
        text = llm.complete(SYSTEM, user).strip()
        if not text.startswith("#"):
            text = f"# Research Report\n\n{text}"
        source = f"llm:{llm.name}"
    else:
        pack = load_golden_pack(config.scenario_id.value, golden_root=golden_root)
        text = pack.research_md
        source = "golden_fixture"

    meta = ArtifactMeta(
        id=str(uuid4()),
        project_id=config.project_id,
        kind=ArtifactKind.RESEARCH,
        created_by="research_agent",
        scenario_id=config.scenario_id,
        mode=config.mode,
        extra={"source": source},
    )
    # Store markdown beside a tiny json sidecar for meta
    path = store.next_version_path(ArtifactKind.RESEARCH, "research", ".md")
    path.write_text(text + "\n", encoding="utf-8")
    sidecar = path.with_suffix(".meta.json")
    sidecar.write_text(meta.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return path
