from pathlib import Path
from uuid import uuid4

from geowave.agents.pipeline import run_plan
from geowave.compiler.keyframes import KeyframeDensity, compile_keyframes
from geowave.config import Settings
from geowave.constraints.clearance import enforce_clearance, validate_clearance
from geowave.golden import load_golden_pack
from geowave.models.common import ArtifactKind, ArtifactMeta, RunMode, ScenarioId
from geowave.models.keyframes import KeyframeSample, KeyframesArtifact
from geowave.project.init import init_project


ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "assets" / "golden"


def test_forced_5m_agl_skim_rejected() -> None:
    pack = load_golden_pack("cycling_downtown", golden_root=GOLDEN)
    terrain = pack.elevation.samples[0].terrain_elev_m
    sample = KeyframeSample(
        time_s=0.0,
        latitude=pack.elevation.samples[0].latitude,
        longitude=pack.elevation.samples[0].longitude,
        altitude_m=terrain + 5.0,  # 5m AGL — illegal vs MIN_CLEARANCE 10
        heading_deg=0,
        tilt_deg=60,
    )
    report = validate_clearance([sample], pack.elevation, min_clearance_m=10.0)
    assert report.ok is False
    assert report.violations[0].clearance_m < 10.0


def test_auto_raise_repairs_skim() -> None:
    pack = load_golden_pack("cycling_downtown", golden_root=GOLDEN)
    terrain = pack.elevation.samples[0].terrain_elev_m
    meta = ArtifactMeta(
        id=str(uuid4()),
        project_id="t",
        kind=ArtifactKind.KEYFRAMES,
        created_by="test",
        scenario_id=ScenarioId.CYCLING_DOWNTOWN,
        mode=RunMode.DEMO,
    )
    artifact = KeyframesArtifact(
        meta=meta,
        samples=[
            KeyframeSample(
                time_s=0.0,
                latitude=pack.elevation.samples[0].latitude,
                longitude=pack.elevation.samples[0].longitude,
                altitude_m=terrain + 5.0,
            )
        ],
    )
    fixed, report = enforce_clearance(artifact, pack.elevation, min_clearance_m=10.0)
    assert report.repaired
    assert fixed.samples[0].altitude_m >= terrain + 10.0
    assert validate_clearance(fixed.samples, pack.elevation, min_clearance_m=10.0).ok


def test_compile_sparse_vs_dense_ready() -> None:
    pack = load_golden_pack("cycling_downtown", golden_root=GOLDEN)
    settings = Settings(keyframe_density="sparse", min_clearance_m=10)
    sparse, ops_s = compile_keyframes(
        pack.camera_plan,
        pack.route,
        pack.elevation,
        project_id="golden-cycling_downtown",
        scenario_id=ScenarioId.CYCLING_DOWNTOWN,
        mode=RunMode.DEMO,
        settings=settings,
        density=KeyframeDensity.SPARSE,
    )
    dense, ops_d = compile_keyframes(
        pack.camera_plan,
        pack.route,
        pack.elevation,
        project_id="golden-cycling_downtown",
        scenario_id=ScenarioId.CYCLING_DOWNTOWN,
        mode=RunMode.DEMO,
        settings=Settings(keyframe_density="dense", keyframe_dense_interval_s=0.5),
        density=KeyframeDensity.DENSE,
    )
    assert sparse.samples[0].time_s == 0.0
    assert abs(sparse.samples[-1].time_s - 15.0) < 0.05
    assert len(dense.samples) > len(sparse.samples)
    assert ops_s and ops_s[0].op == "KEYFRAME_UPSERT"
    assert len(ops_d) == len(dense.samples)
    # All clearances legal after compile
    assert validate_clearance(sparse.samples, pack.elevation, min_clearance_m=10.0).ok


def test_compile_yosemite_duration_30() -> None:
    pack = load_golden_pack("yosemite_backup", golden_root=GOLDEN)
    artifact, _ = compile_keyframes(
        pack.camera_plan,
        pack.route,
        pack.elevation,
        project_id="golden-yosemite_backup",
        scenario_id=ScenarioId.YOSEMITE_BACKUP,
        mode=RunMode.DEMO,
        settings=Settings(keyframe_density="sparse"),
    )
    assert abs(artifact.samples[-1].time_s - 30.0) < 0.05


def test_plan_includes_compile(tmp_path: Path) -> None:
    project_dir, _ = init_project(
        tmp_path,
        scenario_id=ScenarioId.CYCLING_DOWNTOWN,
        project_id="prompt4-plan",
    )
    result = run_plan(project_dir, force_fixture=True, golden_root=GOLDEN)
    assert result.keyframes_path.exists()
    assert result.studio_ops_path.exists()
