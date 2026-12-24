import sys
from Line_Intersections import LineSegment

EPS = sys.float_info.epsilon * 1e2

class Event: 
    def __init__(self , x : float, y: float ,type: int , seg1 : LineSegment , seg2 : LineSegment | None = None):
        self.x = x 
        self.y =y
        self.type = type
        self.seg1= seg1
        self.seg2 = seg2

    def __lt__(self, other , *, eps : float=EPS)->bool:
        """for the min-heap order 1) order by x-values ,
            2) order by y-values ,
            3) last if all previous are asymptotically equall sort by event type(right , intersection point, left)"""

        if abs(self.x - other.x) > eps :
            return self.x < other.x
        if abs(self.y - other.y) > eps :
            return self.y < other.y
        return self.type < other.type


        
