# Learning note: backtest.py compares two methods (baseline and ETS).
# This file adds a third one: ETS on log(cars), version D.

import numpy as np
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


# 2. test three methods on six different years
rows = []
for year in range(2020, 2026):
    train = series[:f"{year}-11-01"]

    # ETS on normal car numbers
    ets = ExponentialSmoothing(
        train, trend="add", damped_trend=True,
        seasonal="mul", seasonal_periods=12,
    ).fit()
    ets_fc = ets.forecast(12)

    # ETS on log numbers (version D)
    log_ets = ExponentialSmoothing(
        np.log(train), trend="add", damped_trend=True,
        seasonal="add", seasonal_periods=12,
    ).fit()
    log_fc = np.exp(log_ets.forecast(12))

    actual = series[ets_fc.index]
    baseline = series.shift(12)[ets_fc.index]
    rows.append({
        "test_period": f"Dec {year} to Nov {year + 1}",
        "baseline": wape(actual, baseline),
        "ets": wape(actual, ets_fc),
        "log_ets": wape(actual, log_fc),
        "ets_ok": ets.mle_retvals.success,
        "log_ok": log_ets.mle_retvals.success,
    })

result = pd.DataFrame(rows)
methods = ["baseline", "ets", "log_ets"]
result["winner"] = result[methods].idxmin(axis=1)

# 3. show the scores
print(result.round(1).to_string(index=False))
print("Average WAPE:")
print(result[methods].mean().round(1).to_string())