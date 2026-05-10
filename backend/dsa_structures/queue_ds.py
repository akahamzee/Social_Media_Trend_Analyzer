"""
Queue and Circular Buffer for Real-Time Event Streaming

Used for streaming social media posts in real-time.
Time Complexity: Enqueue O(1), Dequeue O(1)
"""

from typing import Any, Optional, List, Iterator
from datetime import datetime


class Queue:
    """Standard queue using list with deque-like operations."""
    
    def __init__(self, max_size: Optional[int] = None):
        self._items: List[Any] = []
        self.max_size = max_size
    
    def enqueue(self, item: Any) -> bool:
        if self.max_size and len(self._items) >= self.max_size:
            return False
        self._items.append(item)
        return True
    
    def dequeue(self) -> Optional[Any]:
        if self.is_empty():
            return None
        return self._items.pop(0)
    
    def peek(self) -> Optional[Any]:
        if self.is_empty():
            return None
        return self._items[0]
    
    def is_empty(self) -> bool:
        return len(self._items) == 0
    
    def is_full(self) -> bool:
        if self.max_size is None:
            return False
        return len(self._items) >= self.max_size
    
    def size(self) -> int:
        return len(self._items)
    
    def clear(self) -> None:
        self._items.clear()
    
    def to_list(self) -> List[Any]:
        return self._items.copy()
    
    def __len__(self) -> int:
        return len(self._items)
    
    def __iter__(self) -> Iterator[Any]:
        return iter(self._items)


class CircularBuffer:
    """Fixed-size circular buffer for sliding window operations."""
    
    def __init__(self, capacity: int):
        self.capacity = capacity
        self._buffer: List[Optional[Any]] = [None] * capacity
        self._head = 0
        self._tail = 0
        self._size = 0
    
    def push(self, item: Any) -> Optional[Any]:
        """Add item, returns evicted item if buffer was full."""
        evicted = None
        if self._size == self.capacity:
            evicted = self._buffer[self._head]
            self._head = (self._head + 1) % self.capacity
        else:
            self._size += 1
        
        self._buffer[self._tail] = item
        self._tail = (self._tail + 1) % self.capacity
        return evicted
    
    def pop(self) -> Optional[Any]:
        """Remove and return oldest item."""
        if self._size == 0:
            return None
        item = self._buffer[self._head]
        self._buffer[self._head] = None
        self._head = (self._head + 1) % self.capacity
        self._size -= 1
        return item
    
    def peek(self) -> Optional[Any]:
        if self._size == 0:
            return None
        return self._buffer[self._head]
    
    def is_empty(self) -> bool:
        return self._size == 0
    
    def is_full(self) -> bool:
        return self._size == self.capacity
    
    def size(self) -> int:
        return self._size
    
    def to_list(self) -> List[Any]:
        result = []
        idx = self._head
        for _ in range(self._size):
            result.append(self._buffer[idx])
            idx = (idx + 1) % self.capacity
        return result
    
    def __len__(self) -> int:
        return self._size
    
    def __iter__(self) -> Iterator[Any]:
        idx = self._head
        for _ in range(self._size):
            yield self._buffer[idx]
            idx = (idx + 1) % self.capacity


class TimestampedQueue(Queue):
    """Queue that tracks timestamps for time-based operations."""
    
    def __init__(self, max_size: Optional[int] = None):
        super().__init__(max_size)
        self._timestamps: List[datetime] = []
    
    def enqueue(self, item: Any, timestamp: Optional[datetime] = None) -> bool:
        if self.max_size and len(self._items) >= self.max_size:
            return False
        self._items.append(item)
        self._timestamps.append(timestamp or datetime.now())
        return True
    
    def dequeue(self) -> Optional[tuple]:
        if self.is_empty():
            return None
        item = self._items.pop(0)
        timestamp = self._timestamps.pop(0)
        return (item, timestamp)
    
    def get_items_since(self, since: datetime) -> List[Any]:
        result = []
        for item, ts in zip(self._items, self._timestamps):
            if ts >= since:
                result.append(item)
        return result
