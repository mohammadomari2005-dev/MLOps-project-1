"""API hardening tests: bad input is rejected, good input behaves the same every time."""

import os
import subprocess
import sys
from pathlib import Path

import pytest
from prometheus_client import REGISTRY


def post(client, body):
    return client.post("/predict", json=body)


def test_wrong_type_is_rejected(client, customer):
    assert post(client, {**customer, "tenure_months": "five"}).status_code == 422


@pytest.mark.parametrize(
    "field, value",
    [("tenure_months", 121), ("monthly_charges", 0), ("monthly_charges", 1000.01), ("support_calls", 51)],
)
def test_out_of_range_value_is_rejected(client, customer, field, value):
    assert post(client, {**customer, field: value}).status_code == 422


def test_extra_field_is_rejected(client, customer):
    r = post(client, {**customer, "discount": 10})
    assert r.status_code == 422
    assert r.json()["detail"][0]["type"] == "extra_forbidden"


@pytest.mark.parametrize("field", ["tenure_months", "monthly_charges", "contract", "internet_service", "support_calls"])
def test_missing_field_is_rejected(client, customer, field):
    body = {k: v for k, v in customer.items() if k != field}
    assert post(client, body).status_code == 422


def test_unknown_internet_service_is_rejected(client, customer):
    assert post(client, {**customer, "internet_service": "satellite"}).status_code == 422


@pytest.mark.parametrize(
    "changes",
    [
        {"tenure_months": 0, "support_calls": 0, "monthly_charges": 0.01},
        {"tenure_months": 120, "support_calls": 50, "monthly_charges": 1000},
    ],
)
def test_boundary_values_are_accepted(client, customer, changes):
    r = post(client, {**customer, **changes})
    assert r.status_code == 200
    assert 0.0 <= r.json()["churn_probability"] <= 1.0


def test_same_request_gives_same_answer(client, customer):
    assert post(client, customer).json() == post(client, customer).json()


def test_request_counter_goes_up(client, customer):
    labels = {"path": "/predict", "status": "200"}
    before = REGISTRY.get_sample_value("http_requests_total", labels) or 0
    post(client, customer)
    assert REGISTRY.get_sample_value("http_requests_total", labels) == before + 1


def test_startup_fails_without_a_model(tmp_path):
    """An empty MODEL_DIR must stop the service at startup, not at the first request."""
    result = subprocess.run(
        [sys.executable, "-c", "import src.app.main"],
        cwd=Path(__file__).resolve().parents[1],
        env={**os.environ, "MODEL_DIR": str(tmp_path)},
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
    assert "model.joblib" in result.stderr
