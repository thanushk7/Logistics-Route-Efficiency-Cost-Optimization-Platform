import pandas as pd
import numpy as np
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT_PATH = os.path.join(BASE_DIR, "datas", "model")
OUTPUT_PATH = os.path.join(BASE_DIR, "datas", "etl")

os.makedirs(OUTPUT_PATH, exist_ok=True)

fact_file = os.path.join(INPUT_PATH, "fact_trips.csv")
vehicle_file = os.path.join(INPUT_PATH, "dim_vehicle.csv")
driver_file = os.path.join(INPUT_PATH, "dim_driver.csv")
route_file = os.path.join(INPUT_PATH, "dim_route.csv")
time_file = os.path.join(INPUT_PATH, "dim_time.csv")

fact_df = pd.read_csv(fact_file)
vehicle_df = pd.read_csv(vehicle_file)
driver_df = pd.read_csv(driver_file)
route_df = pd.read_csv(route_file)
time_df = pd.read_csv(time_file)

df = fact_df.merge(vehicle_df, on="Vehicle_ID", how="left") \
            .merge(driver_df, on="Driver_ID", how="left") \
            .merge(route_df, on="Route_ID", how="left") \
            .merge(time_df, on="Time_ID", how="left")

df["Distance_km"] = df["Distance_km_x"]
df = df.drop(columns=["Distance_km_x", "Distance_km_y"])

df["Fuel_Efficiency"] = df["Distance_km"] / df["Fuel_Consumed_L"]

df["Expected_Fuel"] = df["Distance_km"] / 15

df["Fuel_Valid"] = np.where(
    (df["Fuel_Consumed_L"] >= 0.7 * df["Expected_Fuel"]) &
    (df["Fuel_Consumed_L"] <= 1.3 * df["Expected_Fuel"]),
    1, 0
)

df["Distance_Valid"] = np.where(df["Distance_km"] > 0, 1, 0)
df["Cost_Valid"] = np.where(df["Fuel_Cost"] > 0, 1, 0)
df["Speed_Valid"] = np.where((df["Avg_Speed"] > 0) & (df["Avg_Speed"] <= 120), 1, 0)

df["Trip_Valid"] = np.where(
    (df["Fuel_Valid"] == 1) &
    (df["Distance_Valid"] == 1) &
    (df["Cost_Valid"] == 1) &
    (df["Speed_Valid"] == 1),
    1, 0
)

valid_df = df[df["Trip_Valid"] == 1]
invalid_df = df[df["Trip_Valid"] == 0]

valid_output = os.path.join(OUTPUT_PATH, "validated_trips.csv")
invalid_output = os.path.join(OUTPUT_PATH, "invalid_trips.csv")

valid_df.to_csv(valid_output, index=False)
invalid_df.to_csv(invalid_output, index=False)

summary = pd.DataFrame({
    "Total_Trips": [len(df)],
    "Valid_Trips": [len(valid_df)],
    "Invalid_Trips": [len(invalid_df)],
    "Validation_Rate_%": [len(valid_df) / len(df) * 100]
})

summary.to_csv(os.path.join(OUTPUT_PATH, "etl_summary.csv"), index=False)