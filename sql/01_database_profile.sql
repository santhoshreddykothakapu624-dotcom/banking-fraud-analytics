-- Run in DuckDB CLI or adapt the path for your environment.
CREATE VIEW transactions AS
SELECT * FROM read_csv_auto('data/raw/PS_20174392719_1491204439457_log.csv', header=true);

-- Dataset dimensions
SELECT COUNT(*) AS row_count FROM transactions;

-- Column types
DESCRIBE transactions;

-- Transaction type distribution
SELECT type, COUNT(*) AS transaction_count
FROM transactions
GROUP BY type
ORDER BY transaction_count DESC;
