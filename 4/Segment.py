import sys
import numpy as np

EPS = sys.float_info.epsilon * 1e2

class Point : 
    def  __init__(self, x: float , y: float):
        self.x = x
        self.y = y

class LineSegment :
    def __init__(self,p1 : Point , p2 : Point , id : int):
        self.left , self.right = self._order_p(p1,p2)   # get left and right edges of the segment
        self.id = id

    @staticmethod
    def _order_p(p1:Point , p2 : Point , *, eps : float=EPS)->tuple[Point , Point]:
        """order points 1) based on x-axis 2) based on y-axis"""

        if abs(p1.x - p2.x) > eps:
            return (p1,p2) if p1.x - p2.x < 0 else (p2,p1)
        if abs(p1.y - p2.y) > eps :
            return (p1,p2) if p1.y - p2.y < 0 else (p2,p1)
        return (p1,p2)

    def ln_interpolation(self, x : float , *, eps : float=EPS) ->float :
        """"1st order interpolation to find y at a x value"""
        
        l = self.right.x - self.left.x
        if abs(l) < eps :   # line is almost vertical 
            return self.left.y
        return self.left.y + ((x-self.left.x)/l) * (self.right.y - self.left.y)

    def get_slope(self , *,eps : float=EPS)->float:
        """get the slope of the segment"""

        dx = self.right.x - self.left.x
        if abs(dx) < eps:   # close to vertical line
            return np.inf
        return (self.right.y - self.left.y) / dx