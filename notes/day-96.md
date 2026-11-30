# Day 96 — trace the December review to account movements

30 November 2026

I added a walkthrough that starts with the three reviewed accounts and
rebuilds the positive movements from November and December balances.
I ran the documented query read-only and compared it with the reader:
11 accounts, £2,754.15 total, £1,354.19 reviewed and £1,399.96 outside
the review. Both paths share the upstream contribution model, so this
checks the report arithmetic and selection, not source authenticity.
The finance verification gate passed: 673 dbt results and 161 tests.
