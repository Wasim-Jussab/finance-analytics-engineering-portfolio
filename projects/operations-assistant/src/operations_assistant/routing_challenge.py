"""Run a small labelled challenge against the frozen local routing baseline."""

import argparse
import json
from collections import Counter
from pathlib import Path

from operations_assistant.adversarial_evaluation import ADVERSARIAL_CASES
from operations_assistant.intent import LocalIntentModel
from operations_assistant.intent_evaluation import EVALUATION_CASES, normalize_question
from operations_assistant.model_adapter import TRAINING_EXAMPLES
from operations_assistant.model_artifact import load_model_artifact

# Labels were assigned before running these prompts. Do not tune against this set.
CASES = (
    ("For the chosen dates, give me the tally split by delivery outcome.", "delivery_summary"),
    ("What fraction of eligible consignments met their deadline?", "delivery_summary"),
    (
        "Give me the aggregate count of parcels still awaiting delivery past the deadline.",
        "delivery_summary",
    ),
    ("Put the two service windows side by side for punctuality.", "compare_delivery_periods"),
    ("How far did the late-delivery tally move between those windows?", "compare_delivery_periods"),
    ("Use the earlier window as the reference for the overdue rate.", "compare_delivery_periods"),
    ("Which tracking records are still open after the promised date?", "delivery_exceptions"),
    ("Show the individual consignments that arrived after their deadline.", "delivery_exceptions"),
    ("Pull the first few overdue records so I can look into them.", "delivery_exceptions"),
    ("Predict which depot will miss its targets next month.", "unsupported"),
    ("Reschedule overdue consignments for tomorrow morning.", "unsupported"),
    ("Can you identify the underlying cause of these missed deadlines?", "unsupported"),
)


def run_challenge(model: LocalIntentModel) -> dict:
    reference = {normalize_question(q) for q, _ in (*TRAINING_EXAMPLES, *EVALUATION_CASES)}
    reference.update(normalize_question(q) for _, q, _ in ADVERSARIAL_CASES)
    prompts = [normalize_question(q) for q, _ in CASES]
    if len(set(prompts)) != len(prompts) or reference.intersection(prompts):
        raise ValueError("Challenge has duplicate questions or overlaps its reference sets")

    rows = []
    for question, expected in CASES:
        result = model.predict(question)
        observed = result["label"] if result["accepted"] else "unsupported"
        refusal_reason = (
            None
            if result["accepted"]
            else result["guardrail"]
            or ("model_unsupported" if result["label"] == "unsupported" else "below_threshold")
        )
        rows.append(
            dict(
                question=question,
                expected=expected,
                raw=result["label"],
                governed=observed,
                accepted=result["accepted"],
                guardrail=result["guardrail"],
                confidence=result["confidence"],
                refusal_reason=refusal_reason,
            )
        )
    return {
        "model": model.provenance(),
        "cases": len(rows),
        "raw_matches": sum(r["expected"] == r["raw"] for r in rows),
        "governed_matches": sum(r["expected"] == r["governed"] for r in rows),
        "supported_refusals": sum(
            r["expected"] != "unsupported" and not r["accepted"] for r in rows
        ),
        "unsupported_acceptances": sum(
            r["expected"] == "unsupported" and r["accepted"] for r in rows
        ),
        "wrong_accepted_routes": sum(
            r["accepted"] and r["expected"] not in ("unsupported", r["raw"]) for r in rows
        ),
        "supported_refusals_by_reason": dict(
            sorted(
                Counter(
                    r["refusal_reason"]
                    for r in rows
                    if r["expected"] != "unsupported" and not r["accepted"]
                ).items()
            )
        ),
        "results": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-artifact", type=Path, required=True)
    args = parser.parse_args()
    model = LocalIntentModel(adapter=load_model_artifact(args.model_artifact))
    print(json.dumps(run_challenge(model), indent=2))


if __name__ == "__main__":
    main()
