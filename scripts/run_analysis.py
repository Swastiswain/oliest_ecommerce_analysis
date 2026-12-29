"""Builds the database, runs every SQL file in order, and saves the results.

Run from the project folder:   python scripts/run_analysis.py
Output:  olist.duckdb, results/*.csv (one per query), images/*.png
"""
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
SQL = ROOT / "sql"
RESULTS = ROOT / "results"


def connect(db=ROOT / "olist.duckdb"):
    return duckdb.connect(str(db))


def build(con):
    """Run 00_build_tables.sql with the data folder filled in."""
    missing = [f for f in ["olist_orders_dataset.csv", "olist_customers_dataset.csv"] if not (RAW / f).exists()]
    if missing:
        raise SystemExit(f"Missing {missing} in {RAW}. Run: python scripts/download_data.py")
    sql = (SQL / "00_build_tables.sql").read_text(encoding="utf-8").replace("{raw}", RAW.as_posix())
    con.execute(sql)


def run_queries(con):
    RESULTS.mkdir(exist_ok=True)
    out = {}
    for f in sorted(SQL.glob("*.sql")):
        if f.name.startswith("00_"):
            continue
        df = con.execute(f.read_text(encoding="utf-8")).df()
        name = f.stem[3:]                          # "02_monthly_trend" -> "monthly_trend"
        df.to_csv(RESULTS / f"{name}.csv", index=False)
        out[name] = df
        print(f"\n== {f.name}  ({len(df)} rows)\n{df.head(12).to_string(index=False)}")
    return out


if __name__ == "__main__":
    con = connect()
    build(con)
    results = run_queries(con)
    from make_charts import make_all
    make_all(results)
    print("\nSaved results/ and images/")
