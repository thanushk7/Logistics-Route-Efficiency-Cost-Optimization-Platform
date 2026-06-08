import pandas as pd
import numpy as np
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT_PATH = os.path.join(BASE_DIR, "datas", "scoring")
OUTPUT_PATH = os.path.join(BASE_DIR, "datas", "optimization")

os.makedirs(OUTPUT_PATH, exist_ok=True)

input_file = os.path.join(INPUT_PATH, "route_scored_trips.csv")

df = pd.read_csv(input_file)

df["Simulated_Speed"] = df["Avg_Speed"] * np.random.uniform(0.9, 1.1, len(df))
df["Simulated_Fuel"] = df["Fuel_Consumed_L"] * np.random.uniform(0.9, 1.1, len(df))

df["Simulated_Time"] = df["Distance_km"] / df["Simulated_Speed"]
df["Simulated_Cost"] = df["Simulated_Fuel"] * (df["Fuel_Cost"] / df["Fuel_Consumed_L"])

df["Optimization_Score"] = (
    0.4 * (1 / df["Simulated_Cost"]) +
    0.3 * (1 / df["Simulated_Time"]) +
    0.3 * (1 / df["Simulated_Fuel"])
)

df["Optimization_Score"] = 100 * (df["Optimization_Score"] / df["Optimization_Score"].max())

best_routes = df.sort_values(by="Optimization_Score", ascending=False) \
                .groupby(["Origin", "Destination"]) \
                .first() \
                .reset_index()

df.to_csv(os.path.join(OUTPUT_PATH, "simulated_routes.csv"), index=False)
best_routes.to_csv(os.path.join(OUTPUT_PATH, "best_routes.csv"), index=False)

print("Route Optimization Simulation Completed Successfully!")
print("Output saved in:", OUTPUT_PATH)