import pandas as pd
import numpy as np
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT_PATH = os.path.join(BASE_DIR, "datas", "etl")
OUTPUT_PATH = os.path.join(BASE_DIR, "datas", "forecast")

os.makedirs(OUTPUT_PATH, exist_ok=True)

input_file = os.path.join(INPUT_PATH, "validated_trips.csv")

df = pd.read_csv(input_file)

df["Date"] = pd.to_datetime(df["Date"])

daily_trips = df.groupby("Date").size().reset_index(name="Trip_Count")

daily_trips["DayOfWeek"] = daily_trips["Date"].dt.dayofweek

weekly_avg = daily_trips.groupby("DayOfWeek")["Trip_Count"].mean()

overall_avg = daily_trips["Trip_Count"].mean()

seasonality_index = weekly_avg / overall_avg

last_date = daily_trips["Date"].max()

future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=30)

forecast_values = []

for date in future_dates:
    dow = date.dayofweek
    base = overall_avg
    seasonal = seasonality_index[dow]
    forecast = base * seasonal
    forecast_values.append(int(forecast))

forecast_df = pd.DataFrame({
    "Date": future_dates,
    "Forecast_Trips": forecast_values
})

daily_trips.to_csv(os.path.join(OUTPUT_PATH, "historical_trips.csv"), index=False)
forecast_df.to_csv(os.path.join(OUTPUT_PATH, "delivery_forecast.csv"), index=False)

print("Forecasting Completed Successfully!")
print("Output saved in:", OUTPUT_PATH)