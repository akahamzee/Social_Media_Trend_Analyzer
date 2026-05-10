"""
Tests for DSA Structures.
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from dsa_structures.linked_list import LinkedList, DoublyLinkedList
from dsa_structures.hash_table import HashTable, FrequencyCounter
from dsa_structures.graph import Graph
from dsa_structures.heap import MaxHeap, MinHeap
from dsa_structures.queue_ds import Queue, CircularBuffer
from dsa_structures.sliding_window import SlidingWindow, CountSlidingWindow


class TestLinkedList:
    """Tests for LinkedList implementation."""
    
    def test_insert_at_head(self):
        ll = LinkedList()
        ll.insert_at_head(1)
        ll.insert_at_head(2)
        ll.insert_at_head(3)
        assert ll.to_list() == [3, 2, 1]
    
    def test_insert_at_tail(self):
        ll = LinkedList()
        ll.insert_at_tail(1)
        ll.insert_at_tail(2)
        ll.insert_at_tail(3)
        assert ll.to_list() == [1, 2, 3]
    
    def test_delete_at_head(self):
        ll = LinkedList()
        ll.append(1)
        ll.append(2)
        ll.append(3)
        assert ll.delete_at_head() == 1
        assert ll.to_list() == [2, 3]
    
    def test_size(self):
        ll = LinkedList()
        assert ll.size == 0
        ll.append(1)
        ll.append(2)
        assert ll.size == 2
    
    def test_search(self):
        ll = LinkedList()
        ll.append("hello")
        ll.append("world")
        assert ll.search("world") is not None
        assert ll.search("foo") is None
    
    def test_iteration(self):
        ll = LinkedList()
        ll.append(1)
        ll.append(2)
        ll.append(3)
        items = list(ll)
        assert items == [1, 2, 3]


class TestHashTable:
    """Tests for HashTable implementation."""
    
    def test_put_and_get(self):
        ht = HashTable()
        ht.put("key1", "value1")
        ht.put("key2", "value2")
        assert ht.get("key1") == "value1"
        assert ht.get("key2") == "value2"
    
    def test_update(self):
        ht = HashTable()
        ht.put("key", "old")
        ht.put("key", "new")
        assert ht.get("key") == "new"
    
    def test_remove(self):
        ht = HashTable()
        ht.put("key", "value")
        assert ht.remove("key") == "value"
        assert ht.get("key") is None
    
    def test_contains(self):
        ht = HashTable()
        ht.put("key", "value")
        assert ht.contains("key")
        assert not ht.contains("other")
    
    def test_increment(self):
        ht = HashTable()
        ht.increment("count")
        ht.increment("count")
        ht.increment("count", 5)
        assert ht.get("count") == 7
    
    def test_dictionary_operations(self):
        ht = HashTable()
        ht["key"] = "value"
        assert ht["key"] == "value"
        assert "key" in ht


class TestFrequencyCounter:
    """Tests for FrequencyCounter."""
    
    def test_count(self):
        fc = FrequencyCounter()
        fc.count("a")
        fc.count("a")
        fc.count("b")
        assert fc.get_count("a") == 2
        assert fc.get_count("b") == 1
    
    def test_most_common(self):
        fc = FrequencyCounter()
        fc.count("a")
        fc.count("a")
        fc.count("a")
        fc.count("b")
        fc.count("b")
        fc.count("c")
        result = fc.most_common(2)
        assert result[0] == ("a", 3)
        assert result[1] == ("b", 2)


class TestGraph:
    """Tests for Graph implementation."""
    
    def test_add_vertex(self):
        g = Graph()
        g.add_vertex("A")
        g.add_vertex("B")
        assert g.vertex_count == 2
    
    def test_add_edge(self):
        g = Graph()
        g.add_edge("A", "B")
        assert g.has_edge("A", "B")
        assert g.has_edge("B", "A")  # Undirected
    
    def test_directed_graph(self):
        g = Graph(directed=True)
        g.add_edge("A", "B")
        assert g.has_edge("A", "B")
        assert not g.has_edge("B", "A")
    
    def test_bfs(self):
        g = Graph()
        g.add_edge("A", "B")
        g.add_edge("B", "C")
        g.add_edge("A", "D")
        result = g.bfs("A")
        assert "A" in result
        assert "B" in result
        assert "C" in result
        assert "D" in result
    
    def test_dfs(self):
        g = Graph()
        g.add_edge("A", "B")
        g.add_edge("B", "C")
        result = g.dfs("A")
        assert result == ["A", "B", "C"]
    
    def test_connected_components(self):
        g = Graph()
        g.add_edge("A", "B")
        g.add_edge("C", "D")
        components = g.find_connected_components()
        assert len(components) == 2


class TestHeap:
    """Tests for Heap implementations."""
    
    def test_max_heap_push_pop(self):
        heap = MaxHeap()
        heap.push(3, "three")
        heap.push(1, "one")
        heap.push(5, "five")
        heap.push(2, "two")
        
        assert heap.pop() == (5, "five")
        assert heap.pop() == (3, "three")
    
    def test_max_heap_peek(self):
        heap = MaxHeap()
        heap.push(10, "ten")
        heap.push(20, "twenty")
        assert heap.peek() == (20, "twenty")
        assert len(heap) == 2  # Peek doesn't remove
    
    def test_get_top_k(self):
        heap = MaxHeap()
        for i in range(10):
            heap.push(i, f"item{i}")
        
        top3 = heap.get_top_k(3)
        assert len(top3) == 3
        assert top3[0] == (9, "item9")
    
    def test_min_heap(self):
        heap = MinHeap()
        heap.push(3, "three")
        heap.push(1, "one")
        heap.push(5, "five")
        
        assert heap.pop() == (1, "one")
        assert heap.pop() == (3, "three")


class TestQueue:
    """Tests for Queue implementations."""
    
    def test_enqueue_dequeue(self):
        q = Queue()
        q.enqueue(1)
        q.enqueue(2)
        q.enqueue(3)
        assert q.dequeue() == 1
        assert q.dequeue() == 2
    
    def test_max_size(self):
        q = Queue(max_size=2)
        assert q.enqueue(1) == True
        assert q.enqueue(2) == True
        assert q.enqueue(3) == False  # Full
    
    def test_circular_buffer(self):
        cb = CircularBuffer(3)
        cb.push(1)
        cb.push(2)
        cb.push(3)
        evicted = cb.push(4)  # Should evict 1
        assert evicted == 1
        assert cb.to_list() == [2, 3, 4]


class TestSlidingWindow:
    """Tests for SlidingWindow."""
    
    def test_count_sliding_window(self):
        sw = CountSlidingWindow(3)
        sw.add(1)
        sw.add(2)
        sw.add(3)
        sw.add(4)  # Evicts 1
        assert sw.get_items() == [2, 3, 4]
    
    def test_get_mean(self):
        sw = CountSlidingWindow(3)
        sw.add(2)
        sw.add(4)
        sw.add(6)
        assert sw.get_mean() == 4.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
