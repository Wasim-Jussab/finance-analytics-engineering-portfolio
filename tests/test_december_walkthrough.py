from decimal import Decimal
from pathlib import Path

import duckdb


def test_walkthrough_compares_the_named_months_and_breaks_cutoff_ties():
    doc = Path("docs/december-shortfall-walkthrough.md").read_text()
    sql = doc.split("```sql\n", 1)[1].split("```", 1)[0]
    with duckdb.connect() as con:
        con.execute("create schema mart")
        con.execute("""
            create table mart.rpt_loan_monthly_shortfall_contribution as
            select account_id, date '2025-12-31' as snapshot_date,
                   cast(prior as date) as previous_snapshot_date, comparable as has_previous_month,
                   current_amount::decimal(12,2) as scheduled_principal_shortfall_amount,
                   10::decimal(12,2) as previous_scheduled_principal_shortfall_amount
            from (values ('A','2025-11-30',true,40), ('B','2025-11-30',true,30),
                         ('D','2025-11-30',true,20), ('C','2025-11-30',true,20),
                         ('E','2025-11-30',true,8), ('X','2025-10-31',true,999),
                         ('Y',null,false,999)) t(account_id,prior,comparable,current_amount)
        """)
        row = con.execute(sql).fetchone()
    assert row == (
        4,
        Decimal("70"),
        Decimal("60"),
        Decimal("10"),
        ["A", "B", "C"],
        [Decimal("30"), Decimal("20"), Decimal("10")],
    )
