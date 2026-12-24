import sys
import numpy as np
from Segment import Point,LineSegment
from Min_Heap import Min_Heap
from AVL_Tree import Avl_Tree
from Event import Event

EPS = sys.float_info.epsilon * 1e5

EVENT_R = 2
EVENT_INT = 1
EVENT_L = 0

def orientation(p1:Point , p2 :Point , p3 : Point , eps : float=EPS)->int:
    """orientation between p1p2 (vector p2-p1) , p1p3(vector p3-p1)
        0 : collinear 
        1 : vec p1p2 below vec p1p3 (anticlockwise)
        -1 : vec p1p3 below vec p1p2 (clockwise) """
    
    val = (p2.x - p1.x) * (p3.y - p1.y) - (p2.y - p1.y) * (p3.x - p1.x)
    if abs(val) <= eps:
        return 0
    return 1 if val > 0 else -1

def onSegment(p1: Point, p2: Point, p3: Point, eps: float = EPS) -> bool:
    """MBR with points p1,p3 and p2 is the requested point"""

    return (p2.x >= min(p1.x, p3.x) - eps and p2.x <= max(p1.x, p3.x) + eps and p2.y >= min(p1.y, p3.y) - eps and p2.y <= max(p1.y, p3.y) + eps)


def seg_intersection(line1: LineSegment,line2: LineSegment,eps: float = EPS) -> bool:
    """find if line1,line2 intersect"""

    points = [[line1.left, line1.right] ,       # (p11, p12)
            [line2.left, line2.right]]          # (p21, p22)
    
    orientations = np.zeros((2, 2), dtype=int)
 
    for i in range(2):
        for j in range(2):
            orientations[i, j] = orientation(
                points[i][0], points[i][1], points[1 - i][j], eps=eps
            )

    if orientations[0, 0] * orientations[0, 1] <= -1 and orientations[1, 0] * orientations[1, 1] <= -1:
        return True
    if orientations[0, 0] == 0 and onSegment(points[0][0], points[1][0], points[0][1], eps=eps):
        return True
    if orientations[0, 1] == 0 and onSegment(points[0][0], points[1][1], points[0][1], eps=eps):
        return True
    if orientations[1, 0] == 0 and onSegment(points[1][0], points[0][0], points[1][1], eps=eps):
        return True
    if orientations[1, 1] == 0 and onSegment(points[1][0], points[0][1], points[1][1], eps=eps):
        return True

    return False

def find_intersect_p(line1: LineSegment,line2: LineSegment,eps: float = EPS) -> Point | None:
    x11, y11 = line1.left.x, line1.left.y
    x12, y12 = line1.right.x, line1.right.y
    x21, y21 = line2.left.x, line2.left.y
    x22, y22 = line2.right.x, line2.right.y

    denom = (x21 - x22) * (y12 - y11) - (y22 - y21) * (x11 - x12)
    if abs(denom) > eps:
        x = ((x21 - x22) * (y12 * x11 - y11 * x12) - (x11 - x12) * (x21 * y22 - y21 * x22)) / denom
        y = ((x21 * y22 - y21 * x22) * (y12 - y11) - (y22 - y21) * (y12 * x11 - x12 * y11)) / denom
        return Point(x, y)

    for pt in (line1.left, line1.right, line2.left, line2.right):
        if onSegment(line1.left, pt, line1.right, eps=eps) and onSegment(
            line2.left, pt, line2.right, eps=eps
        ):
            return Point(pt.x, pt.y)

    return None


def bf_n_segm_intersection(segments: list[LineSegment],eps: float = EPS) -> tuple[list[Point], list[tuple[LineSegment, LineSegment]] , int]:
    intersect_p: list[Point] = []
    intersect_seg: list[tuple[LineSegment, LineSegment]] = []
    oper = 0
    for i in range(len(segments)):
        for j in range(i + 1, len(segments)):
            oper += 1
            if seg_intersection(segments[i], segments[j], eps=eps):
                point = find_intersect_p(segments[i], segments[j], eps=eps)
                if point is not None:
                    intersect_p.append(point)
                    intersect_seg.append((segments[i], segments[j]))

    return intersect_p, intersect_seg , oper

def handle_event(seg1 : LineSegment , seg2 : LineSegment , x : float , found : set ,scheduled : set, queue : Min_Heap ,*, eps : float=EPS)->int:
    pt =None
    if  seg1 is None or seg2 is None or seg1.id == seg2.id: return 0

    pair = (min(seg1.id , seg2.id) , max(seg1.id , seg2.id))
    if pair in found or pair in scheduled: return 0

    if seg_intersection(seg1, seg2):
        pt = find_intersect_p(seg1,seg2)

    if pt is not None and pt.x >= x -eps:
        scheduled.add(pair)
        queue.push(Event(pt.x , pt.y , EVENT_INT , seg1 , seg2))
        return 1

    return 0 

def sweep_line(segments: list[LineSegment] ,eps: float = EPS) -> tuple[list[Point], list[tuple[LineSegment, LineSegment]] , int]:
    oper = 0
    event_queue = Min_Heap()
    active_set = Avl_Tree()
    found_pairs = set()
    scheduled = set()

    for seg in segments:
        event_queue.push(Event(seg.left.x, seg.left.y, EVENT_L, seg))
        event_queue.push(Event(seg.right.x, seg.right.y, EVENT_R, seg))

    while not event_queue.is_empty():
        ev = event_queue.pop()

        if ev.type == EVENT_L:
            active_set.vert_X = ev.x
            active_set.insert(ev.seg1)
            below, above = active_set.get_neighbors(ev.seg1)
            oper += handle_event(below, ev.seg1, ev.x,found_pairs,scheduled , event_queue)
            oper += handle_event(ev.seg1, above, ev.x , found_pairs,scheduled , event_queue)

        elif ev.type == EVENT_R:
            active_set.vert_X = ev.x
            below, above = active_set.get_neighbors(ev.seg1)
            active_set.delete(ev.seg1)
            oper += handle_event(below, above, ev.x , found_pairs,scheduled , event_queue)

        elif ev.type == EVENT_INT:
            s1, s2 = ev.seg1, ev.seg2
            assert s2 is not None
            pair = (min(s1.id, s2.id), max(s1.id, s2.id))
            found_pairs.add(pair)

            # Evaluate at the intersection x first to locate/delete both segments,
            # then advance slightly past ev.x to re-insert in swapped vertical order.
            delta = max(eps * 10.0, 1e-9)
            active_set.vert_X = ev.x
            active_set.delete(s1)
            active_set.delete(s2)

            active_set.vert_X = ev.x + delta
            active_set.insert(s1)
            active_set.insert(s2)

            b1, a1 = active_set.get_neighbors(s1)
            b2, a2 = active_set.get_neighbors(s2)
            oper += handle_event(b1, s1, ev.x , found_pairs,scheduled , event_queue)
            oper += handle_event(s1, a1, ev.x , found_pairs,scheduled , event_queue)
            oper += handle_event(b2, s2, ev.x , found_pairs,scheduled , event_queue)
            oper +=handle_event(s2, a2, ev.x , found_pairs,scheduled , event_queue)

    # Reconstruct outside the while loop
    seg_by_id = {seg.id: seg for seg in segments}
    intersect_p: list[Point] = []
    intersect_seg: list[tuple[LineSegment, LineSegment]] = []

    for ia, ib in sorted(found_pairs):
        s1, s2 = seg_by_id[ia], seg_by_id[ib]
        pt = find_intersect_p(s1, s2, eps=eps)
        if pt is not None:
            intersect_p.append(pt)
            intersect_seg.append((s1, s2))

    # stats.found_pairs = len(found_pairs)
    # stats.avl_operations = active_set.avl_operations
    # stats.heap_push = event_queue.push_oper
    # stats.heap_pop = event_queue.pop_oper

    return intersect_p, intersect_seg , oper
