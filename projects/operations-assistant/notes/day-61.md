# Day 61 — measure the cost of unfamiliar wording

30 November 2026

I labelled 12 new synthetic questions before running the existing model
artifact, with three cases for each expected route. The raw model matched
7 of 12; the final decisions matched 5 of 12. Six supported questions
were refused and one comparison was accepted as a summary. All three
unsupported questions were refused. The report records each case and
artifact identity; no report was executed and no thresholds were tuned.

This is a same-author challenge, not independent validation. I kept it
outside the release gate so the observed failures remain visible without
confusing this with a regression check. Operations verify passed:
269 tests, fixed and adversarial routing, grounding, question evaluation,
readiness, proposal checks and replay. Local classifier inference ran;
no generative model ran.
