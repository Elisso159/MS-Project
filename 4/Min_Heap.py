import sys
import Event

EPS = sys.float_info.epsilon * 1e2

class Min_Heap : 
    def __init__(self):
        self.heap = []

    def is_empty(self) -> bool:
        return len(self.heap) ==0

    def push(self , event: Event):
        self.heap.append(event)
        self._shift_up(len(self.heap) - 1)

    def _shift_up(self ,idx : int):
        while idx > 0:
            parent = (idx -1) // 2
            if self.heap[idx] < self.heap[parent]:
                self.heap[parent] , self.heap[idx] = self.heap[idx], self.heap[parent]
                idx = parent
            else: break

    def pop(self)->Event :
        root = self.heap[0]
        last= self.heap.pop()
        if self.heap:
            self.heap[0] = last
            self._shift_down(0)
        return root

    def _shift_down(self , idx : int) :
         n = len(self.heap)
         while True : 
            smallest = idx
            left_c = 2 * idx + 1
            right_c = left_c + 1
            if left_c < n and self.heap[left_c] < self.heap[smallest]:
                smallest = left_c
            if right_c < n and self.heap[right_c] < self.heap[smallest]:
                smallest = right_c
            if smallest != idx :
                self.heap[idx] , self.heap[smallest] = self.heap[smallest] , self.heap[idx]
                idx =smallest
            else : break