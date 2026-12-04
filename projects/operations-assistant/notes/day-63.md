# Day 63 — run a comparison without asking the model to pick it

2 December 2026

The routing challenge showed that a comparison can be refused or
misread as a summary. I documented the existing named-report option
and tested it on the synthetic North region. The comparison uses
46 on-time shipments out of 53 in the earlier week and 47 out of 54
in the later week, a rise of about 0.24 percentage points.

The API test checks both denominators, the region in the evidence and
that the database was not changed. It fails if the route asks the
classifier for a prediction. Selecting the report is a deliberate
user choice, not a change to the classifier or its refusal behaviour.

The full operations gate passed (270 tests, one TestClient deprecation
warning, plus evaluation and replay checks). Those checks ran the local
classifier; the named report itself did not require inference.
