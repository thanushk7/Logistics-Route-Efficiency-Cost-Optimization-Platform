import pandas as pd
import numpy as np
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT_PATH = os.path.join(BASE_DIR, "datas", "scoring")
OUTPUT_PATH = os.path.join(BASE_DIR, "datas", "report")

os.makedirs(OUTPUT_PATH, exist_ok=True)

input_file = os.path.join(INPUT_PATH, "route_scored_trips.csv")

df = pd.read_csv(input_file)

high_cost_routes = df.groupby(["Origin", "Destination"])["Cost_per_KM"].mean().reset_index()
high_cost_routes = high_cost_routes.sort_values(by="Cost_per_KM", ascending=False).head(10)

inefficient_vehicles = df.groupby("Vehicle_ID")["Fuel_Efficiency"].mean().reset_index()
inefficient_vehicles = inefficient_vehicles.sort_values(by="Fuel_Efficiency").head(10)

df["Hour"] = pd.to_datetime(df["Start_Time"]).dt.hour
peak_delays = df.groupby("Hour")["Delay"].mean().reset_index()
peak_delays = peak_delays.sort_values(by="Delay", ascending=False).head(5)

insights = pd.DataFrame({
    "Metric": ["Top High Cost Routes", "Most Inefficient Vehicles", "Peak Delay Hours"],
    "Details": [
        high_cost_routes.to_string(index=False),
        inefficient_vehicles.to_string(index=False),
        peak_delays.to_string(index=False)
    ]
})

high_cost_routes.to_csv(os.path.join(OUTPUT_PATH, "high_cost_routes.csv"), index=False)
inefficient_vehicles.to_csv(os.path.join(OUTPUT_PATH, "inefficient_vehicles.csv"), index=False)
peak_delays.to_csv(os.path.join(OUTPUT_PATH, "peak_delay_hours.csv"), index=False)
insights.to_csv(os.path.join(OUTPUT_PATH, "executive_insights.csv"), index=False)

print("Executive Insights Generated Successfully!")
print("Output saved in:", OUTPUT_PATH)