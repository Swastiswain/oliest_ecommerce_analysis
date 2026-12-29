"""Checks that the numbers can be trusted.  Run:  python -m pytest -q
Needs the data in data/raw (python scripts/download_data.py)."""
import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from run_analysis import build
import duckdb


@pytest.fixture(scope="module")
def con():
    c = duckdb.connect()            # in memory, so tests never touch your database file
    build(c)
    return c

def one(con, sql):
    return con.execute(sql).fetchall()[0][0]

def test_one_row_per_order(con):
    assert one(con, "SELECT COUNT(*) FROM order_summary") == one(con, "SELECT COUNT(*) FROM orders")

def test_join_did_not_double_revenue(con):
    """Revenue in the summary must equal the raw items total for the same orders."""
    summary = one(con, "SELECT SUM(order_value) FROM order_summary")
    raw = one(con, "SELECT SUM(price + freight_value) FROM order_items")
    assert summary == pytest.approx(raw)

def test_payments_roughly_match_items(con):
    """Payments include vouchers and interest, so allow a small gap."""
    paid = one(con, "SELECT SUM(payment_value) FROM payments p JOIN delivered d USING (order_id)")
    value = one(con, "SELECT SUM(order_value) FROM delivered")
    assert abs(paid - value) / value < 0.02

def test_unique_customers_fewer_than_customer_ids(con):
    assert one(con, "SELECT COUNT(DISTINCT customer_unique_id) FROM customers") < one(con, "SELECT COUNT(*) FROM customers")

def test_window_has_no_partial_months(con):
    months = one(con, "SELECT COUNT(DISTINCT purchase_month) FROM delivered")
    assert months == 20      # Jan 2017 to Aug 2018
