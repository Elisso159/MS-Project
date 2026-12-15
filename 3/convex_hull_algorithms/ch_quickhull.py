import numpy as np
import preprocess
import time
import math
import gc
import tracemalloc

def build_P1(df) -> np.ndarray: 
    return df[["trip_duration", "passenger_count"]].to_numpy(dtype=np.float64)

def dist_from_line(p1, p2, p):
    return (p[1] - p1[1])*(p2[0] - p1[0]) - (p2[1] - p1[1])*(p[0] - p1[0]) #distance of p from the line p1->p2

def find_hull(points, p1, p2): #find the points on the ch for a given set of points on one side of the line p1->p2
    if not points:
        return []
    farthest_point = None #the point farthest from the line p1->p2
    max_dist = 0.0
    max_projection = -float("inf")

    for point in points:
        dist = abs(dist_from_line(p1, p2, point))
        if dist == 0:
            continue
        if dist > max_dist:
            max_dist = dist
            farthest_point = point
        elif dist == max_dist: #in case of a tie on the distance, take the point farther along the line p1->p2
            projection = (point[0] - p1[0])*(p2[0] - p1[0]) + (point[1] - p1[1])*(p2[1] - p1[1])
            if projection > max_projection:
                max_projection = projection
                farthest_point = point

    if farthest_point is None:
        return []

    hull = [farthest_point] #the farthest point is part of the hull
    #partition the points into new sets
    points_above_p1_fp = []
    for point in points:
        if dist_from_line(p1, farthest_point, point) > 0:
            points_above_p1_fp.append(point)
    
    points_above_fp_p2 = []
    for point in points:
        if dist_from_line(farthest_point, p2, point) > 0:
            points_above_fp_p2.append(point)

    #recurse on the new sets of points
    hull_left = find_hull(points_above_p1_fp, p1, farthest_point)
    hull_right = find_hull(points_above_fp_p2, farthest_point, p2)

    return hull_left + hull + hull_right


def quickhull(points):
    if len(points) < 3:
        return []
    
    a = min(points) #the leftmost point
    b = max(points) #the rightmost point

    #partition the rest of the points into two sets
    points_above = []
    points_below = []

    for point in points:
        if np.array_equal(point, a) or np.array_equal(point, b):
            continue
        side = dist_from_line(a, b, point)
        if side > 0:
            points_above.append(point)
        elif side < 0:
            points_below.append(point)

    #recursively find the hull of the upper and lower parts
    hull_above = find_hull(points_above, a, b)
    hull_below = find_hull(points_below, b, a)

    return [a] + hull_above + [b] + hull_below

def test_quickhull(points):
    t0 = time.perf_counter()
    hull = quickhull(points)
    dt = time.perf_counter() - t0
    
    gc.collect()
    gc.disable()
    tracemalloc.start()
    base = tracemalloc.get_traced_memory()[0]
    hull2 = quickhull(points)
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
    print("Computing Convex Hull using Quickhull...")
    for n in [len(P1_distinct)//10, len(P1_distinct)//5, len(P1_distinct)//2, len(P1_distinct)]:
        hull, dt, aux = test_quickhull(P1_distinct[:n])
        print(f"Number of points examined: {n} \tConvex Hull size: {len(hull)} \tTime = {dt:.3f}s \t\ttime/(n*logn) = {dt/(n*math.log(n)):.3e} \taux/n = {aux/n:.3f}")