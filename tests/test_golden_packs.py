from pathlib import Path

from geowave.golden import load_golden_pack
from geowave.tools_kmz import extract_lookat_points, subsample


ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "assets" / "golden"


def test_load_cycling_downtown_pack() -> None:
    pack = load_golden_pack("cycling_downtown", golden_root=GOLDEN)
    assert pack.route is not None
    assert pack.route.estimated_duration_s == 15
    assert pack.camera_plan.total_duration_s == 15
    assert len(pack.camera_plan.shots) == 4
    assert pack.camera_plan.meta.extra.get("style_primary") == "f1_drone"
    assert 78 <= pack.timeline_review.overall_score <= 85
    assert pack.kmz_path is None
    assert "Picnic Lookout" in pack.research_md
    assert any(p.name.endswith(".esp") for p in pack.esp_paths)


def test_load_yosemite_backup_pack() -> None:
    pack = load_golden_pack("yosemite_backup", golden_root=GOLDEN)
    assert pack.route is not None
    assert len(pack.route.points) == 24
    assert pack.camera_plan.total_duration_s == 30
    assert len(pack.camera_plan.shots) == 4
    assert pack.camera_plan.meta.extra.get("style_primary") == "first_person"
    assert pack.elevation.source == "synthetic_fixture"
    assert 75 <= pack.timeline_review.overall_score <= 85
    # KMZ is local/gitignored but should exist on this machine after user drop-in
    assert pack.kmz_path is not None
    assert pack.kmz_path.exists()
    assert any(p.name.endswith(".esp") for p in pack.esp_paths)


def test_yosemite_kmz_extracts_lookats() -> None:
    kmz = GOLDEN / "yosemite_backup" / "route.kmz"
    points = extract_lookat_points(kmz)
    assert len(points) == 108
    assert points[0].elevation_m is None  # altitude 0 treated as missing
    sub = subsample(points, 24)
    assert len(sub) == 24
    assert sub[0].latitude == points[0].latitude
    assert sub[-1].latitude == points[-1].latitude
