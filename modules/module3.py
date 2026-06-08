import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "datas", "processed")

input_file = os.path.join(DATA_PATH, "cleaned_logistics_data.csv")

df = pd.read_csv(input_file)

print("Creating Dimension Tables...")

dim_vehicle = df[["Vehicle_ID"]].drop_duplicates().reset_index(drop=True)
dim_vehicle["Vehicle_Type"] = "Truck"
dim_vehicle["Capacity"] = 1000
dim_vehicle["Fuel_Type"] = "Diesel"

dim_driver = df[["Driver_ID"]].drop_duplicates().reset_index(drop=True)
dim_driver["Driver_Name"] = dim_driver["Driver_ID"]
dim_driver["Experience_Years"] = 5
dim_driver["License_Type"] = "Heavy"

dim_route = df[["Origin", "Destination", "Distance_km"]].drop_duplicates().reset_index(drop=True)
dim_route["Route_ID"] = dim_route.index + 1

def classify_distance(d):
    if d < 100:
        return "Short"
    elif d < 300:
        return "Medium"
    else:
        return "Long"

dim_route["Route_Category"] = dim_route["Distance_km"].apply(classify_distance)

df = pd.merge(df, dim_route, on=["Origin", "Destination", "Distance_km"], how="left")

df["Start_Time"] = pd.to_datetime(df["Start_Time"])

dim_time = df[["Start_Time"]].drop_duplicates().reset_index(drop=True)
dim_time["Time_ID"] = dim_time.index + 1
dim_time["Date"] = dim_time["Start_Time"].dt.date
dim_time["Day"] = dim_time["Start_Time"].dt.day
dim_time["Month"] = dim_time["Start_Time"].dt.month
dim_time["Year"] = dim_time["Start_Time"].dt.year
dim_time["Weekday"] = dim_time["Start_Time"].dt.day_name()

df = pd.merge(df, dim_time, on="Start_Time", how="left")

print("Creating Fact Table...")

fact_trips = df[[
    "Trip_ID",
    "Vehicle_ID",
    "Driver_ID",
    "Route_ID",
    "Time_ID",
    "Distance_km",
    "Fuel_Consumed_L",
    "Fuel_Cost",
    "Avg_Speed",
    "Cost_per_KM"
]]

OUTPUT_PATH = os.path.join(BASE_DIR, "datas", "model")
os.makedirs(OUTPUT_PATH, exist_ok=True)

dim_vehicle.to_csv(os.path.join(OUTPUT_PATH, "dim_vehicle.csv"), index=False)
dim_driver.to_csv(os.path.join(OUTPUT_PATH, "dim_driver.csv"), index=False)
dim_route.to_csv(os.path.join(OUTPUT_PATH, "dim_route.csv"), index=False)
dim_time.to_csv(os.path.join(OUTPUT_PATH, "dim_time.csv"), index=False)
fact_trips.to_csv(os.path.join(OUTPUT_PATH, "fact_trips.csv"), index=False)

print("Star Schema Created Successfully!")
print("Files saved in:", OUTPUT_PATH)