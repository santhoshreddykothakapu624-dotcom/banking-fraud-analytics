-- Overall fraud-labelled rate
SELECT COUNT(*) AS total_transactions,
       COUNT(*) FILTER (WHERE isFraud=1) AS fraud_count,
       COUNT(*) FILTER (WHERE isFraud=1)::DOUBLE / COUNT(*) AS fraud_rate
FROM transactions;

-- Fraud count and rate by transaction type
SELECT type,
       COUNT(*) AS total_count,
       COUNT(*) FILTER (WHERE isFraud=1) AS fraud_count,
       COUNT(*) FILTER (WHERE isFraud=1)::DOUBLE / COUNT(*) AS fraud_rate,
       SUM(amount) FILTER (WHERE isFraud=1) AS fraud_amount
FROM transactions
GROUP BY type
ORDER BY fraud_rate DESC;

-- Fraud count by hour bucket
SELECT (step - 1) % 24 AS hour_of_day,
       COUNT(*) FILTER (WHERE isFraud=1) AS fraud_count
FROM transactions
GROUP BY 1
ORDER BY 1;

-- Amount distribution by fraud label
SELECT isFraud,
       COUNT(*) AS transaction_count,
       AVG(amount) AS average_amount,
       MEDIAN(amount) AS median_amount,
       QUANTILE_CONT(amount, 0.90) AS p90_amount
FROM transactions
GROUP BY isFraud;

-- Fraud concentration by transaction type and hour
SELECT type, (step - 1) % 24 AS hour_of_day,
       COUNT(*) FILTER (WHERE isFraud=1) AS fraud_count
FROM transactions
GROUP BY type, hour_of_day
HAVING COUNT(*) FILTER (WHERE isFraud=1) > 0
ORDER BY fraud_count DESC;
