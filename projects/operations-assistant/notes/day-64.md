# Day 64 — test the request in the comparison guide

3 December 2026

I changed the named-report test to read the JSON payload from the
walkthrough rather than maintain a second copy. The test submits the
example to the local API and checks the North region, both weeks'
counts and the percentage-point change. It still fails if prediction
is called, and checks that the database bytes are unchanged.
This keeps the demo reproducible without changing routing behaviour.

The focused API test and full operations gate passed (270 tests,
one TestClient deprecation warning, and evaluation and replay checks).
I separately reran the routing challenge against the verified local
artifact: 5 of 12 final decisions matched, including three correct
refusals. Six supported requests were refused and one accepted request
went to the wrong report. No generative model ran.
