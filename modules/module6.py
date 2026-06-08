import pandas as pd
import numpy as np
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT_PATH = os.path.join(BASE_DIR, "datas", "kpi")
OUTPUT_PATH = os.path.join(BASE_DIR, "datas", "scoring")

os.makedirs(OUTPUT_PATH, exist_ok=True)

input_file = os.path.join(INPUT_PATH, "kpi_trips.csv")

df = pd.read_csv(input_file)

df["Delay"] = df["Actual_Time"] - df["Expected_Time"]
df["Delay"] = df["Delay"].apply(lambda x: x if x > 0 else 0)

df["Fuel_Score"] = 100 * (df["Fuel_Efficiency"] / df["Fuel_Efficiency"].max())
df["Time_Score"] = 100 * (df["Expected_Time"] / df["Actual_Time"])
df["Distance_Score"] = 100 * (df["Distance_km"] / df["Distance_km"].max())
df["Delay_Score"] = 100 * (1 - (df["Delay"] / df["Delay"].max()))

df["Efficiency_Score"] = (
    0.3 * df["Fuel_Score"] +
    0.3 * df["Time_Score"] +
    0.2 * df["Distance_Score"] +
    0.2 * df["Delay_Score"]
)

df["Efficiency_Score"] = df["Efficiency_Score"].clip(0, 100)

route_efficiency = df.groupby(["Origin", "Destination"])["Efficiency_Score"].mean().reset_index()

df.to_csv(os.path.join(OUTPUT_PATH, "route_scored_trips.csv"), index=False)
route_efficiency.to_csv(os.path.join(OUTPUT_PATH, "route_efficiency_summary.csv"), index=False)

print("Route Efficiency Scoring Completed Successfully!")
print("Output saved in:", OUTPUT_PATH)