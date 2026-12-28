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

# 2. train on the past only, then forecast the next 12 months
tests = {
    "Dec 2024 to Nov 2025": "2024-11-01",
    "Dec 2025 to Nov 2026": "2025-11-01",
}
for name, train_end in tests.items():
    train = series[:train_end]
    model = ExponentialSmoothing(
        train, trend="add", damped_trend=True,
        seasonal="mul", seasonal_periods=12,
    ).fit()
    forecast = model.forecast(12)
    actual = series[forecast.index]

    error = (actual - forecast).abs()
    wape = 100 * error.sum() / actual.sum()
    print(f"{name}: MAE={error.mean():,.0f} cars, WAPE={wape:.1f}%")