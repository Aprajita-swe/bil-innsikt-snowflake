from pathlib import Path

import pandas as pd

from common.db import get_connection

conn = get_connection("MARTS")
cur = conn.cursor()
cur.execute("""
    SELECT month, new_electric, ev_share_pct
    FROM EV_SHARE_MONTHLY
    WHERE month >= '2010-01-01'
    ORDER BY month
""")
df = pd.DataFrame(cur.fetchall(), columns=["month", "new_electric", "ev_share_pct"])
conn.close()

Path("data/app").mkdir(parents=True, exist_ok=True)
df.to_csv("data/app/ev_share_monthly.csv", index=False)
print("Saved rows:", len(df))