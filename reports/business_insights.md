# Business Insights — PaySim Fraud Analytics

## Dataset scope
- Rows analyzed: **6,362,620**
- Fraud rows (`isFraud = 1`): **8,213**
- Fraud rate: **0.1291%**
- Total transaction value: **1,144,392,944,759.77** dataset currency units
- Fraud transaction value: **12,056,415,427.84** dataset currency units
- Fraud value share: **1.0535%**

## Key findings
1. Fraud is concentrated in **TRANSFER** and **CASH_OUT** transactions in this dataset.
2. TRANSFER has 4,097 fraud transactions out of 532,909 transactions (about **0.769%**).
3. CASH_OUT has 4,116 fraud transactions out of 2,237,500 transactions (about **0.184%**).
4. Together, TRANSFER and CASH_OUT account for all 8,213 fraud rows.
5. The existing `isFlaggedFraud` indicator flagged only 16 fraud transactions and missed 8,197. Its precision is 100% in this dataset, but recall is only **0.195%**. Do not interpret high precision as good overall coverage.
6. The dataset is synthetic. Results are useful for analytical practice, not a claim about real-world bank fraud prevalence.

## Recommended business actions
- Apply stronger monitoring to TRANSFER and CASH_OUT flows.
- Use amount, balance movement, transaction sequence, and account behavior as risk features for further investigation.
- Evaluate detection systems using recall, precision, false negatives, and monetary exposure—not accuracy alone.
- Validate any proposed rules on a separate holdout dataset before operational use.

## Important limitations
- PaySim is a simulated mobile-money dataset, not real bank customer data.
- `step` is a simulated time unit, not a timestamp.
- Dataset currency units should not be presented as INR or another currency without a supported conversion.
