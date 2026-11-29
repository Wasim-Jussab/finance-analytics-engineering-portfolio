# Day 94 — make the unreviewed remainder visible

28 November 2026

I added remaining account count, gross amount and share to the bounded
reader. The remainder is the contributing direction outside the returned
prefix, not the entire loan book. Amounts use Decimal subtraction from the
reconciled full gross; shares use that same denominator. A complete page
has zero remainder, whereas an absent direction keeps the fields null.

Six new cases cover both directions with partial, exact and oversized caps,
checking amount/count reconciliation, share rounding tolerance and unchanged
database fingerprints. All 28 focused cases passed, with Ruff and diff checks.
This adds explanatory fields without changing the selected rows, ranking,
row cap or data. Floating shares are presentation fractions, not exact
accounting amounts; downstream sums should allow floating-point rounding.

Full `make verify` passed: 673 dbt results, 159 Python tests, freshness,
history/incremental and degraded-path scenarios, Ruff and docs. Additional
health/evidence verifiers passed and the pipeline lock was removed. The
executed December CLI selected three accounts and 1,354.19; eight accounts
and 1,399.96 remained, reconciling to full gross 2,754.15. No model is used.
