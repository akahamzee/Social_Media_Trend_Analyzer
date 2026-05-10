"""
Multi-Domain Trend Tracker for detecting trends across all domains.

Extends the existing hashtag tracker with:
- Food trends
- Fashion trends
- Meme format trends
- Lifestyle topic trends
- Extended emotional spikes

DSA Used:
- Hash Tables: Frequency counting per domain
- Priority Queues (MaxHeap): Top-K trend extraction
- Graph: Content similarity network
- Sliding Windows: Spike detection
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, field

from dsa_structures.hash_table import HashTable, FrequencyCounter
from dsa_structures.heap import MaxHeap
from dsa_structures.graph import Graph
from dsa_structures.sliding_window import CountSlidingWindow, SlidingWindow


@dataclass
class DomainTrend:
    """Represents a trend in a specific domain."""
    domain: str
    category: str
    count: int
    velocity: float
    spike_detected: bool
    first_seen: datetime
    last_seen: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'domain': self.domain,
            'category': self.category,
            'count': self.count,
            'velocity': round(self.velocity, 4),
            'spike_detected': self.spike_detected,
            'first_seen': self.first_seen.isoformat(),
            'last_seen': self.last_seen.isoformat()
        }


class MultiDomainTracker:
    """
    Tracks trends across multiple domains.
    
    Integrates with existing HashtagTracker while adding
    support for food, fashion, meme, lifestyle, and emotion trends.
    """
    
    DOMAINS = ['fashion', 'food', 'meme', 'lifestyle', 'emotion', 'entertainment', 'sports', 'politics']
    
    def __init__(self, window_size: int = 100, spike_threshold: float = 2.0):
        """
        Initialize multi-domain tracker.
        
        Args:
            window_size: Size of sliding window for trend detection
            spike_threshold: Z-score threshold for spike detection
        """
        self.window_size = window_size
        self.spike_threshold = spike_threshold
        
        # Frequency counters per domain - Hash Tables
        self.domain_counters: Dict[str, FrequencyCounter] = {}
        for domain in self.DOMAINS:
            self.domain_counters[domain] = FrequencyCounter()
        
        # Metadata storage - Hash Tables
        self.metadata = HashTable()  # category -> metadata
        
        # Sliding windows for spike detection per domain
        self.domain_windows: Dict[str, Dict[str, CountSlidingWindow]] = {}
        for domain in self.DOMAINS:
            self.domain_windows[domain] = {}
        
        # Co-occurrence graph for content similarity
        self.similarity_graph = Graph(directed=False)
        
        # Overall statistics
        self.total_observations = 0
    
    def track(self, domain: str, category: str, 
              timestamp: Optional[datetime] = None) -> int:
        """
        Track a category occurrence in a domain.
        
        Args:
            domain: One of fashion, food, meme, lifestyle, emotion
            category: Category within the domain
            timestamp: When observed
            
        Returns:
            Updated count for this category
        """
        if domain not in self.DOMAINS:
            return 0
        
        timestamp = timestamp or datetime.now()
        category_lower = category.lower()
        
        # Update frequency counter - O(1)
        new_count = self.domain_counters[domain].increment(category_lower)
        self.total_observations += 1
        
        # Update metadata
        meta_key = f"{domain}:{category_lower}"
        meta = self.metadata.get(meta_key)
        if meta is None:
            meta = {
                'first_seen': timestamp,
                'last_seen': timestamp,
                'timestamps': []
            }
        meta['last_seen'] = timestamp
        meta['timestamps'].append(timestamp)
        if len(meta['timestamps']) > 100:
            meta['timestamps'] = meta['timestamps'][-100:]
        self.metadata.put(meta_key, meta)
        
        # Update sliding window for spike detection
        if category_lower not in self.domain_windows[domain]:
            self.domain_windows[domain][category_lower] = CountSlidingWindow(
                self.window_size)
        self.domain_windows[domain][category_lower].add(1)
        
        return new_count
    
    def track_batch(self, domain: str, categories: List[str]) -> Dict[str, int]:
        """Track multiple categories at once."""
        results = {}
        for category in categories:
            results[category] = self.track(domain, category)
        return results
    
    def track_cooccurrence(self, items: List[Tuple[str, str]]) -> None:
        """
        Track co-occurrence of multiple items.
        
        Updates similarity graph edges.
        
        Args:
            items: List of (domain, category) tuples that appeared together
        """
        for i, (domain1, cat1) in enumerate(items):
            node1 = f"{domain1}:{cat1.lower()}"
            self.similarity_graph.add_vertex(node1)
            
            for domain2, cat2 in items[i+1:]:
                node2 = f"{domain2}:{cat2.lower()}"
                self.similarity_graph.add_vertex(node2)
                
                # Increment edge weight
                current = self.similarity_graph.get_edge_weight(node1, node2) or 0
                self.similarity_graph.add_edge(node1, node2, current + 1)
    
    def detect_spike(self, domain: str, category: str) -> Tuple[bool, float]:
        """
        Detect if category is experiencing a spike.
        
        Uses sliding window and z-score calculation.
        
        Returns:
            Tuple of (is_spike, z_score)
        """
        category_lower = category.lower()
        
        if domain not in self.domain_windows:
            return False, 0.0
        
        window = self.domain_windows[domain].get(category_lower)
        if window is None:
            return False, 0.0
        
        items = window.get_items()
        if len(items) < 10:
            return False, 0.0
        
        # Calculate statistics
        mean = sum(items) / len(items)
        if mean == 0:
            return False, 0.0
        
        variance = sum((x - mean) ** 2 for x in items) / len(items)
        std = variance ** 0.5 if variance > 0 else 1
        
        # Recent activity (last 10%)
        recent = items[-max(len(items)//10, 1):]
        recent_mean = sum(recent) / len(recent)
        
        # Z-score
        z_score = (recent_mean - mean) / std if std > 0 else 0
        
        is_spike = z_score > self.spike_threshold
        return is_spike, z_score
    
    def get_trending(self, domain: str, top_k: int = 10,
                     use_velocity: bool = False) -> List[DomainTrend]:
        """
        Get trending items in a domain using MaxHeap.
        
        Time Complexity: O(n log k)
        
        Args:
            domain: Domain to get trends for
            top_k: Number of top items
            use_velocity: Rank by velocity instead of count
            
        Returns:
            List of DomainTrend objects
        """
        if domain not in self.DOMAINS:
            return []
        
        counter = self.domain_counters[domain]
        heap = MaxHeap()
        
        for category in counter:
            count = counter.get_count(category)
            meta = self.metadata.get(f"{domain}:{category}", {})
            
            if use_velocity:
                velocity = self._calculate_velocity(domain, category)
                score = velocity
            else:
                score = count
            
            heap.push(score, category)
        
        # Extract top-K
        trends = []
        for score, category in heap.get_top_k(top_k):
            meta = self.metadata.get(f"{domain}:{category}", {})
            is_spike, _ = self.detect_spike(domain, category)
            
            trends.append(DomainTrend(
                domain=domain,
                category=category,
                count=counter.get_count(category),
                velocity=self._calculate_velocity(domain, category),
                spike_detected=is_spike,
                first_seen=meta.get('first_seen', datetime.now()),
                last_seen=meta.get('last_seen', datetime.now())
            ))
        
        return trends
    
    def get_all_trending(self, top_k_per_domain: int = 5) -> Dict[str, List[DomainTrend]]:
        """Get trending items across all domains."""
        return {
            domain: self.get_trending(domain, top_k_per_domain)
            for domain in self.DOMAINS
        }
    
    def _calculate_velocity(self, domain: str, category: str) -> float:
        """Calculate trend velocity (occurrences per hour)."""
        meta = self.metadata.get(f"{domain}:{category}")
        if meta is None or len(meta.get('timestamps', [])) < 2:
            return 0.0
        
        timestamps = meta['timestamps']
        recent = timestamps[-10:]
        
        if len(recent) < 2:
            return 0.0
        
        time_span = (recent[-1] - recent[0]).total_seconds()
        if time_span == 0:
            return float('inf')
        
        return (len(recent) - 1) / (time_span / 3600)
    
    def get_similar_trends(self, domain: str, category: str, 
                          limit: int = 5) -> List[Tuple[str, str, float]]:
        """
        Get similar trending items using BFS on similarity graph.
        
        Returns:
            List of (domain, category, similarity_score) tuples
        """
        node = f"{domain}:{category.lower()}"
        if not self.similarity_graph.has_vertex(node):
            return []
        
        neighbors = self.similarity_graph.bfs(node)
        
        results = []
        for neighbor in neighbors[1:limit+1]:  # Skip self
            if ':' in neighbor:
                parts = neighbor.split(':')
                weight = self.similarity_graph.get_edge_weight(node, neighbor) or 0
                results.append((parts[0], parts[1], weight))
        
        results.sort(key=lambda x: x[2], reverse=True)
        return results
    
    def get_spikes(self, domain: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get all current spikes, optionally filtered by domain."""
        spikes = []
        
        domains_to_check = [domain] if domain else self.DOMAINS
        
        for d in domains_to_check:
            counter = self.domain_counters.get(d)
            if counter is None:
                continue
            
            for category in counter:
                is_spike, z_score = self.detect_spike(d, category)
                if is_spike:
                    spikes.append({
                        'domain': d,
                        'category': category,
                        'z_score': z_score,
                        'count': counter.get_count(category)
                    })
        
        return sorted(spikes, key=lambda x: x['z_score'], reverse=True)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get tracker statistics."""
        stats = {
            'total_observations': self.total_observations,
            'domains': {}
        }
        
        for domain in self.DOMAINS:
            counter = self.domain_counters[domain]
            stats['domains'][domain] = {
                'unique_categories': counter.size,
                'total_count': sum(counter.get_count(cat) for cat in counter)
            }
        
        stats['similarity_graph'] = {
            'vertices': self.similarity_graph.vertex_count,
            'edges': self.similarity_graph.edge_count
        }
        
        return stats
    
    def clear(self, domain: Optional[str] = None) -> None:
        """Clear tracked data, optionally for specific domain."""
        if domain:
            if domain in self.domain_counters:
                self.domain_counters[domain] = FrequencyCounter()
                self.domain_windows[domain] = {}
        else:
            for d in self.DOMAINS:
                self.domain_counters[d] = FrequencyCounter()
                self.domain_windows[d] = {}
            self.metadata = HashTable()
            self.similarity_graph = Graph(directed=False)
            self.total_observations = 0
