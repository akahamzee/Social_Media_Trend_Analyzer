# DSA Structures Package
"""
This package contains custom Data Structure implementations used throughout
the Emotion-Based Social Media Trend Analyzer project.

Structures included:
- LinkedList: For dynamic post streaming
- HashTable: For emotion lexicon and hashtag frequency lookup
- Graph: For topic co-occurrence networks
- MaxHeap: For top trending topics
- Queue: For real-time event streaming
- SlidingWindow: For spike detection
"""

from .linked_list import LinkedList, Node
from .hash_table import HashTable
from .graph import Graph
from .heap import MaxHeap, MinHeap
from .queue_ds import Queue, CircularBuffer
from .sliding_window import SlidingWindow

__all__ = [
    'LinkedList', 'Node',
    'HashTable',
    'Graph',
    'MaxHeap', 'MinHeap',
    'Queue', 'CircularBuffer',
    'SlidingWindow'
]
