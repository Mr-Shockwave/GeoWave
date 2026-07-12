from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from geowave.artifacts.store import ArtifactStore
from geowave.config import SCENARIO_DURATION_S, Settings, get_settings
from geowave.geocode.nominatim import geocode
from geowave.golden import load_golden_pack
from geowave.models.common import ArtifactKind, ArtifactMeta, RunMode, ScenarioId
from geowave.models.project import ProjectConfig
from geowave.models.route import RouteArtifact
from geowave.routing import StraightLineRouter
from geowave.tools_kmz import extract_lookat_points, subsample


def run_route(
    config: ProjectConfig,
    store: ArtifactStore,
    *,
    use_live: bool,
    settings: Settings | None = None,
    golden_root: Path | None = None,
    prefer_prepared_kmz_for_yosemite: bool = True,
) -> Path:
    settings = settings or get_settings()
    duration = SCENARIO_DURATION_S.get(config.scenario_id.value, 20.0)

    # Phase 1a: Yosemite backup prefers prepared KMZ. Post-1a default should be live like cycling.
    if config.scenario_id == ScenarioId.YOSEMITE_BACKUP and prefer_prepared_kmz_for_yosemite:
        pack = load_golden_pack(config.scenario_id.value, golden_root=golden_root)
        if pack.route is not None:
            route = pack.route.model_copy(
                update={
                    "meta": ArtifactMeta(
                        id=str(uuid4()),
                        project_id=config.project_id,
                        kind=ArtifactKind.ROUTE,
                        created_by="route_planner",
                        scenario_id=config.scenario_id,
                        mode=config.mode,
                        confidence=pack.route.confidence,
                        extra={"source": "prepared_kmz_phase1a"},
                    ),
                    "estimated_duration_s": duration,
                }
            )
            return store.write_model(ArtifactKind.ROUTE, "route", route)

    if use_live and config.scenario_id == ScenarioId.CYCLING_DOWNTOWN:
        start_hits = geocode("Picnic Lookout Immigrant Point Overlook Presidio San Francisco")
        end_hits = geocode("Arguello Boulevard and Geary Boulevard San Francisco")
        if not start_hits or not end_hits:
            raise RuntimeError("Nominatim geocode failed for cycling endpoints")
        router = StraightLineRouter(segments=8)
        points = router.route(start_hits[0], end_hits[0])
        points[0].name = "Picnic Lookout (geocoded)"
        points[-1].name = "Arguello & Geary (geocoded)"
        meta = ArtifactMeta(
            id=str(uuid4()),
            project_id=config.project_id,
            kind=ArtifactKind.ROUTE,
            created_by="route_planner",
            scenario_id=config.scenario_id,
            mode=config.mode,
            confidence=0.55,
            extra={
                "source": "nominatim+straight_line",
                "router": router.name,
                "note": "Final product should use real road routing (OSRM / H Company Maps)",
            },
        )
        route = RouteArtifact(
            meta=meta,
            points=points,
            estimated_duration_s=duration,
            source="nominatim+straight_line",
            confidence=0.55,
        )
        return store.write_model(ArtifactKind.ROUTE, "route", route)

    if use_live and config.scenario_id == ScenarioId.YOSEMITE_BACKUP:
        # Live-without-prepared: still read local golden KMZ if present (agent-ingested file)
        pack = load_golden_pack(config.scenario_id.value, golden_root=golden_root)
        if pack.kmz_path and pack.kmz_path.exists():
            pts = subsample(extract_lookat_points(pack.kmz_path), 24)
            meta = ArtifactMeta(
                id=str(uuid4()),
                project_id=config.project_id,
                kind=ArtifactKind.ROUTE,
                created_by="route_planner",
                scenario_id=config.scenario_id,
                mode=config.mode,
                confidence=0.7,
                extra={"source": "kmz_ingest"},
            )
            route = RouteArtifact(
                meta=meta,
                points=pts,
                estimated_duration_s=duration,
                source=str(pack.kmz_path),
                kmz_path=str(pack.kmz_path),
                confidence=0.7,
            )
            return store.write_model(ArtifactKind.ROUTE, "route", route)

    pack = load_golden_pack(config.scenario_id.value, golden_root=golden_root)
    if pack.route is None:
        raise FileNotFoundError("No golden route and live routing unavailable")
    route = pack.route.model_copy(
        update={
            "meta": ArtifactMeta(
                id=str(uuid4()),
                project_id=config.project_id,
                kind=ArtifactKind.ROUTE,
                created_by="route_planner",
                scenario_id=config.scenario_id,
                mode=config.mode,
                confidence=pack.route.confidence,
                extra={"source": "golden_fixture"},
            ),
            "estimated_duration_s": duration,
        }
    )
    return store.write_model(ArtifactKind.ROUTE, "route", route)
