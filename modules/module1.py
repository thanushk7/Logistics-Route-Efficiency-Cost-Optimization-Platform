import pandas as pd
import os 
path=os.getcwd()
filepath= os.path.join(path,"datas","raw")
fuel=os.path.join(filepath,"fuel_data.csv")
route=os.path.join(filepath,"route_logs.csv")
gps=os.path.join(filepath,"gps_data.json")



apd=pd.read_csv(fuel)
pl=pd.read_csv(route)
gp=pd.read_json(gps)
print("Original Dimension of fuel Data")
print(apd.shape)
print(apd.tail())
print("Original Dimension of route Logs")
print(pl.shape)
print(pl.head())
print("Original Dimension of gps Data")
print(gp.shape)
print(gp.head())
