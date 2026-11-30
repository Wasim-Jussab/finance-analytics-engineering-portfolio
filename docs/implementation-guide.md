# Implementation guide

Detailed model definitions, run evidence and design decisions are kept here so the [project overview](../README.md) stays brief. Evidence describes the documented seed and revision, rather than guaranteeing identical runtime timestamps or future dependency versions.


[![quality-checks](https://github.com/Wasim-Jussab/finance-analytics-engineering-portfolio/actions/workflows/quality-checks.yml/badge.svg)](https://github.com/Wasim-Jussab/finance-analytics-engineering-portfolio/actions/workflows/quality-checks.yml)

A local finance data pipeline built with Python, DuckDB and dbt Core. It generates synthetic customer, loan, subscription and payment data, loads typed raw tables, builds reporting models and checks the outputs through data tests and reconciliation controls.

I am building this project to make my move from data analysis into analytics engineering visible without publishing employer data. The business problems are familiar to me; the dbt structure, automated testing and engineering workflow are the areas I am practising publicly.

## Pipeline

```mermaid
flowchart LR
    R["Local pipeline runner"] --> A["Synthetic finance data"]
    A --> B["Shared CSV column contract"]
    B --> C["Python validation and typed load"]
    C --> J[("DuckDB raw tables + batch audit")]
    J --> I[("Persistent run, source and failure history")]
    J --> H["dbt source freshness"]
    J --> K[("dbt plan and agreement history")]
    H --> D["dbt transformations"]
    D --> E[("Reporting marts")]
    D --> L[("Transformation run audit")]
    L --> M["Run-to-run differences"]
    K --> F["dbt tests and reconciliation"]
    E --> F["dbt tests and reconciliation"]
    L --> F["dbt tests and reconciliation"]
    F --> G["GitHub Actions"]
```

Everything runs locally with no cloud account, credentials or paid service.

The operational path now runs through a small dependency-aware Python runner. It
records stage outcomes locally, stops downstream work after a failed stage and
uses an atomic lock to reject overlapping runs against the same local workflow. It
is not presented as a replacement for a production scheduler.

## Thirty-day checkpoint

The first milestone is complete. It now covers reproducible synthetic data,
contract-checked atomic ingestion, dbt dimensional and historical models,
incremental payment handling, reconciliation, run evidence and CI. The honest
technical assessment—including what this project does not prove—is in the
[30-day review](30-day-review.md).

## Loan reporting milestone

Days 31–35 add a tested path from month-end loan snapshots to scheduled principal,
assumed payment allocation, account position and a monthly product-level portfolio
mart. The [loan reporting review](loan-reporting-review.md) explains both the
evidence and the limits without presenting synthetic schedule measures as lender
arrears.

## What is implemented

| Area | Current implementation |
|---|---|
| Data generation | Deterministic customers, loans, principal-only repayment schedules, subscription plans, agreements and payment attempts using a fixed seed |
| Ingestion | Python validates a shared CSV column contract, loads typed DuckDB tables atomically, fingerprints accepted files and records failures |
| Transformation | dbt materialises reporting models in `mart`, builds month-end loan snapshots, applies an explicit oldest-due-principal-first payment assumption, reports account and monthly product schedule positions, uses a keyed incremental merge for subscription payments, retains reconciled run outcomes and run-to-run changes, keeps observed plan and agreement versions, and combines status changes and source removals without erasing their meaning |
| Data quality | Key, relationship, required-field, accepted-value, chronology, history-window and current-state reconciliation tests |
| Financial control | Loan payments and subscription collections reconcile to source; scheduled loan principal reconciles to original balances; assumed loan allocations reconcile to completed payments and due principal; billed amounts agree with the governed synthetic plan catalogue |
| Documentation | dbt source/model descriptions, architecture notes, data contract and daily decision log |
| Automation | A local dependency-aware runner executes generation, ingestion, freshness and dbt in order, rejects overlapping runs and leaves stage evidence; GitHub Actions runs the same pipeline before the remaining quality checks |

## Reporting models

| Model | Grain | Important logic |
|---|---|---|
| `mart.dim_customer` | One row per customer | Combines customer attributes into a reporting dimension |
| `mart.dim_date` | One row per calendar date | Provides tested calendar, month, quarter and weekend attributes |
| `mart.dim_loan` | One row per loan account | Adds completed-payment count, value and latest completed-payment date |
| `mart.dim_subscription_plan` | One row per product and billing frequency | Holds the current synthetic billing amount used by agreements and payment controls |
| `history.subscription_plan_history` | One row per observed plan version | Closes an old version when dbt detects a change to product, frequency or amount |
| `history.subscription_agreement_history` | One row per observed agreement version | Preserves detected plan, status and cancellation changes without replacing the prior state |
| `mart.fct_subscription_status_change` | One row per observed agreement status transition | Compares consecutive snapshot versions and keeps business-event and observation dates separate |
| `mart.fct_subscription_source_removal` | One row per agreement missing from the current source | Retains the last observed state without labelling source absence as cancellation |
| `mart.fct_subscription_history_event` | One row per observed status change or source removal | Gives downstream reporting one event grain while preserving the distinction between business change and source absence |
| `mart.dim_subscription` | One row per subscription agreement | Adds cancellation date, current status and completed active months |
| `mart.fct_payment` | One row per payment attempt | Retains successful and failed attempts and derives a success flag |
| `mart.fct_loan_monthly_snapshot` | One row per loan account and completed calendar month | Retains monthly and cumulative completed payments plus a clearly labelled remaining-balance calculation |
| `mart.fct_loan_repayment_schedule` | One row per loan account and scheduled instalment | Holds explicit principal due dates and amounts that reconcile to each synthetic loan's original balance |
| `mart.fct_loan_schedule_allocation` | One row per scheduled instalment | Allocates completed payments to due principal oldest first, leaves future instalments untouched and labels the result as an assumption rather than source-system evidence |
| `mart.fct_loan_schedule_position` | One row per loan account and fixed reporting date | Reconciles due, allocated, uncovered and future principal; exposes a clearly labelled days-past-due proxy |
| `mart.agg_loan_portfolio_monthly` | One row per month end and loan product | Reconciles account populations, completed payments and principal schedule measures for BI-ready trend reporting |
| `mart.fct_subscription_payment` | One row per subscription billing attempt | Incrementally merges stable keys, retains source-absent rows as evidence and excludes them from current reporting |
| `audit.audit_subscription_payment_run` | One row per selected dbt invocation | Retains raw, physical, current, absent and collection reconciliation metrics for each payment-fact run |
| `audit.subscription_payment_run_delta` | One row per recorded payment run | Compares the current and preceding run; first-run differences are null because no earlier run exists |
| `mart.agg_subscription_monthly` | One row per eligible month, product and billing frequency | Adds active-agreement context and explicit zeros where an active plan has no billing attempt |
| `mart.agg_subscription_movement_monthly` | One row per month, product and billing frequency | Reconciles opening population, starts, cancellations, net movement and closing population |

Failed payments are deliberately retained. Filtering them out during transformation would make the reporting totals look cleaner while removing useful operational evidence.

## Validation evidence

The current seed-42 run produced:

| Check | Result |
|---|---:|
| Customers | 25 |
| Loans | 25 |
| Scheduled loan instalments | 294 / £68,350.00 principal |
| Synthetic loan terms | 9 six-month / 8 twelve-month / 8 eighteen-month |
| Subscription plans | 4 |
| Subscriptions | 20 |
| Loan payment attempts | 99 |
| Loan month-end snapshot rows | 355 across 25 accounts |
| Calculated remaining balance at 31 December 2025 | £62,325.00 |
| Due / future scheduled instalments at 31 December 2025 | 236 / 58 |
| Scheduled principal due / assumed allocated | £57,712.01 / £6,025.00 |
| Uncovered due principal under the stated assumption | £51,687.01 |
| Account schedule positions | 25 Behind Schedule / £51,687.01 shortfall |
| Loan monthly portfolio rows | 65 across 24 month ends / 3 products |
| December portfolio due-principal coverage | 0.1044 weighted by principal due |
| Subscription billing attempts | 150 |
| Completed subscription collections | 125 / £3,648.00 |
| Subscription monthly aggregate rows | 82 |
| Zero-activity plan months | 28 |
| Agreement-movement rows | 83 |
| Agreement starts / cancellations | 20 / 6 |
| December closing agreements | 14 |
| Calendar dates | 731 |
| Audited source records | 8 |
| Fingerprinted CSV sources | 7 of 7 |
| Successful run/source history rows | 1 / 8 |
| Failed run/failure detail rows | 0 / 0 |
| dbt table models | 16 passed |
| Clean transformation audit rows | 1 reconciled |
| dbt incremental models | 2 passed |
| dbt run-difference views | 1 passed |
| dbt snapshots | 2 passed |
| Clean plan-history versions | 4 current / 0 closed |
| Clean agreement-history versions | 20 current / 0 closed |
| Clean observed status changes | 0 |
| Clean source removals | 0 |
| Clean unified history events | 0 |
| dbt data tests | 339 passed |
| dbt model, snapshot and data-test resources | 360 passed |
| DuckDB checkpoint hook | Passed |
| Total dbt results including hook | 361 passed |
| Raw sources within freshness threshold | 9 of 9 |
| Python tests | 33 passed |
| Ruff | Passed |

Controlled failure checks have detected invalid values, broken chronology, duplicate grains, missing calendar and reporting rows, payment-to-plan disagreement, an incorrect agreement closing balance, a mismatched ingestion count, inconsistent run history and CSV schema drift. A separate temporary-database scenario changed one synthetic plan by £0.01 and produced five plan-history versions: four current and one closed. A second scenario cancelled one active synthetic agreement and produced 21 agreement-history versions—20 current and one closed—plus exactly one Active-to-Cancelled status-change fact row. A third scenario removed one active source row and created one separate removal record while retaining its last observed Active status. The status and removal scenarios also each rebuilt and tested the unified event feed: one `Status Change` event in the first and one `Source Removal` event in the second. The incremental-payment scenario proved unchanged reruns, one late insert, one in-place correction and no duplicate keys. It then removed one completed source row: the fact retained the key once with an absence timestamp, current monthly metrics excluded it, and restoring the source row reversed the flag without duplication. The same six builds appended six distinct transformation-audit rows, each reconciling the raw snapshot to physical, current and collected fact metrics. Missing-file and renamed-column tests also prove that an incomplete replacement leaves the preceding valid batch in place and records a sanitised failure separately.

Loan controls have also caught a £0.01 schedule imbalance and a £0.01 allocation
mismatch. Changing one account summary by £0.01 also produced exactly one position
reconciliation failure. A separate excess-payment scenario allocated only the
£1,566.60 due on the selected account, left £98,433.40 unallocated and assigned
nothing to its future instalments. A second covered-account scenario moved one loan
to `On Schedule`, reduced its shortfall and days proxy to zero, retained £96,075.00
as unallocated cash and passed all 28 position-focused tests.

The monthly loan aggregate also reconciles independently to account-month detail.
Changing one December product shortfall by £0.01 produced exactly one expected
failure. Its 0.1044 December coverage ratio is calculated from portfolio totals,
not by averaging account ratios with different amounts due.

For the same six runs, the comparison view shows zero movement on unchanged reruns, increased collections after a correction, a retained absent key when a payment leaves the source, and the reverse movement when it returns. These are net totals, not explanations of individual payment events.

The full evidence and remaining limitations are recorded in [docs/validation.md](validation.md). The operating sequence and failure response are in the [historical modelling runbook](history-runbook.md).

## Run locally

Requirements: Python 3.11 or later.

```bash
git clone https://github.com/Wasim-Jussab/finance-analytics-engineering-portfolio.git
cd finance-analytics-engineering-portfolio
python -m pip install -e ".[dev]"
make pipeline
make check
make verify
```

`make pipeline` writes an ignored run record to
`reports/latest-pipeline-run.json`. It includes stage timestamps, return codes and
blocked downstream stages without publishing local runtime artefacts.

It also owns `reports/pipeline.lock` for the duration of the run. A second
invocation exits before generation or DuckDB access and leaves the previous run
report unchanged. A lock left behind by an interrupted process requires inspection
rather than being deleted automatically.

Useful individual commands:

```bash
make generate
make load
make dbt-debug
make dbt-freshness
make dbt-build
make snapshot-history-check
make subscription-history-check
make subscription-removal-check
make incremental-payment-check
make dbt-docs
```

`make verify` is the merge gate used by GitHub Actions. It generates and loads a
fresh dataset, checks source freshness, builds every dbt resource, runs all four
controlled change scenarios, executes Python tests and linting, and generates the
dbt catalogue.

Generated CSVs, DuckDB files, dbt output and logs are excluded from Git.

## Design decisions

- **Synthetic data only:** no employer records, customer identifiers or confidential business rules are used.
- **Explicit grain:** customer, loan and payment models have documented keys and relationship tests.
- **Fixed reporting date:** loan age uses a supplied as-of date rather than the machine clock.
- **Calculated balance is labelled honestly:** the monthly loan snapshot subtracts completed payments from original balance and floors the result at zero. It remains separate from the schedule-allocation fact and is not presented as a contractual statement balance because the source has no interest allocation, fees or adjustments.
- **Schedule assumptions are visible:** each synthetic loan has a stated 6-, 12- or 18-month term and monthly principal instalments. The final instalment absorbs penny rounding so the schedule reconciles exactly to original balance. Interest, fees and arrears are not inferred.
- **Allocation is an explicit assumption:** completed payments are applied to due principal from the oldest instalment forward as at the fixed reporting date. Allocation is capped at due principal, so excess payment is not pushed into future instalments. This is a modelling exercise, not evidence of a lender's contractual allocation method.
- **Schedule position is not source delinquency:** the account summary rolls up the tested allocation and labels uncovered principal, oldest uncovered due date and a days-past-due proxy. `Behind Schedule` describes only the synthetic principal schedule; it is kept separate from the loan's source status.
- **Portfolio ratios retain their denominator:** monthly due-principal coverage divides total assumed allocation by total principal due. It does not average account-level percentages, which would give small and large balances equal weight.
- **Historical populations are not invented:** monthly loan rows represent accounts originated by each month end. Current source status is not back-cast into a historical active-account population.
- **Decimal money types:** monetary fields are loaded as controlled decimal values.
- **Raw and mart separation:** source data is kept separate from reporting transformations.
- **Reconciliation before presentation:** completed-payment values are compared at raw, fact and account-summary level.
- **Separate agreement and event grains:** subscription attributes remain in the dimension while billing attempts have their own fact table.
- **Governed synthetic pricing:** agreements reference a four-row plan catalogue, and every billed amount is tested against it. The values were invented for this project and do not represent an employer's pricing.
- **Observed plan history:** a dbt check snapshot versions plan-definition changes. Ingestion fields are excluded from change detection so an unchanged reload does not create false history.
- **Event time is separate from observation time:** agreement snapshots retain detected status changes, while `cancellation_date` remains the synthetic business event date. dbt validity timestamps only show when the pipeline saw a version.
- **No manufactured baseline history:** the clean status-change fact is empty because an initial snapshot is a state, not a transition. A row appears only after two observed versions have different statuses.
- **Source absence is not cancellation:** an invalidated snapshot version is reported separately from a business status transition. A missing extract row does not prove that an agreement was cancelled.
- **One event grain, explicit meanings:** status changes and source removals can share a reporting feed, but `event_type`, status fields and business-event dates keep their semantics distinct.
- **Incremental by stable business key:** subscription payment attempts merge on `subscription_payment_id`, so late keys are inserted and corrected source rows update in place without duplicating an attempt.
- **Source absence is retained, not guessed:** a payment missing from the latest snapshot remains in the fact with an observation timestamp, but current collection reporting excludes it. Reappearance restores the current flag. Absence is not labelled as a business deletion.
- **Run outcomes are retained:** each selected payment-fact invocation appends its raw, physical, current, absent and collection counts under the dbt invocation ID, so a stable rerun and a changed run leave separate evidence.
- **Differences are not explanations:** a view compares consecutive audited populations and collection totals. A zero net difference does not prove that no individual row changed.
- **Outcome audit is not row-level lineage:** the run record proves the resulting populations and totals reconcile; it does not claim to identify every inserted or updated key.
- **No false performance claim:** the current raw load is still full refresh, so the incremental fact reads the complete small source. This step proves safe merge and rerun behaviour, not reduced source scanning.
- **Collections are not revenue:** a completed synthetic billing attempt supports a cash-collected measure, but revenue recognition remains out of scope.
- **Aggregate grain is explicit:** monthly performance is grouped by billing month, product and billing frequency, with a compound-grain test.
- **Collection rate is attempt-based:** completed attempts are divided by all attempts; this is not an amount-weighted recovery rate.
- **Calendar range is controlled:** the date dimension starts from a dbt variable and ends at the fixed reporting date, with bounds and continuity tests.
- **Zeros have a defined population:** the monthly mart includes a plan only when at least one related agreement overlaps that month; it does not cross join every plan to every date.
- **Movement balances roll forward:** each month's closing agreement count reconciles to opening population plus starts less cancellations, and becomes the next month's opening count.
- **Freshness uses ingestion time:** every raw row receives the timestamp of the batch that loaded it; source event dates are not misused as arrival metadata.
- **One auditable load batch:** every raw table shares one generated `load_id`, while the audit table records each expected source, row count, status and timestamp.
- **Atomic replacement:** raw loading, the retained SQL comparison models and ingestion validation run in one transaction; a missing source rolls the whole attempt back.
- **Successful history is retained:** committed runs and their source records append to a separate `audit` schema instead of disappearing with the next full refresh.
- **Files are fingerprinted:** each CSV records its byte size and SHA-256 digest, allowing identical and changed inputs to be distinguished without storing a second copy.
- **Failure logging is separate from data replacement:** a rejected load rolls back the raw-table transaction first, then writes a small failure record in its own control transaction so a bad batch cannot become current data.
- **Failure details are limited:** the audit stores the exception type and a sanitised message; missing-file errors retain the filename but not the local filesystem path.
- **One executable source contract:** generation and ingestion share the expected CSV columns and DuckDB types, preventing two separate definitions from drifting unnoticed.
- **Header order is not a contract:** missing, unexpected and duplicate column names fail the load, but harmless column reordering is accepted because ingestion maps values by name.
- **Local recovery is constrained:** a DuckDB-only end-of-run hook requests a forced checkpoint. If the known duplicate-schema WAL replay error still occurs, controlled scenarios copy the checkpointed database without deleting the recovery file; unrelated catalogue errors still fail.
- **One merge gate:** local verification and GitHub Actions use the same `make verify` entry point, reducing the chance that CI and the documented workflow silently diverge.

## Known gaps

This is a working project, not a finished platform.

- Only the subscription-payment fact is incremental. The other marts rebuild as tables, and the full-refresh raw source means the merge still considers every payment row.
- Payment absence is observed from complete source snapshots. Without an upstream deletion event or reason code, the model cannot distinguish a genuine deletion from an omitted extract row.
- Subscription refunds, retries, plan changes and revenue-recognition rules are not modelled.
- Plan history starts when dbt first observes a change; the source still has no contractual business-effective date, so earlier pricing cannot be reconstructed.
- The agreement data has no pause, reactivation or status-history events; the movement mart uses only start and cancellation dates.
- The calendar start date is configuration rather than source-system metadata.
- `loaded_at` records the local DuckDB load, not the extraction time of an upstream production system.
- The audit currently treats an empty source as invalid and has no upstream extract ID.
- Failed attempts retain only run-level error metadata; they do not have source-level fingerprints because the batch was not accepted.
- The audit history and analytical data share one local DuckDB file, so the control record is evidence for this workflow rather than an immutable external log.
- The transformation-run audit is written only when its downstream model is selected. It has no independent alerting, external control store or protection from someone with write access to the local database.
- The source contract checks column presence but is not versioned and does not yet define nullable fields or source-specific empty-file policies.
- The dataset is intentionally small and has not been performance-tested.
- The repayment schedule, allocation and account position are principal-only synthetic constructs. The proxy does not represent interest, fees, grace periods, rescheduling, reversals or a real lender's accounting order, so the project does not claim lender-grade arrears, contractual days past due or accounting balances.
- The monthly loan aggregate cannot reconstruct historical active or closed populations because the loan source has no status-event history.
- The cloud architecture is documented as a possible production mapping, not presented as a deployed AWS system.

## Repository map

```text
config/                 Local dbt profile with no credentials
docs/                   Architecture, data contract, workflow and validation evidence
models/                 dbt sources and reporting models
snapshots/              dbt SCD Type 2 history definitions
notes/                  Daily learning and decision log
src/finance_portfolio/  Python generation and loading code
sql/duckdb/             Earlier SQL implementation retained for comparison
tests/                   Python and dbt data tests
.github/workflows/       Automated quality checks
```

## Project notes

The daily notes record what changed, what failed and what remains unresolved. They are intentionally more candid than the main README.

- [Day 1: foundation and initial data contract](../notes/day-01.md)
- [Day 2: deterministic synthetic data](../notes/day-02.md)
- [Day 3: first reporting layer](../notes/day-03.md)
- [Day 4: DuckDB ingestion and SQL marts](../notes/day-04.md)
- [Day 5: first dbt models](../notes/day-05.md)
- [Day 6: end-to-end dbt run](../notes/day-06.md)
- [Day 7: stronger data-quality checks](../notes/day-07.md)
- [Day 8: public milestone review](../notes/day-08.md)
- [Day 9: subscription modelling without invented revenue](../notes/day-09.md)
- [Day 10: subscription billing events and controls](../notes/day-10.md)
- [Day 11: monthly subscription performance](../notes/day-11.md)
- [Day 12: tested date dimension](../notes/day-12.md)
- [Day 13: governed subscription plans](../notes/day-13.md)
- [Day 14: zero-activity monthly reporting](../notes/day-14.md)
- [Day 15: monthly agreement movement](../notes/day-15.md)
- [Day 16: source freshness from ingestion metadata](../notes/day-16.md)
- [Day 17: atomic and auditable batch loading](../notes/day-17.md)
- [Day 18: persistent run history and source fingerprints](../notes/day-18.md)
- [Day 19: retaining failed ingestion attempts](../notes/day-19.md)
- [Day 20: enforcing the CSV column contract](../notes/day-20.md)
- [Day 21: observed subscription plan history](../notes/day-21.md)
- [Day 22: agreement status history and event time](../notes/day-22.md)
- [Day 23: deriving observed status changes](../notes/day-23.md)
- [Day 24: separating source removal from cancellation](../notes/day-24.md)
- [Day 25: one event feed without flattening the meaning](../notes/day-25.md)
- [Day 26: incremental payment merges and safe reruns](../notes/day-26.md)
- [Day 27: retaining source-absent payments safely](../notes/day-27.md)
- [Day 28: retaining evidence for each incremental run](../notes/day-28.md)
- [Day 29: comparing consecutive payment runs](../notes/day-29.md)
- [Day 30: closing the first milestone](../notes/day-30.md)
- [Day 31: first month-end loan snapshot](../notes/day-31.md)
- [Day 32: explicit loan repayment schedule](../notes/day-32.md)
- [Day 33: explicit payment-to-schedule allocation](../notes/day-33.md)
- [Day 34: account-level schedule position](../notes/day-34.md)
- [Day 35: monthly loan portfolio reporting](../notes/day-35.md)
- [Day 36: explicit local pipeline orchestration](../notes/day-36.md)
- [Day 37: preventing overlapping pipeline runs](../notes/day-37.md)

This repository demonstrates how I structure and validate analytics-engineering work. My production experience with Redshift, AWS Glue/Python, Power BI, regulatory reporting and financial reconciliations is described separately in my professional profile.

## Current assignment observation

The [assignment/action contract](current-assignment-action.md) documents the
account-grain observation report, timestamp boundaries and limitations added on Day 63.

## Portfolio principal coverage by month end

`fct_loan_monthly_schedule_position` is the account/month explanation layer
behind the product and portfolio summaries. It exposes due principal,
assumed allocation, shortfall, future principal and unallocated payments.
The product aggregate now reads this fact rather than repeating the logic.
Filter to one snapshot before drilling into accounts; summing dates double
counts positions. The independent product reconciliation still rebuilds
expected amounts from snapshots and schedules.

`rpt_loan_monthly_shortfall_contribution` includes the union of current
and prior-calendar-month accounts. Contributions sum to portfolio shortfall
change, including prior-only accounts rather than losing them in an inner
join. Entered/Exited are observed membership labels, not business events.
When the comparator month is missing, prior amounts and changes stay null.

`agg_loan_shortfall_by_membership` summarizes observed membership states.
Its account count includes prior-only accounts, not just current loans.
Gross increase and decrease are positive magnitudes whose difference is
net shortfall change; they remain null without a comparator. Sparse states
remain absent rather than being invented as zero-population observations.
This is descriptive position movement, not a default or recovery metric.

Increasing, decreasing and unchanged account counts classify the sign of
each account's shortfall change. Together they equal the contribution
population when a comparator exists; all three are null without one.
An unchanged shortfall is not evidence of payment or an unchanged balance.

`rpt_loan_shortfall_change_ranked` retains every contribution account and
ranks increases and decreases separately within each month by absolute
change descending, account ID ascending for ties. Zero and unknown changes
have null ranks. Filtering a direction to rank <= N produces an ordinal
top-N review, not a peer-tied rank or collections treatment recommendation.
Use one snapshot date; amounts remain position changes, not cash flows.

The ranked report's cumulative gross share divides the magnitude through
the current rank by the full month's gross magnitude in that direction.
Increase and decrease denominators are separate, never netted together.
Shares are unrounded fractions (1 means 100%); zero/unknown changes stay
null. The full-direction denominator is retained when selecting top N.

`agg_loan_shortfall_concentration` returns the minimum ordinal account count
covering at least 80% of a month's gross increase or gross decrease.
The 80% threshold is a fixed descriptive review choice, not a business
treatment rule. Exact threshold equality qualifies; ties follow account-ID
order. Missing directions stay absent. Do not sum cumulative shares.

The summary retains the actual covered gross amount/share at the crossing
and the predecessor share. The crossing may exceed 80%; it is not rounded
down to the threshold. A null predecessor means the first account qualifies,
not that a prior account had zero movement. Amounts remain gross magnitudes.

The [bounded CLI review](bounded-shortfall-review.md) exposes these ranked
contributions through read-only parameterized queries, with explicit date,
direction and row cap. It preserves full-direction denominators and
distinguishes absent directions from unavailable comparisons.

`agg_loan_portfolio_total_monthly` rolls up the reconciled product-month
positions. Filter to one `snapshot_date` to answer portfolio coverage, or
show one value per date as a trend. Do not sum positions across dates. The
ratio uses total assumed allocated completed payments divided by total
scheduled principal due, rounded to four decimals; zero due returns null.
The numerator, denominator, shortfall and account count are available for
reconciliation. It is a principal-only proxy, not contractual arrears.
See the [Day 76 learning note](../notes/day-76.md).

`rpt_loan_portfolio_monthly_change` compares each position to the immediately
preceding calendar month end. The current amounts and comparator date stay
visible; absent comparators produce null changes. Changes in population,
scheduled due and payment allocation all affect these differences. They
must not be labelled monthly cash collections or risk improvement.

The report also shows current and previous coverage and the percentage-point
change, computed from unrounded allocation/due ratios before final rounding.
The change remains null when either denominator is zero or the prior month
is missing. It is a weighted portfolio ratio, not an average of product
rates, and changing cohorts still limit its interpretation.

The two coverage bridge fields use a fixed sequence: first change allocation
at prior due, then change due at current allocation. With allocation A and due D:
`100 * (A_current - A_prior) / D_prior`, followed by
`100 * A_current * (1/D_current - 1/D_prior)`.
They sum to the percentage-point change within six-decimal rounding.
Both remain null without two positive denominators. Reversing the sequence
changes the components, so this is an order-dependent arithmetic explanation,
not a causal attribution, collection-flow decomposition or credit-risk model.

## December shortfall walkthrough

The [December walkthrough](december-shortfall-walkthrough.md) checks the
review totals directly against comparable account movements.
