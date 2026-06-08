import pandas as pd
import numpy as np
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "datas", "raw")

route_path = os.path.join(DATA_PATH, "route_logs.csv")
fuel_path = os.path.join(DATA_PATH, "fuel_data.csv")
gps_path = os.path.join(DATA_PATH, "gps_data.json")

print("Loading datasets...")

print("Route exists:", os.path.exists(route_path))
print("Fuel exists:", os.path.exists(fuel_path))
print("GPS exists:", os.path.exists(gps_path))

route_df = pd.read_csv(route_path)
fuel_df = pd.read_csv(fuel_path)

with open(gps_path) as f:
    gps_data = json.load(f)

gps_df = pd.DataFrame(gps_data)

print("Data loaded successfully!")

print("Removing duplicate routes...")

route_df = route_df.drop_duplicates(
    subset=["Trip_ID", "Vehicle_ID", "Start_Time"],
    keep="last"
)

print("Cleaning route data...")

route_df["Vehicle_ID"] = route_df["Vehicle_ID"].fillna("Unknown")
route_df["Driver_ID"] = route_df["Driver_ID"].fillna("Unknown")
route_df["Origin"] = route_df["Origin"].fillna("Unknown")
route_df["Destination"] = route_df["Destination"].fillna("Unknown")

route_df["Distance_km"] = route_df["Distance_km"].fillna(route_df["Distance_km"].median())

route_df["Start_Time"] = pd.to_datetime(route_df["Start_Time"], errors="coerce")
route_df["End_Time"] = pd.to_datetime(route_df["End_Time"], errors="coerce")

route_df = route_df.dropna(subset=["Start_Time", "End_Time"])

print("Cleaning GPS data...")

gps_df["timestamp"] = pd.to_datetime(gps_df["timestamp"], errors="coerce")

gps_df = gps_df[
    (gps_df["latitude"].between(-90, 90)) &
    (gps_df["longitude"].between(-180, 180))
]

gps_df = gps_df.dropna(subset=["latitude", "longitude"], how="all")

gps_df["speed"] = gps_df["speed"].fillna(gps_df["speed"].median())

gps_df = gps_df[gps_df["speed"] <= 120]

gps_df = gps_df.drop_duplicates()

print("Cleaning fuel data...")

fuel_df["Fuel_Consumed_L"] = fuel_df["Fuel_Consumed_L"].fillna(fuel_df["Fuel_Consumed_L"].median())
fuel_df["Fuel_Price"] = fuel_df["Fuel_Price"].fillna(fuel_df["Fuel_Price"].median())
fuel_df["Fuel_Cost"] = fuel_df["Fuel_Cost"].fillna(fuel_df["Fuel_Cost"].median())

fuel_df["Expected_Cost"] = fuel_df["Fuel_Consumed_L"] * fuel_df["Fuel_Price"]

fuel_df = fuel_df[
    (fuel_df["Fuel_Cost"] >= 0.8 * fuel_df["Expected_Cost"]) &
    (fuel_df["Fuel_Cost"] <= 1.2 * fuel_df["Expected_Cost"])
]

fuel_df = fuel_df.drop(columns=["Expected_Cost"])

print("Merging datasets...")

final_df = pd.merge(route_df, fuel_df, on="Trip_ID", how="left")

gps_summary = gps_df.groupby("trip_id")["speed"].mean().reset_index()
gps_summary = gps_summary.rename(columns={"trip_id": "Trip_ID", "speed": "Avg_Speed"})

final_df = pd.merge(final_df, gps_summary, on="Trip_ID", how="left")

print("Final cleaning...")

final_df = final_df.drop_duplicates()
final_df = final_df.reset_index(drop=True)

final_df["Avg_Speed"] = final_df["Avg_Speed"].fillna(final_df["Avg_Speed"].median())

final_df["Cost_per_KM"] = final_df["Fuel_Cost"] / final_df["Distance_km"]

OUTPUT_PATH = os.path.join(BASE_DIR, "datas", "processed")
os.makedirs(OUTPUT_PATH, exist_ok=True)

output_file = os.path.join(OUTPUT_PATH, "cleaned_logistics_data.csv")

print("Saving cleaned dataset...")

final_df.to_csv(output_file, index=False)

print("Data Cleaning Completed Successfully!")
print("Output File:", output_file)