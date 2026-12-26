import itertools
from pathlib import Path

import pandas as pd
import requests

BASE = "https://data.ssb.no/api/pxwebapi/v2/tables"
PROJECT_ROOT = Path(__file__).resolve().parent.parent   # changed
RAW_DIR = PROJECT_ROOT / "data" / "raw"                 # changed


def fetch(table_id, value_codes, file_name):
    params = {"lang": "en", "outputFormat": "json-stat2"}
    for dim, codes in value_codes.items():
        params[f"valueCodes[{dim}]"] = codes

    r = requests.get(f"{BASE}/{table_id}/data", params=params, timeout=60)
    r.raise_for_status()
    js = r.json()

    dims = js["id"]
    categories = []
    for d in dims:
        idx = js["dimension"][d]["category"]["index"]
        categories.append(sorted(idx, key=idx.get))

    rows = [dict(zip(dims, combo)) for combo in itertools.product(*categories)]
    df = pd.DataFrame(rows)
    df["value"] = js["value"]
    df["loaded_at"] = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S")

    # basic data quality checks
    assert len(df) > 0, "No rows returned from SSB"
    assert df["value"].notna().all(), "Missing values in 'value'"
    assert not df.duplicated(subset=dims).any(), "Duplicate rows found"

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(RAW_DIR / file_name, index=False)
    print(table_id, "rows, columns:", df.shape)
    print(df.head(10))



if __name__ == "__main__":
    fetch(
        "14020",
        {"ContentsCode": "Personbiler", "TypeRegistrering": "*",
         "DrivstoffType": "*", "Tid": "*"},
        "ssb_14020_first_reg_monthly.csv",
    )