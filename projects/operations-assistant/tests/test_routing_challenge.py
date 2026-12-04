from operations_assistant.intent import LocalIntentModel
from operations_assistant.routing_challenge import run_challenge


def test_routing_challenge_preserves_each_case_and_reconciles_counts():
    report = run_challenge(LocalIntentModel())
    rows = report["results"]
    assert len(rows) == report["cases"] == 12
    assert all(
        sum(row["expected"] == label for row in rows) == 3
        for label in (
            "delivery_summary",
            "compare_delivery_periods",
            "delivery_exceptions",
            "unsupported",
        )
    )
    assert report["raw_matches"] == sum(r["raw"] == r["expected"] for r in rows)
    assert report["governed_matches"] == sum(r["governed"] == r["expected"] for r in rows)
    assert sum(report["supported_refusals_by_reason"].values()) == report["supported_refusals"]
    assert all((r["refusal_reason"] is None) == r["accepted"] for r in rows)
    assert report["wrong_accepted_routes"] == sum(
        r["accepted"] and r["expected"] not in ("unsupported", r["raw"]) for r in rows
    )
    assert all(r["governed"] == (r["raw"] if r["accepted"] else "unsupported") for r in rows)
    assert report["supported_refusals"] == sum(
        not r["accepted"] and r["expected"] != "unsupported" for r in rows
    )
    assert report["unsupported_acceptances"] == sum(
        r["accepted"] and r["expected"] == "unsupported" for r in rows
    )
