import pandas as pd
import numpy as np
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT_PATH = os.path.join(BASE_DIR, "datas", "etl")
OUTPUT_PATH = os.path.join(BASE_DIR, "datas", "kpi")

os.makedirs(OUTPUT_PATH, exist_ok=True)

input_file = os.path.join(INPUT_PATH, "validated_trips.csv")

df = pd.read_csv(input_file)

df["Fuel_Efficiency"] = df["Distance_km"] / df["Fuel_Consumed_L"]
df["Cost_per_KM"] = df["Fuel_Cost"] / df["Distance_km"]

df["Expected_Time"] = df["Distance_km"] / 40
df["Actual_Time"] = df["Distance_km"] / df["Avg_Speed"]

df["On_Time"] = np.where(df["Actual_Time"] <= df["Expected_Time"], 1, 0)

total_trips = len(df)
on_time_trips = df["On_Time"].sum()

sla_percentage = (on_time_trips / total_trips) * 100

kpi_summary = pd.DataFrame({
    "Total_Trips": [total_trips],
    "On_Time_Trips": [on_time_trips],
    "Delivery_SLA_%": [sla_percentage],
    "Avg_Cost_per_KM": [df["Cost_per_KM"].mean()],
    "Avg_Fuel_Efficiency": [df["Fuel_Efficiency"].mean()]
})

df.to_csv(os.path.join(OUTPUT_PATH, "kpi_trips.csv"), index=False)
kpi_summary.to_csv(os.path.join(OUTPUT_PATH, "kpi_summary.csv"), index=False)

print("KPI Calculation Completed Successfully!")
print("Output saved in:", OUTPUT_PATH)