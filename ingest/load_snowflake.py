import os
from pathlib import Path

import snowflake.connector
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_FILE = PROJECT_ROOT / "data" / "raw" / "ssb_14020_first_reg_monthly.csv"

load_dotenv(Path(__file__).resolve().parent / ".env")

conn = snowflake.connector.connect(
    account=os.environ["SNOWFLAKE_ACCOUNT"],
    user=os.environ["SNOWFLAKE_USER"],
    password=os.environ["SNOWFLAKE_PASSWORD"],
    role=os.environ["SNOWFLAKE_ROLE"],
    warehouse=os.environ["SNOWFLAKE_WAREHOUSE"],
    database="BIL_INNSIKT",
    schema="RAW",
)
cur = conn.cursor()

# 1. upload the CSV from the Mac to the stage
cur.execute(f"PUT 'file://{CSV_FILE}' @SSB_STAGE OVERWRITE = TRUE")

# 2. empty the table, then copy the file into it
cur.execute("TRUNCATE TABLE SSB_14020_FIRST_REG")
cur.execute("""
    COPY INTO SSB_14020_FIRST_REG
    FROM @SSB_STAGE/ssb_14020_first_reg_monthly.csv.gz
    FORCE = TRUE
""")

# 3. check the result
cur.execute("""
    SELECT COUNT(*), MIN(month_code), MAX(month_code)
    FROM SSB_14020_FIRST_REG
""")
print("rows, first month, last month:", cur.fetchone())
conn.close()