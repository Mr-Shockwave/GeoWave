from fastapi.testclient import TestClient

from geowave.api.app import app


def test_health() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_scenarios_include_cycling_downtown() -> None:
    client = TestClient(app)
    response = client.get("/scenarios")
    ids = {item["id"] for item in response.json()["scenarios"]}
    assert "cycling_downtown" in ids
    assert "yosemite_backup" in ids
