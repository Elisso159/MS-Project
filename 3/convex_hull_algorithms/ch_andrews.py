import numpy as np
import preprocess
import time
import math
import gc
import tracemalloc

def build_P1(df) -> np.ndarray: 
    return df[["trip_duration", "passenger_count"]].to_numpy(dtype=np.float64)

def cross(a, b, c):
    return (b[0] - a[0])*(c[1] - a[1]) - (b[1] - a[1])*(c[0] - a[0]) #returns positive if c is on the left of a->b and negative if it's on the right

def andrews_algorithm(points):
    n = len(points)
    if n < 3:
        return []
    points = sorted(points) #sort the points by x (and by y if x is equal)

    lower_hull = []
    upper_hull = []

    for point in points:
        while len(lower_hull) >= 2 and cross(lower_hull[-2], lower_hull[-1], point) <= 0:
            lower_hull.pop() #remove the last point of the set if it is NOT on the left of the line formed by the two previous points 
        lower_hull.append(point)

    for point in reversed(points):
        while len(upper_hull) >= 2 and cross(upper_hull[-2], upper_hull[-1], point) <= 0:
            upper_hull.pop()
        upper_hull.append(point)
    #concatenate the two hulls (omitting the last point of each as it is included in the other hull)
    return lower_hull[:-1] + upper_hull[:-1]

def test_andrews_algorithm(points):
    t0 = time.perf_counter()
    hull = andrews_algorithm(points)
    dt = time.perf_counter() - t0
    
    gc.collect()
    gc.disable()
    tracemalloc.start()
    base = tracemalloc.get_traced_memory()[0]
    hull2 = andrews_algorithm(points)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    gc.enable()
    aux = peak - base

    return hull, dt, aux


if __name__ == "__main__":
    P1 = build_P1(preprocess.df)
    print("Data loading done")
    P1_distinct = list(dict.fromkeys(map(tuple, P1)))
    print("Data deduplication done")
    print("Computing Convex Hull using Andrew's Algorithm...")
    for n in [len(P1_distinct)//10, len(P1_distinct)//5, len(P1_distinct)//2, len(P1_distinct)]:
        hull, dt, aux = test_andrews_algorithm(P1_distinct[:n])
        print(f"Number of points examined: {n} \tConvex Hull size {len(hull)} \tTime = {dt:.3f}s \t\ttime/(n*logn) = {dt/(n*math.log(n)):.3e} \taux/n = {aux/n:.3f}")
