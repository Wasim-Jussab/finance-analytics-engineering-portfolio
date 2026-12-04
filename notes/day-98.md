# Day 98 — check each amount in the December review

2 December 2026

I added the selected movements to the walkthrough query in the
same order as the account IDs. Matching a total and an account list
is not enough if differences can offset each other. The test now
checks the amount at each rank as well as the total, date filters
and tie-break at the cutoff.

The rebuilt review and documented SQL matched: £666.70, £358.33
and £329.16 in rank order, summing to £1,354.19. The full finance
gate passed with 673 dbt results and 162 Python tests.
