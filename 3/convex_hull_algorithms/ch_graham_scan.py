import numpy as np
import preprocess
import time
import math
import gc
import tracemalloc

def build_P1(df) -> np.ndarray: 
    return df[["trip_duration", "passenger_count"]].to_numpy(dtype=np.float64)

def orientation(p0, p1, p2):
    return (p0[0]*(p1[1]-p2[1])) + (p1[0]*(p2[1]-p0[1])) + (p2[0]*(p0[1]-p1[1])) #returns positive if the orientation of (p0, p1, p2) is counter-clockwise, negative if clockwise and 0 if collinear

def distSq(a, b):
    return (a[0]-b[0])**2 + (a[1]-b[1])**2

def graham_scan(points):
    n = len(points) 
    if n < 3:
        return []
    
    p0 = min(points, key=lambda p: (p[1], p[0]))  #p0 is the (leftmost) point with the lowest y-coordinate
    rest = [p for p in points if p!= p0]    #create a list of the points -p0
    rest.sort(key=lambda p: math.atan2(p[1] - p0[1], p[0] - p0[0])) #sort the rest of the points by polar angle with p0
    fixed = []  #list for tie repair, ordering the points with the same polar angle nearest-first (so as to keep the farthest after the pops)  
    i = 0
    while i < len(rest):
        j = i
        while j + 1 < len(rest) and orientation(p0, rest[i], rest[j+1]) == 0:
            j += 1
        run = rest[i:j + 1]
        if j > i:
            run.sort(key=lambda p: distSq(p0, p))
        fixed.extend(run)
        i = j + 1

    stack = [p0, fixed[0]]
    for q in fixed[1:]:
        while len(stack) > 1 and orientation(stack[-2], stack[-1], q) <= 0:
            stack.pop() #pop the last point from the stack if we turn clockwise to reach it
        stack.append(q)
        
    if len(stack) < 3:
        return []

    return stack

def test_graham_scan(points):
    t0 = time.perf_counter()
    hull = graham_scan(points)
    dt = time.perf_counter() - t0
    
    gc.collect()
    gc.disable()
    tracemalloc.start()
    base = tracemalloc.get_traced_memory()[0]
    hull2 = graham_scan(points)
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
    print("Computing Convex Hull using Graham Scan...")
    for n in [len(P1_distinct)//10, len(P1_distinct)//5, len(P1_distinct)//2, len(P1_distinct)]:
        hull, dt, aux = test_graham_scan(P1_distinct[:n])
        print(f"Number of points examined: {n} \tConvex Hull size: {len(hull)} \tTime = {dt:.3f}s \t\ttime/(n*logn) = {dt/(n*math.log(n)):.3e} \taux/n = {aux/n:.3f}")