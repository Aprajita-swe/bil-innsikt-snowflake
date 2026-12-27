import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from common.db import get_connection

# 1. read the monthly numbers from Snowflake
conn = get_connection("MARTS")
cur = conn.cursor()
cur.execute("SELECT month, new_electric FROM EV_SHARE_MONTHLY ORDER BY month")
df = pd.DataFrame(cur.fetchall(), columns=["month", "actual"])
conn.close()

df["month"] = pd.to_datetime(df["month"])
series = df.set_index("month")["actual"].astype(float).asfreq("MS")
series = series["2015-01-01":]


def wape(actual, forecast):
    return 100 * (actual - forecast).abs().sum() / actual.sum()


# 2. test both models on six different years
rows = []
for year in range(2020, 2026):
    train = series[:f"{year}-11-01"]
    ets = ExponentialSmoothing(
        train, trend="add", damped_trend=True,
        seasonal="mul", seasonal_periods=12,
    ).fit().forecast(12)
    actual = series[ets.index]
    baseline = series.shift(12)[ets.index]
    rows.append({
        "test_period": f"Dec {year} to Nov {year + 1}",
        "baseline_wape": wape(actual, baseline),
        "ets_wape": wape(actual, ets),
    })

result = pd.DataFrame(rows)
result["winner"] = result.apply(
    lambda r: "ETS" if r["ets_wape"] < r["baseline_wape"] else "Baseline", axis=1
)

# 3. show the scores
print(result.round(1).to_string(index=False))
print("Average baseline:", round(result["baseline_wape"].mean(), 1))
print("Average ETS:", round(result["ets_wape"].mean(), 1))