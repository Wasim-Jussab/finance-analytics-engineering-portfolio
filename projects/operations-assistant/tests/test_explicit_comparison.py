from hashlib import sha256

import pytest
from fastapi.testclient import TestClient
from operations_assistant.app import create_app
from operations_assistant.generate import build_snapshot
from operations_assistant.intent import LocalIntentModel


def test_explicit_report_compares_two_weeks_without_free_text_routing(tmp_path, monkeypatch):
    database = tmp_path / "operations.duckdb"
    build_snapshot(database)
    before = sha256(database.read_bytes()).digest()

    def unexpected_prediction(*args):
        pytest.fail("Selecting a named report must not call the classifier")

    monkeypatch.setattr(LocalIntentModel, "predict", unexpected_prediction)
    with TestClient(create_app(database)) as client:
        response = client.post(
            "/api/answers",
            json={
                "name": "compare_delivery_periods",
                "baseline_start": "2026-09-14",
                "baseline_end": "2026-09-21",
                "start": "2026-09-21",
                "end": "2026-09-28",
                "region": "North",
            },
        )
    assert response.status_code == 200
    result = response.json()
    baseline, current = (result["claims"][key] for key in ("baseline", "current"))
    assert (baseline["due"], baseline["on_time"]) == (53, 46)
    assert (current["due"], current["on_time"]) == (54, 47)
    assert result["claims"]["change"]["on_time_rate_change_percentage_points"] == pytest.approx(
        (47 / 54 - 46 / 53) * 100
    )
    assert result["evidence"]["request"]["region"] == "North"
    assert "routing" not in result
    assert sha256(database.read_bytes()).digest() == before
