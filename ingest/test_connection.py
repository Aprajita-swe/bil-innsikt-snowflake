import os
from dotenv import load_dotenv
import snowflake.connector

load_dotenv()  # reads your .env file

conn = snowflake.connector.connect(
    account=os.environ["SNOWFLAKE_ACCOUNT"],
    user=os.environ["SNOWFLAKE_USER"],
    password=os.environ["SNOWFLAKE_PASSWORD"],
    role=os.environ["SNOWFLAKE_ROLE"],
    warehouse=os.environ["SNOWFLAKE_WAREHOUSE"],
    database=os.environ["SNOWFLAKE_DATABASE"],
)
cur = conn.cursor()
cur.execute("SELECT CURRENT_USER(), CURRENT_WAREHOUSE(), CURRENT_VERSION()")
print("Connected:", cur.fetchone())
conn.close()