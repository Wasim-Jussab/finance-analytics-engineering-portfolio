# Delivery Performance Assistant

**How many shipments missed their promise last week, and which ones
need a closer look?**

I built a dashboard and a question tool for that job. In the synthetic week
of 21–27 September 2026, 153 of 218 eligible shipments arrived on time.
Of the other 65, 44 arrived late and 21 were overdue and still open.
Six cancelled shipments are left out of the calculation. You can inspect
the individual exceptions behind the headline rather than taking it on trust.

The local model only helps choose which approved report to run. It doesn’t
calculate the figures, change records, or write free-form answers. I use fixed
reporting rules to calculate the numbers and show the evidence behind the answer.
The assistant can tell you what happened; it cannot tell you why a delivery was late.

## Demonstrable behaviour

- Three approved read-only tools: delivery summary, period comparison and exceptions.
- Evidence-cited answers, bounded exception pages and optional snapshot-ID guards.
- Complete pinned investigations with row caps and offline report verification.
- Canonical report digests with optional independently retained expectations.
- Fingerprinted local model artifacts, fixed routing/adversarial regressions and
  release gates bound to the exact active classifier bytes.
- A [training-overlap audit](docs/evaluation-overlap.md) that limits evaluation claims.
- Optional local decision ledger with standalone integrity checks.

The [investigation handoff review](docs/investigation-handoff-review.md) includes
runnable collection/verification commands, expected results and the trust boundary.
Hashes check integrity, not authenticity, immutable storage or business correctness.

## How the on-time rate is counted

Grain: one row per shipment, assuming one shipment per order. On-time completion
rate is shipments delivered by their promised timestamp divided by all non-cancelled
shipments due in the period. Late deliveries and overdue-open shipments remain in
the denominator; an empty denominator returns null.

Periods use promised date in UTC: inclusive start, exclusive end. The fixed synthetic
snapshot is **28 September 2026 00:00 UTC**, not live operational data.
For the example above, on-time completion is 153 ÷ 218 = 70.18%.

Historical cancellation timing, partial shipments, returns, causal explanations
and production-scale performance are outside scope.

## Run locally

Requires Python 3.11+ and Make. From the repository root:

```bash
cd projects/operations-assistant
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
make verify
make demo
```

Open `http://127.0.0.1:8000`; API documentation is at `/docs`.
`make verify` runs tests, creates/verifies the local classifier artifact, executes
grounding and classifier evaluations, then checks release/runtime readiness.
No cloud account, paid API, employer information or credentials are required.

To see how the headline connects to individual overdue shipments, follow
the [delivery manager walkthrough](docs/delivery-manager-walkthrough.md).
For a weekly comparison, use the [named report example](docs/routing-challenge.md#when-the-report-is-already-known).
The [routing challenge](docs/routing-challenge.md#what-happened) records how the local classifier handled unfamiliar wording.

After verification, run `make proposal-demo` for a
[weekly comparison with traceable evidence](docs/proposal-demo.md).

## Inspect the contracts

- [Metric edge-case review](docs/metric-edge-case-review.md): scope, fixtures and runtime checks.
- [Days 31–35 review](docs/proposal-milestone-review.md): scope, reproduction and limits.
- [Proposal evaluation](docs/proposal-evaluation.md): executed integration check using existing fixtures.
- [Proposal adapter](docs/proposal-adapter.md): executed classifier baseline; no generative model.
- [Proposal authorisation](docs/proposal-authorization.md): existing classifier/policy agreement.
- [Untrusted tool proposals](docs/tool-proposals.md): a validation boundary, not LLM inference.
- [Metric definitions](docs/metric-contract.md) and [exception API review](docs/exception-investigation-review.md)
- [Snapshot guard](docs/snapshot-guard.md), [collector](docs/pinned-investigation.md),
  [offline verifier](docs/offline-investigation-verification.md) and [digest anchor](docs/report-digest-anchor.md)
- [Local model adapter](docs/local-model-adapter.md), [artifact lifecycle](docs/model-artifact.md)
  and [runtime provenance](docs/model-provenance.md)
- [Routing gate](docs/routing-release-gate.md), [question gate](docs/question-release-gate.md)
  and [runtime readiness](docs/runtime-readiness.md)
- [Decision audit](docs/decision-audit.md), [inference review](docs/local-inference-review.md),
  [decision-evidence review](docs/decision-evidence-review.md) and [learning notes](notes/)

The package remains independently installable inside the finance repository.
