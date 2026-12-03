"""Run full PaySim analysis with DuckDB; only small aggregate outputs enter Pandas."""
from pathlib import Path
import argparse
import duckdb
import pandas as pd
from config import DEFAULT_INPUT, DEFAULT_OUTPUT, REQUIRED_COLUMNS

def qpath(p: Path) -> str:
    return str(p.resolve()).replace("'", "''")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    if not args.input.exists():
        raise SystemExit(
            f"Input not found: {args.input}\nDownload PaySim and place its CSV in data/raw/."
        )
    args.output.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    src = qpath(args.input)
    # DuckDB scans the CSV; it does not materialize all rows in Pandas.
    con.execute(f"""
        CREATE VIEW transactions AS
        SELECT
            CAST(step AS BIGINT) AS step,
            CAST(type AS VARCHAR) AS type,
            CAST(amount AS DOUBLE) AS amount,
            CAST(nameOrig AS VARCHAR) AS nameOrig,
            CAST(oldbalanceOrg AS DOUBLE) AS oldbalanceOrg,
            CAST(newbalanceOrig AS DOUBLE) AS newbalanceOrig,
            CAST(nameDest AS VARCHAR) AS nameDest,
            CAST(oldbalanceDest AS DOUBLE) AS oldbalanceDest,
            CAST(newbalanceDest AS DOUBLE) AS newbalanceDest,
            CAST(isFraud AS INTEGER) AS isFraud,
            CAST(isFlaggedFraud AS INTEGER) AS isFlaggedFraud
        FROM read_csv_auto('{src}', header=true)
    """)
    columns = set(con.execute("DESCRIBE transactions").df()["column_name"])
    missing = set(REQUIRED_COLUMNS) - columns
    if missing:
        raise SystemExit(f"Missing columns: {sorted(missing)}")

    queries = {
        "kpi_summary.csv": """
            SELECT COUNT(*) AS total_transactions,
                   SUM(amount) AS total_transaction_amount,
                   AVG(amount) AS average_transaction_amount,
                   COUNT(*) FILTER (WHERE isFraud=1) AS fraud_transactions,
                   SUM(amount) FILTER (WHERE isFraud=1) AS fraud_transaction_amount,
                   COUNT(*) FILTER (WHERE isFlaggedFraud=1) AS flagged_transactions,
                   COUNT(*) FILTER (WHERE isFraud=1)::DOUBLE / NULLIF(COUNT(*),0) AS fraud_rate
            FROM transactions
        """,
        "transactions_by_type.csv": """
            SELECT type, COUNT(*) AS transaction_count,
                   SUM(amount) AS transaction_amount,
                   AVG(amount) AS average_amount,
                   COUNT(*) FILTER (WHERE isFraud=1) AS fraud_count
            FROM transactions GROUP BY type ORDER BY transaction_count DESC
        """,
        "hourly_activity.csv": """
            SELECT ((step - 1) % 24) AS hour_of_day,
                   COUNT(*) AS transaction_count,
                   SUM(amount) AS transaction_amount
            FROM transactions GROUP BY 1 ORDER BY 1
        """,
        "fraud_by_type.csv": """
            SELECT type, COUNT(*) AS transaction_count,
                   COUNT(*) FILTER (WHERE isFraud=1) AS fraud_count,
                   COUNT(*) FILTER (WHERE isFraud=1)::DOUBLE / NULLIF(COUNT(*),0) AS fraud_rate,
                   SUM(amount) FILTER (WHERE isFraud=1) AS fraud_amount
            FROM transactions GROUP BY type ORDER BY fraud_count DESC
        """,
        "fraud_by_hour.csv": """
            SELECT ((step - 1) % 24) AS hour_of_day,
                   COUNT(*) AS transaction_count,
                   COUNT(*) FILTER (WHERE isFraud=1) AS fraud_count,
                   COUNT(*) FILTER (WHERE isFraud=1)::DOUBLE / NULLIF(COUNT(*),0) AS fraud_rate
            FROM transactions GROUP BY 1 ORDER BY 1
        """,
        "flag_confusion_matrix.csv": """
            SELECT isFraud AS actual_fraud_label, isFlaggedFraud AS system_flag,
                   COUNT(*) AS transaction_count
            FROM transactions GROUP BY 1,2 ORDER BY 1,2
        """,
        "amount_distribution.csv": """
            SELECT isFraud AS fraud_label, COUNT(*) AS transaction_count,
                   AVG(amount) AS average_amount,
                   MEDIAN(amount) AS median_amount,
                   QUANTILE_CONT(amount, 0.9) AS p90_amount,
                   MAX(amount) AS maximum_amount
            FROM transactions GROUP BY 1 ORDER BY 1
        """,
        "data_quality_summary.csv": """
            SELECT COUNT(*) AS row_count,
                   COUNT(*) FILTER (WHERE amount IS NULL) AS null_amount_count,
                   COUNT(*) FILTER (WHERE type IS NULL) AS null_type_count,
                   COUNT(*) FILTER (WHERE isFraud IS NULL) AS null_fraud_label_count,
                   COUNT(*) FILTER (WHERE amount < 0) AS negative_amount_count,
                   COUNT(*) FILTER (WHERE isFraud NOT IN (0,1)) AS invalid_fraud_label_count,
                   COUNT(*) FILTER (WHERE isFlaggedFraud NOT IN (0,1)) AS invalid_flag_count
            FROM transactions
        """
    }
    for filename, sql in queries.items():
        out = con.execute(sql).df()
        out.to_csv(args.output / filename, index=False)
        print(f"Wrote {filename} ({len(out)} rows)")

    # Exact duplicate count is an expensive full-row operation; report as a separate scan.
    duplicate_count = con.execute("""
        SELECT COUNT(*) FROM (
            SELECT step, type, amount, nameOrig, oldbalanceOrg, newbalanceOrig,
                   nameDest, oldbalanceDest, newbalanceDest, isFraud, isFlaggedFraud,
                   COUNT(*) AS n
            FROM transactions
            GROUP BY ALL HAVING COUNT(*) > 1
        )
    """).fetchone()[0]
    pd.DataFrame([{"duplicate_groups": duplicate_count}]).to_csv(
        args.output / "duplicate_check.csv", index=False
    )
    print(f"Analysis complete. Outputs: {args.output.resolve()}")

if __name__ == "__main__":
    main()
