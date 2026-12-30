import pandas as pd
import streamlit as st


# 1. read the saved copy, made by ingest/export_app_data.py
@st.cache_data
def load_data():
    return pd.read_csv("data/app/ev_share_monthly.csv", parse_dates=["month"])


st.title("Bil-Innsikt: electric cars in Norway")
st.caption("Source: Statistics Norway (SSB), table 14020. Prepared in Snowflake.")
df = load_data()

# 2. let the user choose the first year
start_year = st.slider("Start year", 2010, 2026, 2010)
df = df[df["month"].dt.year >= start_year]

# 3. show the newest number and the chart
st.metric("Electric share, newest month", f"{df['ev_share_pct'].iloc[-1]:.1f}%")
st.subheader("Electric share of new cars in Norway, per month (%)")
st.line_chart(df, x="month", y="ev_share_pct", x_label="Month", y_label="Electric share (%)")

# 4. show the forecast
st.subheader("Forecast: new electric cars per month, next 12 months")
forecast = pd.read_csv("forecast/ev_forecast.csv", parse_dates=["month"])
forecast["month"] = forecast["month"].dt.strftime("%Y-%m")
st.bar_chart(forecast, x="month", y="forecast", x_label="Month", y_label="Number of cars")