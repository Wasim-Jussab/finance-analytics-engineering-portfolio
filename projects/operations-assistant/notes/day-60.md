# Day 60 — follow the weekly number to the shipment list

29 November 2026

I wrote one walkthrough for a delivery manager: ask how the week went,
then inspect five overdue shipments. The important distinction is that
five rows are returned, but 21 shipments are overdue. The headline also
keeps cancellations outside the on-time denominator.

I tested both requests against the generated snapshot through the
question API. The due count reconciles to on-time, late and overdue-open
counts; the exception population matches the summary's overdue count.
The two responses carry separate evidence IDs and the database fingerprint
is unchanged. All seven focused API/evaluation tests passed.

Local classifier inference was used to route the requests. Fixed rules
calculate the figures and render the answers. This is not generative AI
or evidence of classifier accuracy on unseen questions.

Full make verify passed: 268 tests (one existing TestClient warning),
18/18 fixed routing, 27/27 adversarial, 6/6 grounding, 13/13 questions,
18/18 proposals, readiness and replay. The walkthrough locks down one
documented example; it does not change training or thresholds.
