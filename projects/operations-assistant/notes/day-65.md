# Day 65 — hand off the comparison and routing evidence

4 December 2026

I linked the named comparison and routing challenge from the project
overview. The direct report compares 46 of 53 with 47 of 54 on time
in the North region, a rise of about 0.24 percentage points. The
test uses the request from the guide, bypasses classifier prediction
and checks that the data is unchanged.

A fresh shared install broke API requests before they reached report
logic. FastAPI called the legacy logger signature with OpenTelemetry
1.46; FastAPI 0.164.0 also failed. I constrained OpenTelemetry to the
1.45 series and verified the focused request with FastAPI 0.165.1
and OpenTelemetry 1.45.3. The constraint is a compatibility fix, not
a change to the model or the report.

The local classifier challenge reproduced seven raw label matches and
five correct final decisions across 12 synthetic questions. All three
unsupported requests were refused, six supported requests were refused,
and one comparison was accepted as a summary. This is a diagnostic
sample, not a general accuracy estimate. No generative model ran.

The full operations gate passed in the shared installation after the
constraint: 270 tests, evaluation, readiness and replay checks. One
TestClient deprecation warning remained.
