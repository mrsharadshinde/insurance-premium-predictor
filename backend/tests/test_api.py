"""Tests for the Insurance Premium Predictor FastAPI backend."""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint():
    """GET /health should return 200 with status ok."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_predict_non_smoker():
    """POST /predict with a healthy non-smoker profile should return a low premium."""
    payload = {
        "age": 25,
        "sex": "female",
        "bmi": 22.0,
        "children": 0,
        "smoker": "no",
        "region": "northeast",
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "predicted_premium" in data
    assert data["currency"] == "USD"
    # Healthy non-smoker premium should be well below a smoker's
    assert data["predicted_premium"] > 0


def test_predict_smoker_higher_premium():
    """Smokers should receive significantly higher premium estimates."""
    base = {
        "age": 40,
        "sex": "male",
        "bmi": 30.0,
        "children": 1,
        "region": "southeast",
    }
    resp_non = client.post("/predict", json={**base, "smoker": "no"})
    resp_smo = client.post("/predict", json={**base, "smoker": "yes"})

    assert resp_non.status_code == 200
    assert resp_smo.status_code == 200

    premium_non = resp_non.json()["predicted_premium"]
    premium_smo = resp_smo.json()["predicted_premium"]

    # Smoker premium should be meaningfully higher
    assert premium_smo > premium_non * 1.5


def test_predict_age_increases_premium():
    """Older applicants should attract a higher premium, all else equal."""
    base = {
        "sex": "male",
        "bmi": 27.5,
        "children": 0,
        "smoker": "no",
        "region": "northwest",
    }
    resp_young = client.post("/predict", json={**base, "age": 20})
    resp_old = client.post("/predict", json={**base, "age": 60})

    assert resp_young.status_code == 200
    assert resp_old.status_code == 200
    assert resp_old.json()["predicted_premium"] > resp_young.json()["predicted_premium"]


def test_predict_invalid_age_too_low():
    """Age below 18 should be rejected with a 422 validation error."""
    payload = {
        "age": 10,
        "sex": "male",
        "bmi": 25.0,
        "children": 0,
        "smoker": "no",
        "region": "northeast",
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 422


def test_predict_invalid_smoker_value():
    """An unrecognised smoker value should be rejected."""
    payload = {
        "age": 30,
        "sex": "male",
        "bmi": 25.0,
        "children": 0,
        "smoker": "maybe",
        "region": "northeast",
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 422


def test_predict_invalid_region():
    """An unrecognised region should be rejected."""
    payload = {
        "age": 30,
        "sex": "male",
        "bmi": 25.0,
        "children": 0,
        "smoker": "no",
        "region": "mars",
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 422


def test_predict_all_regions():
    """All four valid regions should produce a successful response."""
    base = {"age": 35, "sex": "female", "bmi": 26.0, "children": 1, "smoker": "no"}
    for region in ["northeast", "northwest", "southeast", "southwest"]:
        resp = client.post("/predict", json={**base, "region": region})
        assert resp.status_code == 200, f"Region {region} failed"
        assert resp.json()["predicted_premium"] > 0
