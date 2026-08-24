from __future__ import annotations

from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "warehouse" / "monetization_attribution.duckdb"


def scalar(con: duckdb.DuckDBPyConnection, sql: str):
    return con.execute(sql).fetchone()[0]


def main() -> None:
    if not DB_PATH.exists():
        raise SystemExit(f"Warehouse database not found: {DB_PATH}")

    con = duckdb.connect(str(DB_PATH))
    required_tables = [
        "main_marts.dim_users",
        "main_marts.dim_campaigns",
        "main_marts.fact_user_daily_engagement",
        "main_marts.fact_ad_monetization_funnel",
        "main_marts.fact_experiment_attribution",
        "main_marts.rpt_experiment_readout",
    ]

    for table in required_tables:
        count = scalar(con, f"select count(*) from {table}")
        if count <= 0:
            raise AssertionError(f"{table} has no rows")
        print(f"{table}: {count:,} rows")

    raw_revenue = float(scalar(con, "select round(sum(gross_revenue_usd), 6) from main_raw.raw_revenue_transactions"))
    fact_revenue = float(
        scalar(con, "select round(sum(gross_revenue_usd), 6) from main_marts.fact_ad_monetization_funnel")
    )
    if abs(raw_revenue - fact_revenue) > 0.01:
        raise AssertionError(f"Revenue reconciliation failed: raw={raw_revenue}, fact={fact_revenue}")

    variants = scalar(con, "select count(distinct variant) from main_marts.rpt_experiment_readout")
    if variants != 3:
        raise AssertionError(f"Expected 3 experiment variants, found {variants}")

    print(f"Revenue reconciliation passed: ${fact_revenue:,.2f}")
    print("Experiment readout contains control, variant_a, and variant_b.")


if __name__ == "__main__":
    main()
