-- Confusion matrix: dataset label vs simulated flag
SELECT isFraud AS actual_fraud_label,
       isFlaggedFraud AS system_flag,
       COUNT(*) AS transaction_count
FROM transactions
GROUP BY 1,2
ORDER BY 1,2;

-- Precision, recall, false positive rate
WITH counts AS (
    SELECT
      COUNT(*) FILTER (WHERE isFraud=1 AND isFlaggedFraud=1) AS tp,
      COUNT(*) FILTER (WHERE isFraud=0 AND isFlaggedFraud=1) AS fp,
      COUNT(*) FILTER (WHERE isFraud=1 AND isFlaggedFraud=0) AS fn,
      COUNT(*) FILTER (WHERE isFraud=0 AND isFlaggedFraud=0) AS tn
    FROM transactions
)
SELECT tp, fp, fn, tn,
       tp::DOUBLE / NULLIF(tp+fp,0) AS precision,
       tp::DOUBLE / NULLIF(tp+fn,0) AS recall,
       fp::DOUBLE / NULLIF(fp+tn,0) AS false_positive_rate
FROM counts;

-- Fraud-labelled transactions not flagged by the simulated rule
SELECT COUNT(*) AS unflagged_fraud_count,
       SUM(amount) AS unflagged_fraud_amount
FROM transactions
WHERE isFraud=1 AND isFlaggedFraud=0;
