import numpy as np
import preprocess
import pandas as pd
import time
import gc
import tracemalloc
import math

def build_P2(df) -> np.ndarray:
    df["trip_distance_proxy"] = haversine_distance(
        df["pickup_latitude"].to_numpy(),
        df["pickup_longitude"].to_numpy(),
        df["dropoff_latitude"].to_numpy(),
        df["dropoff_longitude"].to_numpy()
    )
    return df[["trip_duration", "trip_distance_proxy"]].to_numpy(dtype=np.float64)

def haversine_distance(lat1, lon1, lat2, lon2):
    earth_radius = 6371.0
    lat1, lon1, lat2, lon2 = np.radians([lat1, lon1, lat2, lon2])
    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1
    a = ( np.sin(delta_lat/2)**2 + np.cos(lat1)*np.cos(lat2)*np.sin(delta_lon/2)**2)
    c = 2*np.arcsin(np.sqrt(np.clip(a, 0, 1)))
    return earth_radius*c

def skyline_sort(points):
    points = sorted(points, key=lambda p: (p[0], -p[1])) #sort by trip_duration ascending and trip_distance_proxy descending 
    skyline = []
    max_distance = float("-inf")
    for p in points:
        if p[1] > max_distance:
            skyline.append(p)
            max_distance = p[1]
    return skyline

def test_skyline_sort(points):
    t0 = time.perf_counter()
    skyline = skyline_sort(points)
    dt = time.perf_counter() - t0
    
    gc.collect()
    gc.disable()
    tracemalloc.start()
    base = tracemalloc.get_traced_memory()[0]
    skyline2 = skyline_sort(points)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    gc.enable()
    aux = peak - base
    return skyline, dt, aux



if __name__ == "__main__":
    P2 = build_P2(preprocess.df)
    P2_distinct = list(dict.fromkeys(map(tuple, P2)))
    for n in [len(P2_distinct)//10, len(P2_distinct)//5, len(P2_distinct)//2, len(P2_distinct)]:
        skyline, dt, aux = test_skyline_sort(P2_distinct[:n])
        print(f"number of points = {n:8d} \tnumber of skyline points = {len(skyline):3d} \ttime = {dt:10.3f}s \ttime/(n*logn) = {dt/(n*math.log(n)):.3e} \taux/n = {aux/n:.2f}B")


    #skyline, dt, aux = test_skyline_sort(P2_distinct)
    #print(f"number of points = {len(P2_distinct):8d} \tnumber of skyline points = {len(skyline):3d} \ttime = {dt:10.3f}s")