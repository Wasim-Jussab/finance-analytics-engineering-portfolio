# Fixed routing regressions are not an independent holdout

The intent evaluation now compares each question with this repository's
reference training examples after lowercasing, replacing non-ASCII-alphanumeric
characters with spaces and collapsing whitespace. The report records the
per-case overlap flag and total overlapping/non-overlapping counts.

The 22 November 2026 execution found 5 overlapping and 13 non-overlapping
cases, with 18/18 fixed regressions passing. The 13 are not a newly sealed
holdout and must not be presented as independent accuracy evidence.

This check found reused training wording in the suite previously described
as held-out. That description overstated the evidence. A passing score over
these 18 fixed cases is a regression result, not independent generalisation
accuracy. Non-overlap does not prove semantic novelty or absence of tuning.
The audit describes the reference training specification, not arbitrary
third-party adapter training data.

The classifier, training examples, thresholds, expected labels and pass
requirements are unchanged. Existing `held_out_*` JSON fields and the
`require_all_held_out_cases_pass` policy key remain compatibility names;
they mean the fixed routing regression suite. The release output includes
an explicit evaluation-scope caveat and carries the overlap audit forward.

Run `make verify` locally. Inspect `reports/intent-evaluation.json` and
`reports/routing-release.json`. This executes the local classifier. It
does not execute or evaluate an LLM, and the answers remain deterministic.

Release evaluator 1.2.0 now requires this audit. It recomputes each case's
normalized reference-training membership, requires boolean flags and integer
totals, reconciles both cohort counts, checks the normalization contract and
rejects an independent-holdout claim. Even coherently edited flags/totals
must agree with reference membership. Old reports without the audit must be
regenerated; routing policy thresholds and training remain unchanged.
This is validation of supplied local evidence, not authentication of the
dataset's origin or proof that reported predictions were actually executed.

The release CLI regression executes the real command with valid evidence,
a missing audit and coherently altered flags/totals. Invalid evidence must
exit nonzero without publishing a decision at a fresh output path. Only
consume the decision after a successful exit; a failed command does not
delete an older output that already existed. The audit remains relative
to reference training, not an independent holdout or proof of broad accuracy.

The fixed-routing report also retains the model's label, acceptance flag,
guardrail and primary decision reason per case. Diagnostics count raw-label
matches separately from governed-outcome matches, and partition decisions
into accepted, guardrail, model-unsupported or below-threshold cases, in
that precedence. These are descriptive fixed-fixture counts, not calibrated
probabilities, new release criteria or independent accuracy estimates.

Release evaluator 1.3.0 now requires consistent decision diagnostics. It
recomputes match/reason counts from case rows, checks approved raw labels,
boolean acceptance, guardrail shape and the governed outcome/primary reason.
Unknown counters and non-integer counts are refused. Old reports without
diagnostics must be regenerated. Predictions, training and routing thresholds
are unchanged. Acceptance is checked against the supplied decision fields,
not re-derived from rounded confidence; this does not prove model execution,
calibration or dataset provenance, and the fixed suite is still not a holdout.

## Per-question-type diagnostics

Decision diagnostics now include `by_expected_intent`: case counts, raw and
governed label matches, and reason counts for each expected question type.
These partition the same fixed regressions, not newly sampled data. They
show where successful governed outcomes rely on refusals or guardrails.
Release evaluator 1.4.0 recomputes every slice from case rows and refuses
missing, extra or inconsistent slices, including non-integer counts.
Regenerate older evaluation reports. No model or threshold was changed;
these small, reused groups are not independent accuracy estimates.

## Raw and governed confusion counts

`raw_confusion_counts` and `governed_confusion_counts` each contain a full
four-by-four count grid: outer keys are expected labels; inner keys are
predicted labels. Raw uses `model_label`; governed uses the accepted outcome
or `unsupported` after refusal. Zero cells are explicit, not missing data.
Row totals reconcile to per-intent case counts, all cells to total cases,
and diagonals to the corresponding match totals. These are counts, not
normalized rates, and share the fixed regression/overlap limitations above.
Release evaluator 1.5.0 recomputes both grids from rows and rejects missing,
extra or inconsistent cells, including boolean/float counts. Regenerate
older reports. No training examples, labels or routing thresholds changed.
