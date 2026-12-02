# How the delivery assistant handles unfamiliar wording

Would the assistant choose the correct read-only report if someone asked
for the same information in different words? I labelled 12 synthetic
questions before running the existing classifier: three each for summary,
comparison, shipment detail and unsupported requests.

From this project's directory, build the local model with
`make model-artifact`, then run:

```bash
python -m operations_assistant.routing_challenge --model-artifact artifacts/local-intent-model
```

The output records the artifact provenance, expected action, raw classifier
label and decision after the refusal rules for every question. A correct
refusal is different from a wrong refusal on a supported question.
The runner checks for normalized duplicates against training examples and
the fixed and adversarial routing sets. This is a small, synthetic,
same-author challenge, not an independent or representative accuracy test.
It checks routing only; it does not run reports, score numerical answers
or act as a release gate.

## What happened

The 30 November run matched 7 of 12 raw labels and 5 of 12 decisions
after applying the refusal rules. Six supported requests were refused,
one comparison request was accepted as a summary, and all three
unsupported requests were refused. For example, “Use the earlier window
as the reference for the overdue rate” was accepted as a summary rather
than a comparison. No shipment report was executed in
this challenge. In particular, a refusal can prevent a wrong report,
but it can also block a valid question. I kept those outcomes separate
and did not change the model or thresholds to fit these cases.

On 1 December I reran the same questions and broke down the six supported
refusals: three hit the domain wording check, two scored below the
confidence threshold, and one was labelled unsupported by the classifier.
The accepted comparison-to-summary error is tracked separately. The
confidence scores are model scores, not calibrated probabilities.
Lowering the threshold would not address the domain wording check or the
classifier's unsupported label. This rerun is diagnostic, not new evidence
of accuracy.

## When the report is already known

The challenge only measures the text router. For a weekly comparison,
select the approved report directly instead of asking the classifier to
infer the report from wording. In the local API explorer, send this to
`POST /api/answers` after starting the [app](../README.md#run-locally):

```json
{
  "name": "compare_delivery_periods",
  "baseline_start": "2026-09-14",
  "baseline_end": "2026-09-21",
  "start": "2026-09-21",
  "end": "2026-09-28",
  "region": "North"
}
```

For North, the synthetic on-time rate rises from 46 of 53 to 47 of 54,
about 0.24 percentage points. Both end dates are exclusive. The answer
uses governed metrics and carries evidence for the selected region and
periods. This is an explicit choice, not automatic recovery from a
misrouted question, and no classifier is called to select the report.
