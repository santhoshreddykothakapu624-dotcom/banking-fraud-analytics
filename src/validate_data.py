"""Lightweight file and schema checks; does not load the entire CSV into Pandas."""
import sys
from pathlib import Path
import duckdb
from config import DEFAULT_INPUT, REQUIRED_COLUMNS

path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_INPUT
if not path.exists():
    raise SystemExit(
        f"Dataset not found: {path}\n"
        "Download PaySim from https://www.kaggle.com/datasets/ealaxi/paysim1 "
        "and place the CSV in data/raw/."
    )

con = duckdb.connect()
escaped = str(path).replace("'", "''")
print("Inspecting CSV schema...")
schema = con.execute(
    f"DESCRIBE SELECT * FROM read_csv_auto('{escaped}', header=true)"
).df()
found = set(schema["column_name"].tolist())
missing = [c for c in REQUIRED_COLUMNS if c not in found]
print(schema.to_string(index=False))
if missing:
    raise SystemExit(f"Missing required columns: {missing}")
count = con.execute(
    f"SELECT COUNT(*) FROM read_csv_auto('{escaped}', header=true)"
).fetchone()[0]
print(f"\nSchema check passed. Rows: {count:,}")
