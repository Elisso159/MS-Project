import numpy as np
import preprocess
import time
import math
import gc
import tracemalloc

def build_P1(df) -> np.ndarray: 
    return df[["trip_duration", "passenger_count"]].to_numpy(dtype=np.float64)

def cross(a, b, c):
    return (b[0] - a[0])*(c[1] - a[1]) - (b[1] - a[1])*(c[0] - a[0])

def distSq(a, b):
    return (a[0]-b[0])**2 + (a[1]-b[1])**2

def _graham_hull(Q):
    if len(Q) < 3:
        return sorted(Q, key=lambda q: (q[1], q[0]))
    p0 = min(Q, key=lambda q: (q[1], q[0]))
    rest = sorted((q for q in Q if q != p0), key=lambda q: (math.atan2(q[1]-p0[1], q[0]-p0[0]), distSq(p0, q)))
    st = [p0, rest[0]]
    for q in rest[1:]:
        while len(st) > 1 and cross(st[-2], st[-1], q) <= 0:
            st.pop()
        st.append(q)
    if len(st) < 3:
        return []
    return st

def _tangent_linear(C, p):
    best = 0
    for i in range(1, len(C)):
        o = cross(p, C[best], C[i])
        if o < 0 or (o == 0 and distSq(p, C[i]) > distSq(p, C[best])):
            best = i
    return best

def _valley(C, p, lo, hi):
    while lo < hi:
        mid = (lo + hi)//2
        if cross(p, C[mid], C[mid + 1]) < 0:
            lo = mid + 1
        else:
            hi = mid
    return lo

def _peak(C, p, lo, hi):
    while lo < hi:
        mid = (lo + hi) // 2
        if cross(p, C[mid], C[mid + 1]) > 0:
            lo = mid + 1
        else:
            hi = mid
    return lo

def _tangent_index(C, p):
    m = len(C)
    if m <= 2:
        return _tangent_linear(C, p)
    f_first = cross(p, C[0], C[1])
    f_last = cross(p, C[m-1], C[0])
    if f_first >= 0 and f_last < 0:
        t = 0
    elif f_first < 0 and f_last > 0:
        t = _valley(C, p, 0, m - 1)
    elif f_first >= 0:
        hi = m - 2 if f_last == 0 else m - 1
        lo = 0
        hi2 = hi
        while lo < hi2:
            mid = (lo + hi2 + 1)//2
            if cross(p, C[0], C[mid]) >= 0:
                lo = mid
            else:
                hi2 = mid - 1
        peak = _peak(C, p, 0, lo)
        t = _valley(C, p, peak, m - 1)
    else:
        lo = 1
        hi2 = m - 1
        while lo < hi2:
            mid = (lo + hi2 + 1)//2
            if cross(p, C[0], C[mid]) < 0:
                lo = mid
            else:
                hi2 = mid - 1
        t = _valley(C, p, 0, lo)
    nxt = (t + 1) % m
    if cross(p, C[t], C[nxt]) == 0 and distSq(p, C[nxt]) > distSq(p, C[t]):
        t = nxt
    return t

def _chan_attempt(pts, p1, m):
    n = len(pts)
    K = math.ceil(n/m)
    hulls = []
    for k in range(K):
        Q = pts[k*m:(k+1)*m]
        H = _graham_hull(Q)
        if not H:
            H = [min(Q, key=lambda q: (q[1], q[0])), max(Q, key=lambda q: (q[1], q[0]))]
        hulls.append(H)
    cur_k = next((k for k, H in enumerate(hulls) if H[0] == p1), 0)
    cur_i = 0
    C = [p1]
    p = p1
    for _ in range(m):
        best = None
        best_k = -1
        best_i = -1
        for k, H in enumerate(hulls):
            if k == cur_k:
                j = (cur_i + 1) % len(H)
            else:
                j = _tangent_index(H, p)
            q = H[j]
            if best is None:
                best = q
                best_k = k
                best_i = j
                continue
            o = cross(p, best, q)
            if o < 0 or (o == 0 and distSq(p, q) > distSq(p, best)):
                best = q
                best_k = k
                best_i = j
        if best == p1:
            return C
        C.append(best)
        p = best
        cur_k = best_k
        cur_i = best_i
    return None

def chans_algorithm(P):
    pts = list(map(tuple, P))
    n = len(pts)
    if n < 3:
        return []
    p1 = min(pts, key=lambda q: (q[1], q[0]))
    m = 2
    while True:
        C = _chan_attempt(pts, p1, min(n, m))
        if C is not None:
            return C
        if m >= n:
            return []
        m = m*m

def test_chans_algorithm(points):
    t0 = time.perf_counter()
    hull = chans_algorithm(points)
    dt = time.perf_counter() - t0
    
    gc.collect()
    gc.disable()
    tracemalloc.start()
    base = tracemalloc.get_traced_memory()[0]
    hull2 = chans_algorithm(points)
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
    print("Computing Convex Hull using Chan's Algorithm...")
    for n in [len(P1_distinct)//10, len(P1_distinct)//5, len(P1_distinct)//2, len(P1_distinct)]:
        hull, dt, aux = test_chans_algorithm(P1_distinct[:n])
        h = len(hull)
        O = n * math.log(h) if h > 1 else n
        print(f"Number of points examined: {n} \tConvex Hull size: {h} \tTime = {dt:.3f}s \t\ttime/(n*logh) = {dt/O:.3e} \taux/n = {aux/n:.3f}")
