"""Promotion gate tests: a worse or equal model must never replace the champion. No MLflow server needed."""

import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "promote.py"
spec = importlib.util.spec_from_file_location("promote", SCRIPT)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


def model(f1, name="candidate", p95=3.0):
    return {"model": name, "f1": f1, "p95_latency_ms": p95}


def run_gate(monkeypatch, tmp_path, candidate, champion):
    """Run gate.main() with a fake candidate; return the exit code and the list of promoted models."""
    champion_file = tmp_path / "champion.json"
    if champion:
        champion_file.write_text(json.dumps(champion))
    promoted = []
    monkeypatch.setattr(sys, "argv", ["promote.py", "--champion-file", str(champion_file)])
    monkeypatch.setattr(gate, "best_candidate", lambda batch: candidate)
    monkeypatch.setattr(gate, "promote", promoted.append)
    return gate.main(), promoted


def test_first_model_is_promoted(monkeypatch, tmp_path):
    code, promoted = run_gate(monkeypatch, tmp_path, model(0.50), champion=None)
    assert code == 0
    assert len(promoted) == 1


def test_better_model_is_promoted(monkeypatch, tmp_path):
    code, promoted = run_gate(monkeypatch, tmp_path, model(0.60), model(0.50, "champion"))
    assert code == 0
    assert len(promoted) == 1


@pytest.mark.parametrize("f1", [0.30, 0.50, 0.50 + gate.MIN_GAIN / 2])
def test_model_without_enough_gain_is_blocked(monkeypatch, tmp_path, capsys, f1):
    code, promoted = run_gate(monkeypatch, tmp_path, model(f1), model(0.50, "champion"))
    assert code == 1
    assert promoted == []
    assert "BLOCKED" in capsys.readouterr().out


def fake_run(name, f1, p95):
    return SimpleNamespace(
        info=SimpleNamespace(run_id=name),
        data=SimpleNamespace(
            metrics={"f1": f1, "auc": 0.8, "p95_latency_ms": p95},
            params={"model": name, "data_sha256": "abc"},
            tags={"model_uri": f"models:/{name}"},
        ),
    )


def test_slow_model_loses_even_with_a_better_f1(monkeypatch):
    runs = [fake_run("slow", 0.90, gate.LATENCY_BUDGET_MS + 1), fake_run("fast", 0.50, 3.0)]
    monkeypatch.setattr(gate.mlflow, "search_runs", lambda **kwargs: runs)
    assert gate.best_candidate("batch")["model"] == "fast"


def test_gate_blocks_when_every_model_is_too_slow(monkeypatch):
    runs = [fake_run("slow", 0.90, gate.LATENCY_BUDGET_MS + 1)]
    monkeypatch.setattr(gate.mlflow, "search_runs", lambda **kwargs: runs)
    with pytest.raises(SystemExit, match="BLOCKED"):
        gate.best_candidate("batch")
