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

def dominates(p, q):
    return (p[0] <= q[0] and p[1] >= q[1] and (p[0] < q[0] or p[1] > q[1])) #returns true if p dominates q

def skyline_dc_recursive(points, start, end):
    if end - start <= 1:
        return points[start:end]
    mid = (start + end)//2
    left = skyline_dc_recursive(points, start, mid)
    right = skyline_dc_recursive(points, mid, end)

    left_result = [p for p in left if not any(dominates(q, p) for q in right)]
    right_result = [p for p in right if not any(dominates(q, p) for q in left)]

    return left_result + right_result

def skyline_dc(points):
    sorted_points = sorted(points, key=lambda p: (p[0], -p[1]))
    return skyline_dc_recursive(sorted_points, 0, len(sorted_points))

def test_skyline_dc(points):
    t0 = time.perf_counter()
    skyline = skyline_dc(points)
    dt = time.perf_counter() - t0
    
    gc.collect()
    gc.disable()
    tracemalloc.start()
    base = tracemalloc.get_traced_memory()[0]
    skyline2 = skyline_dc(points)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    gc.enable()
    aux = peak - base
    return skyline, dt, aux



if __name__ == "__main__":
    P2 = build_P2(preprocess.df)
    print("Data loading done")
    P2_distinct = list(dict.fromkeys(map(tuple, P2)))
    print("Data deduplication done")
    print("Computing Skyline using Basic D&C...")
    for n in [len(P2_distinct)//10, len(P2_distinct)//5, len(P2_distinct)//2, len(P2_distinct)]:
        skyline, dt, aux = test_skyline_dc(P2_distinct[:n])
        print(f"Number of points examined: {n} \tSkyline size: {len(skyline)} \tTime = {dt:.3f}s \t\ttime/(n*logn) = {dt/(n*math.log(n)):.3e} \taux/n = {aux/n:.3f}")