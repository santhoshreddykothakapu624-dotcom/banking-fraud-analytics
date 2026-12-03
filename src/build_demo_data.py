"""Generate a small, explicitly synthetic smoke-test CSV (not PaySim)."""
from pathlib import Path
import numpy as np
import pandas as pd

out = Path(__file__).resolve().parents[1] / "data" / "sample" / "demo_transactions.csv"
rng = np.random.default_rng(42)
n = 1200
types = rng.choice(["PAYMENT", "TRANSFER", "CASH_OUT", "CASH_IN", "DEBIT"], n,
                   p=[.35,.15,.25,.20,.05])
amount = np.round(rng.lognormal(mean=7.1, sigma=1.0, size=n), 2)
fraud_prob = np.where(np.isin(types, ["TRANSFER", "CASH_OUT"]), .018, .0008)
fraud = (rng.random(n) < fraud_prob).astype(int)
# Intentionally keep demo labels sparse; simulated flag has imperfect recall.
flag = ((fraud == 1) & (rng.random(n) < .35)).astype(int)
step = rng.integers(1, 745, n)
old_org = np.round(rng.uniform(0, 100000, n), 2)
new_org = np.maximum(0, old_org - amount)
old_dest = np.round(rng.uniform(0, 100000, n), 2)
new_dest = old_dest + amount
df = pd.DataFrame({
    "step": step, "type": types, "amount": amount,
    "nameOrig": [f"C{i:09d}" for i in rng.integers(1, 500, n)],
    "oldbalanceOrg": old_org, "newbalanceOrig": new_org,
    "nameDest": [f"M{i:09d}" for i in rng.integers(1, 300, n)],
    "oldbalanceDest": old_dest, "newbalanceDest": new_dest,
    "isFraud": fraud, "isFlaggedFraud": flag
})
df.to_csv(out, index=False)
print(f"Created {out} ({len(df):,} demo rows). This is NOT PaySim.")
