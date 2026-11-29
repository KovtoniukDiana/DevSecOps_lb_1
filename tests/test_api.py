import pytest
from fastapi.testclient import TestClient

from dragon_clinic.api import app


@pytest.fixture
def client():
    return TestClient(app)


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


@pytest.mark.parametrize(
    "body, expected",
    [
        pytest.param({"species": "fire", "weight_kg": 100, "age_months": 120}, 200.0,
                     id="fire-adult"),
        pytest.param({"species": "ice", "weight_kg": 100, "age_months": 120}, 150.0,
                     id="ice-adult"),
        pytest.param({"species": "ice", "weight_kg": 100, "age_months": 12}, 75.0,
                     id="ice-hatchling-half-dose"),
        pytest.param({"species": "fire", "weight_kg": 5000, "age_months": 120}, 4000.0,
                     id="fire-capped-at-max"),
    ],
)
def test_dose_values(client, body, expected):
    resp = client.post("/dose", json=body)
    assert resp.status_code == 200
    assert resp.json() == {"dose_mg": expected}


@pytest.mark.parametrize(
    "weight",
    [pytest.param(9.99, id="below-min"), pytest.param(5000.01, id="above-max")],
)
def test_weight_out_of_range_is_bad_request(client, weight):
    resp = client.post("/dose", json={"species": "fire", "weight_kg": weight, "age_months": 120})
    assert resp.status_code == 400
    assert resp.json()["detail"] == f"Вага {weight} кг поза допустимим діапазоном 10–5000 кг"
    assert "Traceback" not in resp.text


@pytest.mark.parametrize(
    "body",
    [
        pytest.param({"species": "earth", "weight_kg": 100, "age_months": 120},
                     id="unknown-species"),
        pytest.param({"species": "fire", "weight_kg": "heavy", "age_months": 120},
                     id="weight-not-a-number"),
        pytest.param({"species": "fire", "age_months": 120},
                     id="missing-weight"),
        pytest.param({"species": "fire", "weight_kg": 100, "age_months": -1},
                     id="negative-age"),
        pytest.param({"species": "fire", "weight_kg": 100, "age_months": 12.5},
                     id="fractional-age"),
        pytest.param({"species": "fire'; DROP TABLE patients;--", "weight_kg": 100,
                      "age_months": 120},
                     id="sql-injection-in-species"),
    ],
)
def test_invalid_input_is_rejected_by_validation(client, body):
    resp = client.post("/dose", json=body)
    assert resp.status_code == 422
    assert "Traceback" not in resp.text
