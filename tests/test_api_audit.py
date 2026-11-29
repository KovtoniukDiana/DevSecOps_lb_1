from fastapi.testclient import TestClient

from dragon_clinic import api


def test_slow_audit_does_not_change_the_result(monkeypatch):
    monkeypatch.setattr(api, "AUDIT_DELAY_MS", 1)   # імітація повільного журналу аудиту
    client = TestClient(api.app)

    resp = client.post("/dose", json={"species": "fire", "weight_kg": 100, "age_months": 120})

    assert resp.status_code == 200
    assert resp.json() == {"dose_mg": 200.0}
