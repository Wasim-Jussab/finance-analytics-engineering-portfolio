# What drove the December loan shortfall increase?

Three accounts explain **£1,354.19 of £2,754.15** in gross increases
between November and December 2025. Eight other accounts explain the
remaining £1,399.96. These are synthetic figures, not cash collections
or evidence of default. Accounts whose shortfalls fell are not netted
against the increases in this review.

From the repository root, after `make verify`, run the
[shortfall review](bounded-shortfall-review.md):

```bash
python -m finance_portfolio.shortfall_review --snapshot-date 2025-12-31 --direction Increase --limit 3 --format brief
```

To check how the report got those numbers, query the underlying
contribution table instead of the ranked output. Its grain is one account
per snapshot. Subtract November's shortfall from December's for each
account with a comparator, keep positive movements, then rank the
increases by amount and account ID. The order matters if amounts tie.
Open `data/finance.duckdb` read-only and run:

```sql
with increases as (
    select account_id,
           scheduled_principal_shortfall_amount
             - previous_scheduled_principal_shortfall_amount as increase
    from mart.rpt_loan_monthly_shortfall_contribution
    where snapshot_date = date '2025-12-31'
      and previous_snapshot_date = date '2025-11-30'
      and has_previous_month
      and scheduled_principal_shortfall_amount
          > previous_scheduled_principal_shortfall_amount
), ranked as (
    select account_id, increase,
           row_number() over (order by increase desc, account_id) as position
    from increases
)
select count(*) as accounts,
       sum(increase) as total_increase,
       sum(increase) filter (where position <= 3) as reviewed_increase,
       sum(increase) filter (where position > 3) as other_increase,
       list(account_id order by position) filter (where position <= 3) as reviewed_accounts,
       list(increase order by position) filter (where position <= 3) as reviewed_amounts
from ranked;
```

Expected: 11 accounts, £2,754.15 total, £1,354.19 reviewed,
£1,399.96 outside the review. The 49.17% share divides the reviewed
amount by the full £2,754.15, not by the amount on the page.
The last two columns pair each selected account with its increase in
review order. Compare each amount, not just the sum: two wrong amounts
can offset each other and still reconcile at the total.
Omit `--format brief` from the review command to compare the IDs in its
JSON output. Matching amounts alone would not catch two equal-value
accounts being swapped at the cutoff.

| Rank | Synthetic account | Increase |
| ---: | --- | ---: |
| 1 | ACC-000001 | £666.70 |
| 2 | ACC-000008 | £358.33 |
| 3 | ACC-000014 | £329.16 |

Those rows sum to £1,354.19. Adding the £1,399.96 from the other
eight accounts gives the £2,754.15 total.

This cross-check uses the same upstream contribution model; it verifies
the report's selection and arithmetic, not the upstream source itself.
