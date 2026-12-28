# VAT analysis, step 1: look at the months around the two tax changes.

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from common.db import get_connection

# 1. read the monthly numbers from Snowflake
conn = get_connection("MARTS")
cur = conn.cursor()
cur.execute("SELECT month, new_electric FROM EV_SHARE_MONTHLY ORDER BY month")
df = pd.DataFrame(cur.fetchall(), columns=["month", "cars"])
conn.close()

df["month"] = pd.to_datetime(df["month"])
cars = df.set_index("month")["cars"].astype(int)

# 2. show six months before and six months after each change
changes = {"VAT change 2023": "2023-01-01", "VAT change 2026": "2026-01-01"}

fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
for ax, (name, date) in zip(axes, changes.items()):
    date = pd.Timestamp(date)
    start = date - pd.DateOffset(months=6)
    end = date + pd.DateOffset(months=5)
    window = cars[start:end]

    print(f"RESULT: {name}, new electric cars per month")
    print(window.rename(index=lambda m: m.strftime("%Y-%m")).to_string())
    print()

    colors = ["tab:blue" if m < date else "tab:orange" for m in window.index]
    ax.bar(window.index.strftime("%b %y"), window.values, color=colors)
    ax.set_title(f"{name}: before (blue), after (orange)")
    ax.tick_params(axis="x", rotation=60)

axes[0].set_ylabel("New electric cars")
fig.suptitle("Bil-Innsikt: new electric cars around the VAT changes in Norway")
fig.tight_layout()

# 3. save the chart
Path("docs/images").mkdir(parents=True, exist_ok=True)
fig.savefig("docs/images/vat_before_after.png", dpi=150)
print("Chart saved: docs/images/vat_before_after.png")