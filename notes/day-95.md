# Day 95 — explain the shortfall review without requiring JSON

29 November 2026

I added a plain-English brief to the read-only shortfall tool. It uses
the same checked figures as JSON: the amount reviewed, the amount
outside the review and the total increase or decrease. JSON stays the
default so integrations keep the full account-level detail.

The brief does not call movements cash collections or recommend what to
do with an account. If no accounts moved in the selected direction, it
says so instead of presenting a made-up zero denominator. A synthetic
fixture exercises the real CLI entry point for a partial decrease and
an absent direction. All 30 focused cases passed.

Full make verify passed: 673 dbt results and 161 Python tests.
The evidence verifiers passed. The December brief reported £1,354.19
reviewed and £1,399.96 outside the review, adding to £2,754.15.
