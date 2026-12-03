-- Transaction volume and value by type
SELECT type,
       COUNT(*) AS transaction_count,
       SUM(amount) AS total_amount,
       AVG(amount) AS average_amount,
       MEDIAN(amount) AS median_amount
FROM transactions
GROUP BY type
ORDER BY total_amount DESC;

-- Hourly activity (step is an hourly simulation index; 24-hour bucket is derived)
SELECT (step - 1) % 24 AS hour_of_day,
       COUNT(*) AS transaction_count,
       SUM(amount) AS transaction_amount
FROM transactions
GROUP BY 1
ORDER BY 1;

-- Top transaction amounts
SELECT step, type, amount, isFraud, isFlaggedFraud
FROM transactions
ORDER BY amount DESC
LIMIT 20;

-- Transaction amount percentiles by type
SELECT type,
       QUANTILE_CONT(amount, 0.50) AS p50,
       QUANTILE_CONT(amount, 0.90) AS p90,
       QUANTILE_CONT(amount, 0.99) AS p99
FROM transactions
GROUP BY type
ORDER BY type;

-- Cumulative transaction value by simulation step
SELECT step,
       SUM(SUM(amount)) OVER (ORDER BY step) AS cumulative_amount
FROM transactions
GROUP BY step
ORDER BY step;
