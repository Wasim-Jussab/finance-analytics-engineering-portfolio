# Day 99 — record the expected December account rows

3 December 2026

I put the three synthetic accounts and their movements next to the
walkthrough query output. That gives a reviewer a result to compare
without working back from the aggregate. The £1,354.19 selected and
£1,399.96 remaining use the same £2,754.15 gross increase denominator.
I left the calculation and report behaviour unchanged.

I compared the table to both the documented read-only query and the
review output after rebuilding. All three rows matched in order and
the amounts reconciled. The finance gate passed: 673 dbt results
and 162 Python tests.
