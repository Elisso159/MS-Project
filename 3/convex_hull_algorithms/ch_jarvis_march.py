import numpy as np
import preprocess
import time
import gc
import tracemalloc

def build_P1(df) -> np.ndarray: 
    return df[["trip_duration", "passenger_count"]].to_numpy(dtype=np.float64)

def cross(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0]) #returns positive if c is on the left of a->b and negative if it's on the right

def distSq(a, b):
    return (a[0]-b[0])**2 + (a[1]-b[1])**2

def jarvis_march(points):
    n = len(points)
    if n < 3:
        return []

    #find the leftmost point
    start = 0
    for i in range(1, n):
        if points[i][0] < points[start][0] or (points[i][0] == points[start][0] and points[i][1] < points[start][1]):
            start = i
    hull = []
    p = start

    while True:
        hull.append(points[p])
        q = (p + 1) % n #take any other point to check for the next ch corner
        for r in range(n):
            c = cross(points[p], points[q], points[r])
            if c < 0:
                q = r
            elif c == 0 and distSq(points[p], points[r]) > distSq(points[p], points[q]):
                q = r
        p = q
        if p == start:
            break

    if len(hull) < 3:
        return []
    return hull

def test_jarvis_march(points):
    t0 = time.perf_counter()
    hull = jarvis_march(points)
    dt = time.perf_counter() - t0
    
    gc.collect()
    gc.disable()
    tracemalloc.start()
    base = tracemalloc.get_traced_memory()[0]
    hull2 = jarvis_march(points)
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
    print("Computing Convex Hull using Jarvis March...")
    for n in [len(P1_distinct)//10, len(P1_distinct)//5, len(P1_distinct)//2, len(P1_distinct)]:
        hull, dt, aux = test_jarvis_march(P1_distinct[:n])
        print(f"Number of points examined: {n} \tConvex Hull size: {len(hull)} \tTime = {dt:.3f}s \t\time/(n*h) = {dt/(n*len(hull)):.3e} \taux/h = {aux/len(hull):.3f}")