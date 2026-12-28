# VAT analysis: did the tax changes in 2023 and 2026 move or reduce electric car sales?

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from common.db import get_connection

# 1. read the monthly numbers from Snowflake
conn = get_connection("MARTS")
cur = conn.cursor()
cur.execute("SELECT month, new_electric FROM EV_SHARE_MONTHLY ORDER BY month")
df = pd.DataFrame(cur.fetchall(), columns=["month", "cars"])
conn.close()

df["month"] = pd.to_datetime(df["month"])
cars = df.set_index("month")["cars"].astype(float).asfreq("MS")
cars = cars["2015-01-01":]


def no_change_forecast(history, months):
    """Forecast with version D: ETS on log numbers."""
    model = ExponentialSmoothing(
        np.log(history), trend="add", damped_trend=True,
        seasonal="add", seasonal_periods=12,
    ).fit()
    print("Model converged:", model.mle_retvals.success)
    return np.exp(model.forecast(months))


# 2. use only data up to October 2022, before people hurried to buy
history = cars[:"2022-10-01"]
expected = no_change_forecast(history, 14)

# 3. compare real cars with expected cars
result = pd.DataFrame({"actual": cars[expected.index], "expected": expected})
result["difference"] = result["actual"] - result["expected"]
result["running_total"] = result["difference"].cumsum()
result.index = result.index.strftime("%Y-%m")

print("RESULT: VAT change 2023, actual cars against expected cars")
print(result.round(0).astype(int).to_string())


# 4. the same for 2026, but first replace the unusual months around 2023
clean = cars.copy()
unusual = pd.date_range("2022-11-01", "2023-02-01", freq="MS")
clean[unusual] = expected[unusual]

expected_2026 = no_change_forecast(clean[:"2025-10-01"], 13)

result_2026 = pd.DataFrame({
    "actual": cars[expected_2026.index],
    "expected": expected_2026,
})
result_2026["difference"] = result_2026["actual"] - result_2026["expected"]
result_2026["running_total"] = result_2026["difference"].cumsum()
result_2026.index = result_2026.index.strftime("%Y-%m")

print()
print("RESULT: VAT change 2026, actual cars against expected cars")
print(result_2026.round(0).astype(int).to_string())


# 5. one chart for both years
fig, axes = plt.subplots(2, 2, figsize=(13, 8), sharey="row")
tables = {"VAT change 2023": result, "VAT change 2026": result_2026}

for col, (name, table) in enumerate(tables.items()):
    top, bottom = axes[0, col], axes[1, col]

    top.plot(table.index, table["actual"], marker="o", label="Actual")
    top.plot(table.index, table["expected"], linestyle="--",
             label="Expected without tax change")
    top.set_title(f"{name}: new electric cars per month")
    top.legend()

    bottom.bar(table.index, table["running_total"], color="tab:green")
    bottom.axhline(0, color="black", linewidth=1)
    bottom.set_title(f"{name}: running total of extra cars")

    top.tick_params(axis="x", rotation=60)
    bottom.tick_params(axis="x", rotation=60)

fig.suptitle("Bil-Innsikt: did the VAT change move or reduce electric car sales?")
fig.tight_layout()
Path("docs/images").mkdir(parents=True, exist_ok=True)
fig.savefig("docs/images/vat_effect.png", dpi=150)
print("Chart saved: docs/images/vat_effect.png")