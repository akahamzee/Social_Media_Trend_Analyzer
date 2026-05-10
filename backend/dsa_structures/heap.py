"""
Heap Implementation for Top Trending Topics

Time Complexity: Insert O(log n), Extract O(log n), Peek O(1)
Space Complexity: O(n)
"""

from typing import Any, List, Optional, Tuple
from dataclasses import dataclass, field


@dataclass(order=True)
class HeapItem:
    """Wrapper for heap items with priority."""
    priority: float
    item: Any = field(compare=False)


class MaxHeap:
    """Max-heap for finding top-k trending hashtags."""
    
    def __init__(self, items: Optional[List[Tuple[float, Any]]] = None):
        self._heap: List[HeapItem] = []
        if items:
            self._heap = [HeapItem(priority=p, item=i) for p, i in items]
            self._build_heap()
    
    def _parent(self, i: int) -> int:
        return (i - 1) // 2
    
    def _left(self, i: int) -> int:
        return 2 * i + 1
    
    def _right(self, i: int) -> int:
        return 2 * i + 2
    
    def _swap(self, i: int, j: int) -> None:
        self._heap[i], self._heap[j] = self._heap[j], self._heap[i]
    
    def _sift_up(self, idx: int) -> None:
        while idx > 0:
            parent = self._parent(idx)
            if self._heap[idx].priority > self._heap[parent].priority:
                self._swap(idx, parent)
                idx = parent
            else:
                break
    
    def _sift_down(self, idx: int) -> None:
        size = len(self._heap)
        while True:
            largest = idx
            left, right = self._left(idx), self._right(idx)
            if left < size and self._heap[left].priority > self._heap[largest].priority:
                largest = left
            if right < size and self._heap[right].priority > self._heap[largest].priority:
                largest = right
            if largest != idx:
                self._swap(idx, largest)
                idx = largest
            else:
                break
    
    def _build_heap(self) -> None:
        for i in range(len(self._heap) // 2 - 1, -1, -1):
            self._sift_down(i)
    
    def push(self, priority: float, item: Any) -> None:
        self._heap.append(HeapItem(priority=priority, item=item))
        self._sift_up(len(self._heap) - 1)
    
    def pop(self) -> Optional[Tuple[float, Any]]:
        if not self._heap:
            return None
        max_item = self._heap[0]
        last = self._heap.pop()
        if self._heap:
            self._heap[0] = last
            self._sift_down(0)
        return (max_item.priority, max_item.item)
    
    def peek(self) -> Optional[Tuple[float, Any]]:
        if not self._heap:
            return None
        return (self._heap[0].priority, self._heap[0].item)
    
    def get_top_k(self, k: int) -> List[Tuple[float, Any]]:
        temp = MaxHeap()
        temp._heap = self._heap.copy()
        result = []
        for _ in range(min(k, len(temp._heap))):
            item = temp.pop()
            if item:
                result.append(item)
        return result
    
    def is_empty(self) -> bool:
        return len(self._heap) == 0
    
    def __len__(self) -> int:
        return len(self._heap)


class MinHeap:
    """Min-heap implementation."""
    
    def __init__(self):
        self._heap: List[HeapItem] = []
    
    def _parent(self, i: int) -> int:
        return (i - 1) // 2
    
    def _left(self, i: int) -> int:
        return 2 * i + 1
    
    def _right(self, i: int) -> int:
        return 2 * i + 2
    
    def _swap(self, i: int, j: int) -> None:
        self._heap[i], self._heap[j] = self._heap[j], self._heap[i]
    
    def _sift_up(self, idx: int) -> None:
        while idx > 0:
            parent = self._parent(idx)
            if self._heap[idx].priority < self._heap[parent].priority:
                self._swap(idx, parent)
                idx = parent
            else:
                break
    
    def _sift_down(self, idx: int) -> None:
        size = len(self._heap)
        while True:
            smallest = idx
            left, right = self._left(idx), self._right(idx)
            if left < size and self._heap[left].priority < self._heap[smallest].priority:
                smallest = left
            if right < size and self._heap[right].priority < self._heap[smallest].priority:
                smallest = right
            if smallest != idx:
                self._swap(idx, smallest)
                idx = smallest
            else:
                break
    
    def push(self, priority: float, item: Any) -> None:
        self._heap.append(HeapItem(priority=priority, item=item))
        self._sift_up(len(self._heap) - 1)
    
    def pop(self) -> Optional[Tuple[float, Any]]:
        if not self._heap:
            return None
        min_item = self._heap[0]
        last = self._heap.pop()
        if self._heap:
            self._heap[0] = last
            self._sift_down(0)
        return (min_item.priority, min_item.item)
    
    def peek(self) -> Optional[Tuple[float, Any]]:
        if not self._heap:
            return None
        return (self._heap[0].priority, self._heap[0].item)
    
    def __len__(self) -> int:
        return len(self._heap)
