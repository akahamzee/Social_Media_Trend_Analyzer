"""
Hash Table Implementation for Emotion Lexicon and Hashtag Frequencies

This module implements a custom hash table data structure used for:
- O(1) average lookup of emotion words in lexicons
- Tracking hashtag frequencies efficiently
- Fast keyword-to-emotion mapping

Time Complexity:
    - Insert: O(1) average, O(n) worst case
    - Lookup: O(1) average, O(n) worst case
    - Delete: O(1) average, O(n) worst case

Space Complexity: O(n) where n is the number of key-value pairs

Collision Handling: Separate Chaining with Linked Lists
"""

from typing import Any, Optional, List, Tuple, Iterator
import hashlib


class HashNode:
    """
    A node in the hash table's chain (for collision handling).
    
    Attributes:
        key: The key for this entry
        value: The value associated with the key
        next: Reference to next node in the chain
    """
    
    def __init__(self, key: Any, value: Any):
        self.key = key
        self.value = value
        self.next: Optional['HashNode'] = None
    
    def __repr__(self) -> str:
        return f"HashNode({self.key}: {self.value})"


class HashTable:
    """
    A hash table implementation with separate chaining for collision resolution.
    
    This data structure is used in the project for:
    1. Emotion lexicon storage (word -> emotion scores)
    2. Hashtag frequency tracking
    3. Fast lookups for preprocessing (stopwords, emoji mappings)
    
    Attributes:
        capacity: Number of buckets in the hash table
        size: Number of key-value pairs stored
        load_factor_threshold: Threshold for resizing
    """
    
    DEFAULT_CAPACITY = 1024
    LOAD_FACTOR_THRESHOLD = 0.75
    
    def __init__(self, capacity: int = DEFAULT_CAPACITY):
        """
        Initialize the hash table.
        
        Args:
            capacity: Initial number of buckets
        """
        self.capacity = capacity
        self._size = 0
        self._buckets: List[Optional[HashNode]] = [None] * capacity
        self.load_factor_threshold = self.LOAD_FACTOR_THRESHOLD
    
    @property
    def size(self) -> int:
        """Return the number of key-value pairs."""
        return self._size
    
    @property
    def load_factor(self) -> float:
        """Return the current load factor."""
        return self._size / self.capacity
    
    def _hash(self, key: Any) -> int:
        """
        Compute the hash value for a key.
        
        Uses Python's built-in hash for most types,
        with MD5 for strings to ensure better distribution.
        
        Args:
            key: The key to hash
            
        Returns:
            Bucket index for this key
        """
        if isinstance(key, str):
            # Use MD5 for strings for better distribution
            hash_bytes = hashlib.md5(key.encode()).digest()
            hash_value = int.from_bytes(hash_bytes[:8], byteorder='big')
        else:
            hash_value = hash(key)
        
        return abs(hash_value) % self.capacity
    
    def _resize(self) -> None:
        """
        Resize the hash table when load factor exceeds threshold.
        
        Doubles the capacity and rehashes all entries.
        Time Complexity: O(n)
        """
        old_buckets = self._buckets
        self.capacity *= 2
        self._buckets = [None] * self.capacity
        self._size = 0
        
        # Rehash all entries
        for bucket in old_buckets:
            current = bucket
            while current:
                self.put(current.key, current.value)
                current = current.next
    
    def put(self, key: Any, value: Any) -> None:
        """
        Insert or update a key-value pair.
        
        Time Complexity: O(1) average
        
        Args:
            key: The key to insert
            value: The value to associate with the key
        """
        # Check if resize is needed
        if self.load_factor >= self.load_factor_threshold:
            self._resize()
        
        index = self._hash(key)
        
        # Check if key already exists in chain
        current = self._buckets[index]
        while current:
            if current.key == key:
                current.value = value  # Update existing
                return
            current = current.next
        
        # Insert new node at head of chain
        new_node = HashNode(key, value)
        new_node.next = self._buckets[index]
        self._buckets[index] = new_node
        self._size += 1
    
    def get(self, key: Any, default: Any = None) -> Any:
        """
        Retrieve the value for a key.
        
        Time Complexity: O(1) average
        
        Args:
            key: The key to look up
            default: Value to return if key not found
            
        Returns:
            The value associated with the key, or default
        """
        index = self._hash(key)
        current = self._buckets[index]
        
        while current:
            if current.key == key:
                return current.value
            current = current.next
        
        return default
    
    def remove(self, key: Any) -> Optional[Any]:
        """
        Remove a key-value pair.
        
        Time Complexity: O(1) average
        
        Args:
            key: The key to remove
            
        Returns:
            The removed value, or None if key not found
        """
        index = self._hash(key)
        current = self._buckets[index]
        prev = None
        
        while current:
            if current.key == key:
                if prev:
                    prev.next = current.next
                else:
                    self._buckets[index] = current.next
                self._size -= 1
                return current.value
            prev = current
            current = current.next
        
        return None
    
    def contains(self, key: Any) -> bool:
        """Check if a key exists in the hash table."""
        index = self._hash(key)
        current = self._buckets[index]
        
        while current:
            if current.key == key:
                return True
            current = current.next
        
        return False
    
    def keys(self) -> List[Any]:
        """Return all keys in the hash table."""
        result = []
        for bucket in self._buckets:
            current = bucket
            while current:
                result.append(current.key)
                current = current.next
        return result
    
    def values(self) -> List[Any]:
        """Return all values in the hash table."""
        result = []
        for bucket in self._buckets:
            current = bucket
            while current:
                result.append(current.value)
                current = current.next
        return result
    
    def items(self) -> List[Tuple[Any, Any]]:
        """Return all key-value pairs as a list of tuples."""
        result = []
        for bucket in self._buckets:
            current = bucket
            while current:
                result.append((current.key, current.value))
                current = current.next
        return result
    
    def clear(self) -> None:
        """Remove all entries from the hash table."""
        self._buckets = [None] * self.capacity
        self._size = 0
    
    def increment(self, key: Any, amount: int = 1) -> int:
        """
        Increment the value for a key (useful for frequency counting).
        
        Args:
            key: The key to increment
            amount: Amount to increment by
            
        Returns:
            The new value after incrementing
        """
        current_value = self.get(key, 0)
        new_value = current_value + amount
        self.put(key, new_value)
        return new_value
    
    def get_top_k(self, k: int) -> List[Tuple[Any, Any]]:
        """
        Get the top k entries by value (assumes numeric values).
        
        Useful for finding top trending hashtags.
        
        Args:
            k: Number of top entries to return
            
        Returns:
            List of (key, value) tuples sorted by value descending
        """
        all_items = self.items()
        sorted_items = sorted(all_items, key=lambda x: x[1], reverse=True)
        return sorted_items[:k]
    
    def __setitem__(self, key: Any, value: Any) -> None:
        """Allow dictionary-style assignment."""
        self.put(key, value)
    
    def __getitem__(self, key: Any) -> Any:
        """Allow dictionary-style access."""
        value = self.get(key)
        if value is None and not self.contains(key):
            raise KeyError(key)
        return value
    
    def __delitem__(self, key: Any) -> None:
        """Allow dictionary-style deletion."""
        if not self.contains(key):
            raise KeyError(key)
        self.remove(key)
    
    def __contains__(self, key: Any) -> bool:
        """Support 'in' operator."""
        return self.contains(key)
    
    def __len__(self) -> int:
        """Return the number of entries."""
        return self._size
    
    def __iter__(self) -> Iterator[Any]:
        """Iterate over keys."""
        for bucket in self._buckets:
            current = bucket
            while current:
                yield current.key
                current = current.next
    
    def __repr__(self) -> str:
        items = [f"{k}: {v}" for k, v in self.items()]
        preview = ', '.join(items[:10])
        suffix = '...' if len(items) > 10 else ''
        return f"HashTable({{{preview}{suffix}}})"


class FrequencyCounter(HashTable):
    """
    Specialized hash table for counting frequencies.
    
    Extends HashTable with frequency-specific operations.
    Used for counting hashtag occurrences.
    """
    
    def __init__(self, capacity: int = HashTable.DEFAULT_CAPACITY):
        super().__init__(capacity)
    
    def count(self, key: Any) -> None:
        """Increment the count for a key by 1."""
        self.increment(key, 1)
    
    def get_count(self, key: Any) -> int:
        """Get the count for a key (0 if not present)."""
        return self.get(key, 0)
    
    def most_common(self, n: Optional[int] = None) -> List[Tuple[Any, int]]:
        """
        Return the n most common elements and their counts.
        
        Args:
            n: Number of elements to return (None for all)
            
        Returns:
            List of (element, count) tuples
        """
        items = self.items()
        sorted_items = sorted(items, key=lambda x: x[1], reverse=True)
        return sorted_items[:n] if n else sorted_items
