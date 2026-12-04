# Finance Analytics Engineering Portfolio

[![quality-checks](https://github.com/Wasim-Jussab/finance-analytics-engineering-portfolio/actions/workflows/quality-checks.yml/badge.svg?branch=main)](https://github.com/Wasim-Jussab/finance-analytics-engineering-portfolio/actions/workflows/quality-checks.yml)

Two projects, one goal: show where a business number came from and what it does—and doesn’t—tell you. Both use synthetic data.

- [Finance reporting](#example-output): How much cash came in, and how do payments compare with the loan schedule? I built a monthly reporting process that checks its totals against the underlying records. The example below shows £3,648 in subscription cash collections.
- [Delivery performance assistant](projects/operations-assistant/README.md): How many shipments missed their promise, and which ones should I investigate? I built a dashboard and question tool that let you trace an answer back to the shipment records. In the sample week, 153 of 218 eligible shipments were on time.

Finance shows how I build and check reporting people can rely on. Operations shows how I let people ask questions of that kind of reporting without letting a model invent the numbers.

## Engineering behind the reports

Python generates fixed-seed CSVs, validates their column contracts and loads typed DuckDB tables in one transaction. dbt builds dimensions, facts and monthly reporting marts; GitHub Actions runs the same `make verify` gate used locally.

The implementation includes:

- Successful and failed ingestion history, batch IDs and file fingerprints.
- SCD Type 2 snapshots, distinguishing observed status changes from source disappearance.
- Keyed incremental payment merges handling late arrivals, corrections, absence and restoration.
- Grain, relationship, chronology, freshness and financial reconciliation checks.
- Read-only [consumer checks](docs/reader-controls-review.md) separate build success from reader availability.
- A fail-fast runner with locking, verified [health decisions](docs/pipeline-health.md), degraded-path testing and policy-gated portable [evidence bundles](docs/evidence-pack.md).

## Example output

The fixed seed produces 25 loan accounts and 20 subscription agreements. At the reporting date of **31 December 2025**:

| Reporting output | Reconciled result |
|---|---:|
| Completed subscription collections | £3,648 from 150 billing attempts |
| Closing subscription agreements | 14 |
| Loan month-end snapshots | 355 account-month rows |
| Completed loan payments | £6,025 |

Reproduce the [December shortfall review](docs/december-shortfall-walkthrough.md) or see the [validation record](docs/validation.md).

## Run locally

Requires Python 3.11+, Git and Make. The commands below use a POSIX shell; on Windows, use WSL.

```bash
git clone https://github.com/Wasim-Jussab/finance-analytics-engineering-portfolio.git
cd finance-analytics-engineering-portfolio
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
make verify
```

Verification generates the data, loads the database, checks source freshness, builds and tests dbt resources, exercises historical and incremental scenarios, runs Python checks and generates dbt documentation. No cloud account or paid service is needed.

## Assumptions and limits

Collections are cash received, not recognised revenue. Loan schedules are synthetic and principal-only; oldest-due-first allocation is an explicit assumption, not contractual arrears evidence. The dataset is deliberately small, and the full-source incremental merge does not demonstrate a performance improvement at scale.

## Read further

- [Operations project](projects/operations-assistant/README.md)
- [Portfolio coverage review](docs/portfolio-coverage-review.md)
- [Shortfall concentration review](docs/shortfall-concentration-review.md)
- [Local pipeline runbook](docs/local-pipeline-runbook.md)
- [Pipeline health summary](docs/pipeline-health.md)
- [Implementation guide and model catalogue](docs/implementation-guide.md)
- [Architecture](docs/architecture.md) · [Data contract](docs/data-contract.md) · [dbt workflow](docs/dbt-workflow.md)
- [Loan reporting review](docs/loan-reporting-review.md) · [Credit-risk proxy](docs/credit-risk-proxy.md)
- [Learning notes](notes/) · [Working plan](docs/roadmap.md)
