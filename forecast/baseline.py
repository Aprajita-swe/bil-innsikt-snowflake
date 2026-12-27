import pandas as pd

from common.db import get_connection

# 1. read the monthly numbers from Snowflake
conn = get_connection("MARTS")
cur = conn.cursor()
cur.execute("SELECT month, new_electric FROM EV_SHARE_MONTHLY ORDER BY month")
df = pd.DataFrame(cur.fetchall(), columns=["month", "actual"])
conn.close()

df["month"] = pd.to_datetime(df["month"])
df["actual"] = df["actual"].astype(float)

# 2. baseline: same month last year
df["forecast"] = df["actual"].shift(12)
df["error"] = (df["actual"] - df["forecast"]).abs()

# 3. test on the two latest 12-month periods
periods = {
    "Dec 2024 to Nov 2025": ("2024-12-01", "2025-11-01"),
    "Dec 2025 to Nov 2026": ("2025-12-01", "2026-11-01"),
}
for name, (start, end) in periods.items():
    test = df[df["month"].between(start, end)]
    mae = test["error"].mean()
    wape = 100 * test["error"].sum() / test["actual"].sum()
    print(f"{name}: months={len(test)}, MAE={mae:,.0f} cars, WAPE={wape:.1f}%")

# 4. show the latest 12 months
print(df.tail(12).to_string(index=False))