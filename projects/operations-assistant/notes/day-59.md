# Day 59 — show which labels get confused

28 November 2026

Per-intent match counts did not show the wrong labels. I added separate raw
and governed confusion-count grids. Rows are expected labels, columns are
predictions, and zero cells are explicit for all four approved labels.
Totals and diagonals reconcile to the case and match counts. Release
evaluator 1.5.0 recomputes both grids; missing/extra keys, altered cells
and bool/float counters are refused. Old reports need regeneration.

I kept counts rather than normalized rates: these reused groups are small
fixed regressions, not independent accuracy or calibration evidence.
Training and routing thresholds are unchanged. Controlled cases distinguish
wrong raw labels from refusals; executed case tests reconcile every cell.
All 26 focused diagnostic/CLI cases passed, plus Ruff and diff checks.
This diagnostic calculation is deterministic, not another model.

Full `make verify` passed: 267 tests, 18/18 fixed routing, 27/27 adversarial,
6/6 grounding, 13/13 questions, runtime readiness, 18/18 proposal cases and
replay. The executed release demo approved actual reports and refused an
altered raw confusion cell while existing match totals stayed unchanged.
Actual classifier inference ran: of five unsupported questions, two raw
labels were summary, one comparison and two unsupported; governed outcomes
were five refusals. No generative model ran. The existing TestClient warning
remains non-failing; release checks, metrics and answer text are deterministic.
