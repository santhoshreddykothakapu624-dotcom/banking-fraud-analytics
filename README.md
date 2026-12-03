# Banking Fraud & Transaction Risk Analytics

An end-to-end financial transaction analytics project using the **PaySim synthetic mobile-money dataset**. The project investigates transaction activity, fraud patterns, and the performance of an existing rule-based flag (`isFlaggedFraud`) using SQL, Python, DuckDB, and an interactive dashboard.

> **Dataset transparency:** PaySim is a synthetic mobile-money simulation dataset, not real bank customer data. This repository does not claim to contain real customer records or production fraud outcomes. The small file in `data/sample/` is separately generated demonstration data and must not be mixed with PaySim results.

## Business questions

1. What are the total transaction count and value?
2. How does transaction activity vary by transaction type and hour?
3. What share of transactions is labelled fraudulent in the simulation?
4. Which transaction types have the highest fraud counts and rates?
5. What is the value associated with transactions labelled as fraud?
6. How does the existing `isFlaggedFraud` flag compare with `isFraud`?
7. How many labelled fraud cases were not flagged by the simulated rule?
8. How do transaction amounts differ between labelled fraud and non-fraud transactions?

## Technology

- **DuckDB** – query the large CSV directly and perform analytical SQL.
- **Python / Pandas / NumPy** – data validation, feature engineering, and exports.
- **Plotly + Streamlit** – interactive dashboard.
- **Power BI-ready CSVs** – aggregated tables in `data/processed/` for optional Power BI reporting.

## Repository structure

```text
banking-fraud-analytics/
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── raw/                 # Place the downloaded PaySim CSV here (not committed)
│   ├── sample/              # Small, clearly labelled demo dataset
│   └── processed/           # Generated analysis outputs (not committed)
├── notebooks/
│   └── 01_analysis_walkthrough.ipynb
├── sql/
│   ├── 01_database_profile.sql
│   ├── 02_transaction_analysis.sql
│   ├── 03_fraud_analysis.sql
│   └── 04_flag_performance.sql
├── src/
│   ├── config.py
│   ├── validate_data.py
│   ├── run_analysis.py
│   └── build_demo_data.py
├── dashboard/
│   └── app.py
└── reports/
    └── business_insights_template.md
```

## Dataset

**PaySim – A financial mobile-money simulator**  
Kaggle source: https://www.kaggle.com/datasets/ealaxi/paysim1

The commonly distributed `PS_20174392719_1491204439457_log.csv` contains transaction-level fields including `step`, `type`, `amount`, sender/receiver balances, `isFraud`, and `isFlaggedFraud`.

### Get the dataset

1. Download the dataset ZIP from the Kaggle page above (Kaggle account may be required).
2. Extract the CSV.
3. Put the CSV at:

```text
data/raw/PS_20174392719_1491204439457_log.csv
```

4. Do not commit the full raw dataset to GitHub. The `.gitignore` excludes it. Link to the original Kaggle source instead.

## Run the project

Python 3.10+ recommended.

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell
# .venv\Scripts\Activate.ps1

pip install -r requirements.txt
python src/validate_data.py
python src/run_analysis.py
streamlit run dashboard/app.py
```

The analysis uses DuckDB to query the CSV directly. It does not load the entire raw dataset into a Pandas DataFrame. Output tables are written to `data/processed/`.

### Optional: run against the included demo data

The included demo data is generated for a quick smoke test and is **not PaySim**.

```bash
python src/run_analysis.py --input data/sample/demo_transactions.csv --output data/processed_demo
```

To point the dashboard at demo outputs:

```bash
PROCESSED_DIR=data/processed_demo streamlit run dashboard/app.py
```

## Outputs

The pipeline generates:

- `kpi_summary.csv`
- `transactions_by_type.csv`
- `hourly_activity.csv`
- `fraud_by_type.csv`
- `fraud_by_hour.csv`
- `flag_confusion_matrix.csv`
- `amount_distribution.csv`
- `data_quality_summary.csv`

These are also suitable as Power BI import tables. The dashboard reads these outputs and provides filters and visual summaries.

## Metric definitions

- **Fraud-labelled transaction:** row where `isFraud = 1`.
- **Flagged transaction:** row where `isFlaggedFraud = 1`.
- **Fraud rate:** fraud-labelled transactions / all transactions.
- **Flag recall (against dataset labels):** true positives / (true positives + false negatives).
- **Flag precision (against dataset labels):** true positives / (true positives + false positives).

These are descriptive comparisons against the dataset labels, not a certification of real-world fraud model performance. The dataset's simulation assumptions and class imbalance matter when interpreting results.

## Important analytical caveats

- PaySim is synthetic and models mobile-money transactions; it should not be represented as a real commercial bank's customer transaction ledger.
- `isFraud` is the dataset's simulated ground-truth label. `isFlaggedFraud` is a separate simulated flag. Do not treat them as interchangeable.
- The dataset documentation describes fraud scenarios involving CASH_OUT and TRANSFER. Validate any conclusions against the actual data and simulation design.
- Do not infer currency as INR or USD unless the dataset source explicitly establishes it. Amounts are reported in the dataset's simulated units.
- A high accuracy score can be misleading because fraud is rare. Use precision, recall, false negatives, and class-level rates.
- The data's balance fields and transaction mechanics have simulation-specific constraints; do not assume they behave exactly like production banking systems.

## Business insights report

After running the full dataset, use the generated CSVs to complete `reports/business_insights_template.md`. Do not copy demonstration numbers into the final report.

## Author

Add your name, LinkedIn, and portfolio links here before publishing.


## Actual dataset results (PaySim)
This repository includes a full-dataset analysis of **6,362,620 transactions**.
- Fraud transactions: **8,213** (0.1291%)
- Fraud transaction value: **12,056,415,427.84** dataset currency units
- Fraud value share: **1.0535%**
- `isFlaggedFraud` detected 16 of 8,213 fraud rows (0.195% recall)

See `reports/business_insights.md` and `data/processed/` for the computed outputs.

## Dashboard previews
These are static dashboard-style PNG previews generated from the full dataset analysis. They are not screenshots exported from Microsoft Power BI Desktop.
- [Executive overview](assets/dashboard/01_executive_overview.png)
- [Fraud patterns](assets/dashboard/02_fraud_patterns.png)
- [Alert performance](assets/dashboard/03_alert_performance.png)

Import the CSV files in `data/processed/` into Power BI to recreate and extend these visuals.
