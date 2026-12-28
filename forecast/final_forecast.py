from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from common.db import get_connection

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

# 2. train on all months, then forecast the next 12
settings = dict(
    trend="add", damped_trend=True,
    seasonal="mul", seasonal_periods=12,
)

 #Version A: normal car numbers.
# Learning note: this gave a ConvergenceWarning, which means the search
# for the best settings stopped too early.
model_a = ExponentialSmoothing(series, **settings).fit()
forecast_a = model_a.forecast(12).round()

# Version B: thousands of cars.
# Learning note: smaller numbers can make the search easier.
# We multiply by 1000 to get back to normal car numbers.
model_b = ExponentialSmoothing(series / 1000, **settings).fit()
forecast_b = (model_b.forecast(12) * 1000).round()

print("A converged:", model_a.mle_retvals.success, "| total:", forecast_a.sum())
print("B converged:", model_b.mle_retvals.success, "| total:", forecast_b.sum())

# We save and draw version B
#forecast = forecast_b

# Version C: thousands of cars, with another search method.
# Learning note: A and B did not converge and gave different totals.
model_c = ExponentialSmoothing(series / 1000, **settings).fit(
    method="Powell",
    minimize_kwargs={"options": {"maxiter": 5000}},
)
forecast_c = (model_c.forecast(12) * 1000).round()
print("C converged:", model_c.mle_retvals.success, "| total:", forecast_c.sum())

# Typical mistake on the training months, in cars. Lower = better search.
n = len(series)
print("A typical mistake:", round((model_a.sse / n) ** 0.5))
print("B typical mistake:", round((model_b.sse / n) ** 0.5 * 1000))
print("C typical mistake:", round((model_c.sse / n) ** 0.5 * 1000))

# We save and draw version C
forecast = forecast_c

# Learning note: version C (method="Powell") converged, but gave
# negative cars and the largest mistake, so it was removed.

 #Version D: the model learns from log(cars). exp() changes it back.
# Learning note: with logs, season is "add", and cars can't be negative.
log_series = np.log(series)
log_settings = dict(
    trend="add", damped_trend=True,
    seasonal="add", seasonal_periods=12,
)
model_d = ExponentialSmoothing(log_series, **log_settings).fit()
forecast_d = np.exp(model_d.forecast(12)).round()

# Check: another search method should give almost the same total
check = ExponentialSmoothing(log_series, **log_settings).fit(method="Powell")
check_total = np.exp(check.forecast(12)).sum()

print("D converged:", model_d.mle_retvals.success, "| total:", forecast_d.sum())
print("D check with Powell | total:", round(check_total))

# Typical mistake on the training months, in cars
fitted_d = np.exp(model_d.fittedvalues)
print("D typical mistake:", round(((series - fitted_d) ** 2).mean() ** 0.5))

forecast = forecast_d

# 3. save the numbers
forecast.rename("forecast").to_csv("forecast/ev_forecast.csv", index_label="month")
print("Version D (ETS on log):")
print(forecast.to_string())
print(f"Total 12 months: {forecast.sum():,.0f} cars")

# 4. draw and save the chart
Path("docs/images").mkdir(parents=True, exist_ok=True)
recent = series["2023-01-01":]
plt.figure(figsize=(10, 5))
plt.plot(recent.index, recent, label="Actual")
plt.plot(forecast.index, forecast, "--", label="Forecast (ETS)")
plt.title("New electric cars in Norway per month")
plt.ylabel("Cars")
plt.legend()
plt.tight_layout()
plt.savefig("docs/images/ev_forecast.png", dpi=150)