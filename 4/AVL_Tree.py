import numpy as np
from Line_Intersections import LineSegment
import sys

EPS = sys.float_info.epsilon * 1e2

class Node : 
    def __init__(self,seg : LineSegment):
        self.seg = seg
        self.right = None
        self.left = None
        self.height= 1

class Avl_Tree : 
    def __init__(self):
        self.root = None
        self.vert_X = -np.inf   # set vertical sweep line to start from -inf

    @staticmethod
    def _get_height(node : Node | None) -> int:
        return node.height if node else 0
    
    def _balance(self , node : Node)->int :
        return self._get_height(node.left) - self._get_height(node.right)

    def _set_height(self, node :Node):
        node.height = 1 + max(self._get_height(node.left), self._get_height(node.right))

    def _rrotate(self , z: Node) -> Node:
        y = z.left
        T3 = y.right

        y.right = z
        z.left = T3

        self._set_height(z)
        self._set_height(y)

        return y

    def _lrotate(self, z: Node) ->Node:
        y= z.right
        T2 = y.left

        y.left = z
        z.right = T2

        self._set_height(z)
        self._set_height(y)

        return y

    def _compare(self, seg1 : LineSegment , seg2: LineSegment , *, eps:float=EPS) -> int:
        if seg2.id ==seg1.id:
            return 0
        
        # find y1,y2 using interpolation
        y1= seg1.ln_interpolation(self.vert_X)
        y2= seg2.ln_interpolation(self.vert_X)
        m1 = seg1.get_slope()
        m2 = seg2.get_slope()

        if abs(y1-y2) > eps:
            return -1 if y1 < y2 else 1
        if abs(m1-m2) > eps:
            return  -1 if m1<m2 else 1
        return -1 if seg1.id < seg2.id else 1

    def insert(self , seg : LineSegment):
        self.root = self._insert(self.root , seg)

    def _insert(self , node : Node , seg : LineSegment) ->Node:
        if node is None : return Node(seg)

        cmp = self._compare(seg,node.seg)

        if cmp < 0 :
            node.left = self._insert(node.left , seg)
        elif cmp > 0 :
            node.right = self._insert(node.right , seg)
        else : return node

        self._set_height(node)

        return self._rebalance(node)


    def delete(self , seg : LineSegment):
        self.root = self._delete(self.root , seg)

    def _delete(self , node : Node , seg : LineSegment) ->Node:
        if node is None : return None

        cmp = self._compare(seg,node.seg)
        if cmp < 0 :
            node.left = self._delete(node.left , seg)
        elif cmp > 0 :
            node.right = self._delete(node.right , seg)
        else : 
            if node.left is None: return node.right
            if node.right is None : return node.left

            temp = self._min_node(node.right)
            node.seg = temp.seg
            node.right = self._delete(node.right , temp.seg)

        self._set_height(node)
        return self._rebalance(node)


    def _min_node(self,node : Node)->Node:
        while node.left is not None :
            node = node.left
        return node

    def _rebalance(self,node : Node)->Node : 
        bf  = self._balance(node)

        if bf > 1  :
            if node.left is not None and self._balance(node.left) < 0 :
                node.left = self._lrotate(node.left)
            return self._rrotate(node)
        if bf < -1:
            if node.right is not None and self._balance(node.right) > 0:
                node.right = self._rrotate(node.right)
            return self._lrotate(node)
        return node

    def get_neighbors(self, seg : LineSegment)->tuple[LineSegment , LineSegment]:
        curr = self.root
        pred = None
        succ = None
        while curr is not None :
            cmp = self._compare(seg , curr.seg)
            if cmp ==0 :
                if curr.left is not None:
                    temp = curr.left
                    while temp.right is not None:
                        temp = temp.right
                    pred = temp.seg
                if curr.right is not None:
                    temp = curr.right
                    while temp.left is not None:
                        temp = temp.left
                    succ = temp.seg
                break
            if cmp < 0 : 
                succ = curr.seg
                curr = curr.left
            else : 
                pred = curr.seg
                curr = curr.right

        return pred , succ