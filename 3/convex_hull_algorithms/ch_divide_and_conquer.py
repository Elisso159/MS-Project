import numpy as np
import preprocess
import time
import math
import gc
import tracemalloc

def build_P1(df) -> np.ndarray: 
    return df[["trip_duration", "passenger_count"]].to_numpy(dtype=np.float64)

def cross(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0]) #returns positive if c is on the left of a->b and negative if it's on the right

def is_smaller(a, b):
    return a[0] < b[0] or (a[0] == b[0] and a[1] < b[1]) #true if a comes before point b, comparing x first and then y

def merge_hulls(left, right):
    n_left = len(left)
    n_right = len(right)

    if n_left <= 2 and n_right <= 2:
        total_points = left + right
        low = total_points[0]
        high = total_points[0]
        for point in total_points:
            if is_smaller(point, low):
                low = point
            if is_smaller(high, point):
                high = point
        is_collinear = True
        for point in total_points:
            if cross(low, high, point) != 0:
                is_collinear = False
        if is_collinear:
            return [low, high]
    #ia is the rightmost point of the left hull and ib is the leftmost point of the right hull
    ia = 0
    ib = 0
    for i in range(1, n_left):
        if is_smaller(left[ia], left[i]):
            ia = i
    for i in range(1, n_right):
        if is_smaller(right[i], right[ib]):
            ib = i
    #while the next point is above a->b, move a counter-clockwise and b clockwise (upper tangent)
    a = ia
    b = ib
    moved = True
    while moved:
        moved = False
        while cross(left[a], right[b], left[(a + 1) % n_left]) > 0:
            a = (a + 1) % n_left
            moved = True
        while cross(left[a], right[b], right[(b - 1 + n_right) % n_right]) > 0:
            b = (b - 1 + n_right) % n_right
            moved = True
    upperA = a
    upperB = b
    #while the next point is below a->b, move a clockwise and b counter-clockwise (lower tangent)
    a = ia
    b = ib
    moved = True
    while moved:
        moved = False
        while cross(left[a], right[b], left[(a - 1 + n_left) % n_left]) < 0:
            a = (a - 1 + n_left) % n_left
            moved = True
        while cross(left[a], right[b], right[(b + 1) % n_right]) < 0:
            b = (b + 1) % n_right
            moved = True
    lowerA = a
    lowerB = b

    merged = [left[upperA]]
    left_i = upperA
    while left_i != lowerA:
        left_i = (left_i + 1) % n_left
        merged.append(left[left_i]) #left hull from the upper tangent point to the lower tangent point
    merged.append(right[lowerB])
    right_i = lowerB
    while right_i != upperB:
        right_i = (right_i + 1) % n_right
        merged.append(right[right_i]) #right hull from the lower tangent point to the upper tangent point
    #remove from the final hull the points that are collinear with their neighbours
    m = len(merged)
    hull = []
    for k in range(m):
        if cross(merged[(k - 1 + m) % m], merged[k], merged[(k + 1) % m]) != 0:
            hull.append(merged[k])
    return hull
    
def build_hull(points, low, high): #returns the hull of points in counter-clockwise order
    if high - low == 1:
        return [points[low]]        
    #divide the points into two halves
    mid = (low + high) // 2
    return merge_hulls(build_hull(points, low, mid), build_hull(points, mid, high))

def divide_and_conquer(points):
    n = len(points)
    if n < 3:
        return []
    points = sorted(points) #sort the points by x (and by y if x is equal)
    hull = build_hull(points, 0, n)
    if len(hull) < 3:
        return []
    return hull

def test_divide_and_conquer(points):
    t0 = time.perf_counter()
    hull = divide_and_conquer(points)
    dt = time.perf_counter() - t0
    
    gc.collect()
    gc.disable()
    tracemalloc.start()
    base = tracemalloc.get_traced_memory()[0]
    hull2 = divide_and_conquer(points)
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
    print("Computing Convex Hull using Divide and Conquer...")
    for n in [len(P1_distinct)//10, len(P1_distinct)//5, len(P1_distinct)//2, len(P1_distinct)]:
        hull, dt, aux = test_divide_and_conquer(P1_distinct[:n])
        print(f"Number of points examined: {n} \tConvex Hull size: {len(hull)} \tTime = {dt:.3f}s \t\ttime/(n*logn) = {dt/(n*math.log(n)):.3e} \taux/n = {aux/n:.3f}")