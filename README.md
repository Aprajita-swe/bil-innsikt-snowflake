# Bil-Innsikt: Norwegian car registrations on Snowflake

Analytics project on Norway's car registrations, with a focus on the shift to electric cars.

**Status:** work in progress (December 2026)

## What it does
- Pulls monthly first-time car registrations from Statistics Norway (SSB table 14020) via the PxWebApi v2
- Loads raw data into Snowflake (RAW → STAGING → MARTS)
- Planned: dbt models with tests, EV VAT impact analysis (2023 and 2026 changes), EV forecast, an ask-your-data agent and a Streamlit app

## Tech stack
Python, Snowflake, SQL, dbt, Streamlit

## Project structure
- `ingest/`: scripts that fetch SSB data and test the Snowflake connection
- `data/raw/`: raw CSV downloads

## How to run
1. `python -m venv .venv && source .venv/bin/activate`
2. `pip install -r requirements.txt`
3. Copy your Snowflake details into a `.env` file
4. `python ingest/fetch_ssb.py`

## Data source
[Statistics Norway, table 14020](https://www.ssb.no/en/statbank1/table/14020/)