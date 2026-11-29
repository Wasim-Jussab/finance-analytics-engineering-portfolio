import hashlib
from datetime import date
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

from finance_portfolio.shortfall_review import build_review, main


def test_brief_for_partial_review(database, monkeypatch, capsys):
    monkeypatch.setattr(
        "sys.argv",
        [
            "shortfall_review",
            "--database",
            str(database),
            "--snapshot-date",
            "2025-02-28",
            "--direction",
            "Decrease",
            "--limit",
            "1",
            "--format",
            "brief",
        ],
    )
    assert main() == 0
    output = capsys.readouterr().out
    assert "2 accounts contributed to the shortfall decrease" in output
    assert "Reviewed: 1 account, £9.00 (75.00%)." in output
    assert "Outside the review: 1 account, £3.00 (25.00%)." in output
    assert "Total for this direction: £12.00." in output


def test_brief_for_absent_direction(database, monkeypatch, capsys):
    monkeypatch.setattr(
        "sys.argv",
        [
            "shortfall_review",
            "--database",
            str(database),
            "--snapshot-date",
            "2025-03-31",
            "--direction",
            "Decrease",
            "--format",
            "brief",
        ],
    )
    assert main() == 0
    assert "no comparable accounts had a shortfall decrease" in capsys.readouterr().out


@pytest.fixture
def database(tmp_path):
    path = tmp_path / "synthetic.duckdb"
    ranked = Path("models/marts/rpt_loan_shortfall_change_ranked.sql").read_text()
    ranked = ranked.replace("{{ ref('rpt_loan_monthly_shortfall_contribution') }}", "fixture")
    summary = Path("models/marts/agg_loan_shortfall_concentration.sql").read_text()
    summary = summary.replace("{{ ref('rpt_loan_shortfall_change_ranked') }}", "mart.ranked")
    with duckdb.connect(str(path)) as con:
        con.execute("""
            create schema mart;
            create table fixture as select date '2025-02-28' snapshot_date,
                id account_id, true has_previous_month,
                delta::decimal(12,2) scheduled_principal_shortfall_change
            from (values ('A',80),('B',20),('C',-9),('D',-3),('E',0)) t(id,delta);
            insert into fixture values (date '2025-01-31','F',false,null);
            insert into fixture values (date '2025-03-31','G',true,0);
        """)
        con.execute("create view mart.ranked as " + ranked)
        con.execute(
            "create view mart.rpt_loan_shortfall_change_ranked as select * from mart.ranked"
        )
        con.execute("create view mart.agg_loan_shortfall_concentration as " + summary)
    return path


@pytest.mark.parametrize(
    ("direction", "amount", "share", "account"),
    [
        ("Increase", "80.00", 0.8, "A"),
        ("Decrease", "9.00", 0.75, "C"),
    ],
)
def test_bounded_review_keeps_full_denominator_and_database_unchanged(
    database, direction, amount, share, account
):
    before = hashlib.sha256(database.read_bytes()).hexdigest()
    report = build_review(database, date(2025, 2, 28), direction, 1)
    assert report["returned_accounts"] == 1
    assert report["contributing_accounts"] == 2
    assert report["selected_gross_change_amount"] == amount
    assert report["selected_gross_change_share"] == share
    assert report["rows"][0]["account_id"] == account
    assert report["has_more"] is True
    assert hashlib.sha256(database.read_bytes()).hexdigest() == before


@pytest.mark.parametrize("direction", ["Increase", "Decrease"])
@pytest.mark.parametrize("tied", [False, True])
def test_reader_refuses_contiguous_but_incorrectly_ordered_ranks(database, direction, tied):
    with duckdb.connect(str(database)) as con:
        if tied:
            con.execute(
                "update fixture set scheduled_principal_shortfall_change=80 where account_id='B'"
            )
            con.execute(
                "update fixture set scheduled_principal_shortfall_change=-9 where account_id='D'"
            )
        con.execute(
            "create or replace view mart.rpt_loan_shortfall_change_ranked as "
            "select * replace (case when change_direction=? then 3-direction_rank "
            "else direction_rank end as direction_rank) from mart.ranked".replace(
                "?", "'" + direction + "'"
            )
        )
    before = hashlib.sha256(database.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="magnitude and account order"):
        build_review(database, date(2025, 2, 28), direction, 1)
    assert hashlib.sha256(database.read_bytes()).hexdigest() == before


@pytest.mark.parametrize("direction,accounts", [("Increase", ["A", "B"]), ("Decrease", ["C", "D"])])
def test_ties_use_account_order_and_full_page_covers_denominator(database, direction, accounts):
    with duckdb.connect(str(database)) as con:
        con.execute(
            "update fixture set scheduled_principal_shortfall_change=80 where account_id='B'"
        )
        con.execute(
            "update fixture set scheduled_principal_shortfall_change=-9 where account_id='D'"
        )
    report = build_review(database, date(2025, 2, 28), direction, 50)
    assert [row["account_id"] for row in report["rows"]] == accounts
    assert report["selected_gross_change_share"] == 1.0
    assert report["has_more"] is False


def test_absent_direction_is_not_invented_as_zero(database):
    report = build_review(database, date(2025, 3, 31), "Decrease", 5)
    assert report["status"] == "direction_absent"
    assert report["direction_gross_change_amount"] is None
    assert report["selected_gross_change_share"] is None
    assert report["rows"] == []
    assert report["remaining_accounts"] is None
    assert report["remaining_gross_change_amount"] is None
    assert report["remaining_gross_change_share"] is None


@pytest.mark.parametrize("direction,tail", [("Increase", "20.00"), ("Decrease", "3.00")])
@pytest.mark.parametrize("limit", [1, 2, 50])
def test_selected_and_remaining_reconcile_without_truncating_denominator(
    database, direction, tail, limit
):
    before = hashlib.sha256(database.read_bytes()).hexdigest()
    report = build_review(database, date(2025, 2, 28), direction, limit)
    assert report["remaining_accounts"] == (1 if limit == 1 else 0)
    assert report["remaining_gross_change_amount"] == (tail if limit == 1 else "0.00")
    assert Decimal(report["selected_gross_change_amount"]) + Decimal(
        report["remaining_gross_change_amount"]
    ) == Decimal(report["direction_gross_change_amount"])
    assert report["selected_gross_change_share"] + report[
        "remaining_gross_change_share"
    ] == pytest.approx(1)
    assert report["has_more"] == (report["remaining_accounts"] > 0)
    assert hashlib.sha256(database.read_bytes()).hexdigest() == before


@pytest.mark.parametrize("limit", [0, 51, True, 1.5])
def test_invalid_limit_is_refused(database, limit):
    with pytest.raises(ValueError, match="Limit"):
        build_review(database, date(2025, 2, 28), "Increase", limit)


@pytest.mark.parametrize(
    ("snapshot", "message"),
    [
        (date(2025, 1, 31), "Comparison month"),
        (date(2024, 12, 31), "Snapshot date"),
    ],
)
def test_unknown_month_or_comparator_is_refused(database, snapshot, message):
    with pytest.raises(ValueError, match=message):
        build_review(database, snapshot, "Increase")


def test_unapproved_direction_is_refused(database):
    with pytest.raises(ValueError, match="Direction"):
        build_review(database, date(2025, 2, 28), "arbitrary sql")


@pytest.mark.parametrize(
    "mutation",
    [
        "count",
        "gross",
        "missing",
        "duplicate_summary",
        "bad_ranks",
        "duplicate_accounts",
    ],
)
def test_inconsistent_models_are_refused_even_for_a_one_row_cap(database, mutation):
    with duckdb.connect(str(database)) as con:
        con.execute(
            "create table mart.summary_copy as select * from mart.agg_loan_shortfall_concentration"
        )
        con.execute(
            "create or replace view mart.agg_loan_shortfall_concentration "
            "as select * from mart.summary_copy"
        )
        if mutation == "count":
            con.execute("update mart.summary_copy set contributing_account_count=99")
        elif mutation == "gross":
            con.execute("update mart.summary_copy set direction_gross_change_amount=999")
        elif mutation == "missing":
            con.execute("delete from mart.summary_copy")
        elif mutation == "duplicate_summary":
            con.execute("insert into mart.summary_copy select * from mart.summary_copy")
        else:
            field = "3 as direction_rank" if mutation == "bad_ranks" else "'A' as account_id"
            con.execute(
                "create or replace view mart.rpt_loan_shortfall_change_ranked "
                "as select * replace (" + field + ") from mart.ranked"
            )
    before = hashlib.sha256(database.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="reconcile"):
        build_review(database, date(2025, 2, 28), "Increase", 1)
    assert hashlib.sha256(database.read_bytes()).hexdigest() == before
