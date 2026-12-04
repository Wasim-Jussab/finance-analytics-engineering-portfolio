# Day 97 — check which accounts make up the reviewed amount

1 December 2026

I extended the December query to return the selected account IDs
in review order alongside the amounts. Equal-value accounts can
produce identical totals even if the wrong account is picked at
the cutoff. The new test runs the SQL as documented and checks
that the account ID breaks the tie. It also checks that a decrease,
a different comparison month and a non-comparable row stay out.

The rebuilt data matched the review: ACC-000001, ACC-000008 and
ACC-000014 in order, with £1,354.19 reviewed, £1,399.96 outside
the review and £2,754.15 total. Finance verification passed:
673 dbt results and 162 Python tests.
