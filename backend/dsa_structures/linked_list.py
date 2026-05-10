"""
Linked List Implementation for Dynamic Post Streaming

This module implements a singly linked list data structure used for:
- Dynamically storing and streaming social media posts
- Efficient insertion and deletion at head/tail
- Sequential traversal of posts for processing

Time Complexity:
    - Insert at head: O(1)
    - Insert at tail: O(1) with tail pointer
    - Delete at head: O(1)
    - Search: O(n)
    - Traverse: O(n)

Space Complexity: O(n) where n is the number of nodes
"""

from typing import Any, Optional, Iterator, List
from datetime import datetime


class Node:
    """
    A node in the linked list containing post data.
    
    Attributes:
        data: The post data stored in this node
        next: Reference to the next node in the list
        timestamp: When this node was created
    """
    
    def __init__(self, data: Any, timestamp: Optional[datetime] = None):
        """
        Initialize a new node.
        
        Args:
            data: The data to store in this node
            timestamp: Optional timestamp for the node
        """
        self.data = data
        self.next: Optional['Node'] = None
        self.timestamp = timestamp or datetime.now()
    
    def __repr__(self) -> str:
        return f"Node(data={self.data}, timestamp={self.timestamp})"


class LinkedList:
    """
    A singly linked list implementation for post streaming.
    
    This data structure is used in the project for:
    1. Storing incoming social media posts in a stream
    2. Maintaining order of posts for sequential processing
    3. Efficient memory usage with dynamic sizing
    
    Attributes:
        head: First node in the list
        tail: Last node in the list
        size: Number of nodes in the list
    """
    
    def __init__(self):
        """Initialize an empty linked list."""
        self.head: Optional[Node] = None
        self.tail: Optional[Node] = None
        self._size: int = 0
    
    @property
    def size(self) -> int:
        """Return the number of nodes in the list."""
        return self._size
    
    def is_empty(self) -> bool:
        """Check if the list is empty."""
        return self._size == 0
    
    def insert_at_head(self, data: Any) -> Node:
        """
        Insert a new node at the head of the list.
        
        Time Complexity: O(1)
        
        Args:
            data: The data to insert
            
        Returns:
            The newly created node
        """
        new_node = Node(data)
        
        if self.is_empty():
            self.head = new_node
            self.tail = new_node
        else:
            new_node.next = self.head
            self.head = new_node
        
        self._size += 1
        return new_node
    
    def insert_at_tail(self, data: Any) -> Node:
        """
        Insert a new node at the tail of the list.
        
        Time Complexity: O(1)
        
        Args:
            data: The data to insert
            
        Returns:
            The newly created node
        """
        new_node = Node(data)
        
        if self.is_empty():
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        
        self._size += 1
        return new_node
    
    def append(self, data: Any) -> Node:
        """Alias for insert_at_tail."""
        return self.insert_at_tail(data)
    
    def delete_at_head(self) -> Optional[Any]:
        """
        Delete and return the head node's data.
        
        Time Complexity: O(1)
        
        Returns:
            The data from the deleted node, or None if list is empty
        """
        if self.is_empty():
            return None
        
        data = self.head.data
        self.head = self.head.next
        
        if self.head is None:
            self.tail = None
        
        self._size -= 1
        return data
    
    def pop_front(self) -> Optional[Any]:
        """Alias for delete_at_head."""
        return self.delete_at_head()
    
    def peek_front(self) -> Optional[Any]:
        """
        Return the head node's data without removing it.
        
        Returns:
            The data from the head node, or None if list is empty
        """
        if self.is_empty():
            return None
        return self.head.data
    
    def peek_back(self) -> Optional[Any]:
        """
        Return the tail node's data without removing it.
        
        Returns:
            The data from the tail node, or None if list is empty
        """
        if self.is_empty():
            return None
        return self.tail.data
    
    def search(self, data: Any) -> Optional[Node]:
        """
        Search for a node containing the given data.
        
        Time Complexity: O(n)
        
        Args:
            data: The data to search for
            
        Returns:
            The node containing the data, or None if not found
        """
        current = self.head
        while current:
            if current.data == data:
                return current
            current = current.next
        return None
    
    def contains(self, data: Any) -> bool:
        """Check if the list contains the given data."""
        return self.search(data) is not None
    
    def to_list(self) -> List[Any]:
        """
        Convert the linked list to a Python list.
        
        Returns:
            A list containing all node data
        """
        result = []
        current = self.head
        while current:
            result.append(current.data)
            current = current.next
        return result
    
    def clear(self) -> None:
        """Remove all nodes from the list."""
        self.head = None
        self.tail = None
        self._size = 0
    
    def __iter__(self) -> Iterator[Any]:
        """Iterate over the list data."""
        current = self.head
        while current:
            yield current.data
            current = current.next
    
    def __len__(self) -> int:
        """Return the size of the list."""
        return self._size
    
    def __repr__(self) -> str:
        items = []
        current = self.head
        while current:
            items.append(repr(current.data))
            current = current.next
        return f"LinkedList([{' -> '.join(items)}])"
    
    def __bool__(self) -> bool:
        """Return True if the list is not empty."""
        return not self.is_empty()


class DoublyNode:
    """
    A node for doubly linked list with previous and next pointers.
    """
    
    def __init__(self, data: Any, timestamp: Optional[datetime] = None):
        self.data = data
        self.prev: Optional['DoublyNode'] = None
        self.next: Optional['DoublyNode'] = None
        self.timestamp = timestamp or datetime.now()


class DoublyLinkedList:
    """
    A doubly linked list implementation for bidirectional traversal.
    
    Useful for:
    - Accessing posts from both ends efficiently
    - LRU cache implementations
    - Sliding window operations
    """
    
    def __init__(self):
        """Initialize an empty doubly linked list."""
        self.head: Optional[DoublyNode] = None
        self.tail: Optional[DoublyNode] = None
        self._size: int = 0
    
    @property
    def size(self) -> int:
        return self._size
    
    def is_empty(self) -> bool:
        return self._size == 0
    
    def insert_at_head(self, data: Any) -> DoublyNode:
        """Insert at the head of the list. O(1)"""
        new_node = DoublyNode(data)
        
        if self.is_empty():
            self.head = new_node
            self.tail = new_node
        else:
            new_node.next = self.head
            self.head.prev = new_node
            self.head = new_node
        
        self._size += 1
        return new_node
    
    def insert_at_tail(self, data: Any) -> DoublyNode:
        """Insert at the tail of the list. O(1)"""
        new_node = DoublyNode(data)
        
        if self.is_empty():
            self.head = new_node
            self.tail = new_node
        else:
            new_node.prev = self.tail
            self.tail.next = new_node
            self.tail = new_node
        
        self._size += 1
        return new_node
    
    def delete_at_head(self) -> Optional[Any]:
        """Delete from head. O(1)"""
        if self.is_empty():
            return None
        
        data = self.head.data
        
        if self.head == self.tail:
            self.head = None
            self.tail = None
        else:
            self.head = self.head.next
            self.head.prev = None
        
        self._size -= 1
        return data
    
    def delete_at_tail(self) -> Optional[Any]:
        """Delete from tail. O(1)"""
        if self.is_empty():
            return None
        
        data = self.tail.data
        
        if self.head == self.tail:
            self.head = None
            self.tail = None
        else:
            self.tail = self.tail.prev
            self.tail.next = None
        
        self._size -= 1
        return data
    
    def to_list(self) -> List[Any]:
        """Convert to Python list."""
        result = []
        current = self.head
        while current:
            result.append(current.data)
            current = current.next
        return result
    
    def to_list_reverse(self) -> List[Any]:
        """Convert to Python list in reverse order."""
        result = []
        current = self.tail
        while current:
            result.append(current.data)
            current = current.prev
        return result
    
    def __len__(self) -> int:
        return self._size
    
    def __iter__(self) -> Iterator[Any]:
        current = self.head
        while current:
            yield current.data
            current = current.next
