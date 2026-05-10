"""
Hashtag Tracker for Trend Detection.

Uses Hash Table for frequency tracking and Max-Heap for top-k trending.
"""

from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from dsa_structures.hash_table import HashTable, FrequencyCounter
from dsa_structures.heap import MaxHeap


@dataclass
class TrendingHashtag:
    """A trending hashtag with metadata."""
    hashtag: str
    count: int
    velocity: float  # Rate of growth
    first_seen: datetime
    last_seen: datetime
    platforms: Dict[str, int]
    
    def to_dict(self) -> Dict:
        return {
            'hashtag': self.hashtag,
            'count': self.count,
            'velocity': self.velocity,
            'first_seen': self.first_seen.isoformat(),
            'last_seen': self.last_seen.isoformat(),
            'platforms': self.platforms
        }


class HashtagTracker:
    """
    Tracks hashtag frequencies and identifies trending topics.
    
    DSA Used:
    - HashTable/FrequencyCounter for O(1) frequency updates
    - MaxHeap for O(log n) top-k extraction
    - Time-decay weighting for recency
    """
    
    def __init__(self, decay_hours: float = 24.0):
        """
        Initialize hashtag tracker.
        
        Args:
            decay_hours: Half-life for time decay in hours
        """
        # Hash table for tracking counts
        self.frequency_counter = FrequencyCounter()
        
        # Hash table for metadata
        self.metadata = HashTable()
        
        # Hash table for platform breakdown
        self.platform_counts = HashTable()
        
        self.decay_hours = decay_hours
        self.total_hashtags = 0
    
    def _get_time_weight(self, timestamp: datetime) -> float:
        """Calculate time-decay weight based on age."""
        now = datetime.now()
        age_hours = (now - timestamp).total_seconds() / 3600
        
        # Exponential decay
        import math
        return math.exp(-0.693 * age_hours / self.decay_hours)  # 0.693 = ln(2)
    
    def track(self, hashtag: str, 
              platform: str = 'unknown',
              timestamp: Optional[datetime] = None) -> int:
        """
        Track a hashtag occurrence.
        
        Args:
            hashtag: The hashtag to track
            platform: Source platform
            timestamp: When the hashtag was seen
            
        Returns:
            Updated count for this hashtag
        """
        hashtag = hashtag.lower().strip()
        if not hashtag.startswith('#'):
            hashtag = '#' + hashtag
        
        timestamp = timestamp or datetime.now()
        
        # Update frequency using hash table - O(1)
        new_count = self.frequency_counter.increment(hashtag)
        self.total_hashtags += 1
        
        # Update metadata
        meta = self.metadata.get(hashtag)
        if meta is None:
            meta = {
                'first_seen': timestamp,
                'last_seen': timestamp,
                'timestamps': [timestamp]
            }
        else:
            meta['last_seen'] = timestamp
            meta['timestamps'].append(timestamp)
            # Keep only last 100 timestamps for velocity
            if len(meta['timestamps']) > 100:
                meta['timestamps'] = meta['timestamps'][-100:]
        
        self.metadata.put(hashtag, meta)
        
        # Update platform counts
        platform_key = f"{hashtag}:{platform}"
        platform_meta = self.platform_counts.get(hashtag, {})
        platform_meta[platform] = platform_meta.get(platform, 0) + 1
        self.platform_counts.put(hashtag, platform_meta)
        
        return new_count
    
    def track_batch(self, hashtags: List[str], 
                    platform: str = 'unknown') -> Dict[str, int]:
        """
        Track multiple hashtags at once.
        
        Args:
            hashtags: List of hashtags
            platform: Source platform
            
        Returns:
            Dictionary of hashtag -> count
        """
        counts = {}
        for hashtag in hashtags:
            counts[hashtag] = self.track(hashtag, platform)
        return counts
    
    def _calculate_velocity(self, hashtag: str) -> float:
        """Calculate growth velocity for a hashtag."""
        meta = self.metadata.get(hashtag)
        if meta is None or len(meta['timestamps']) < 2:
            return 0.0
        
        timestamps = meta['timestamps']
        
        # Calculate average time between occurrences
        if len(timestamps) < 2:
            return 0.0
        
        recent = timestamps[-10:]  # Last 10 occurrences
        if len(recent) < 2:
            return 0.0
        
        time_span = (recent[-1] - recent[0]).total_seconds()
        if time_span == 0:
            return float('inf')
        
        # Occurrences per hour
        velocity = (len(recent) - 1) / (time_span / 3600)
        return velocity
    
    def get_trending(self, top_k: int = 10, 
                     use_velocity: bool = False) -> List[TrendingHashtag]:
        """
        Get top trending hashtags using MaxHeap.
        
        Time Complexity: O(n log k) where n = total hashtags
        
        Args:
            top_k: Number of top hashtags to return
            use_velocity: Whether to rank by velocity instead of count
            
        Returns:
            List of TrendingHashtag objects
        """
        # Build heap with hashtags and their scores
        heap = MaxHeap()
        
        for hashtag in self.frequency_counter:
            count = self.frequency_counter.get_count(hashtag)
            meta = self.metadata.get(hashtag)
            
            if use_velocity:
                score = self._calculate_velocity(hashtag)
            else:
                # Apply time decay to count
                if meta:
                    time_weight = self._get_time_weight(meta['last_seen'])
                    score = count * time_weight
                else:
                    score = count
            
            heap.push(score, hashtag)
        
        # Extract top k
        trending = []
        for score, hashtag in heap.get_top_k(top_k):
            meta = self.metadata.get(hashtag, {})
            platforms = self.platform_counts.get(hashtag, {})
            
            trending.append(TrendingHashtag(
                hashtag=hashtag,
                count=self.frequency_counter.get_count(hashtag),
                velocity=self._calculate_velocity(hashtag),
                first_seen=meta.get('first_seen', datetime.now()),
                last_seen=meta.get('last_seen', datetime.now()),
                platforms=platforms
            ))
        
        return trending
    
    def get_count(self, hashtag: str) -> int:
        """Get count for a specific hashtag."""
        hashtag = hashtag.lower()
        if not hashtag.startswith('#'):
            hashtag = '#' + hashtag
        return self.frequency_counter.get_count(hashtag)
    
    def get_all_hashtags(self) -> List[str]:
        """Get all tracked hashtags."""
        return list(self.frequency_counter)
    
    def get_stats(self) -> Dict:
        """Get tracker statistics."""
        return {
            'unique_hashtags': self.frequency_counter.size,
            'total_occurrences': self.total_hashtags,
            'decay_hours': self.decay_hours
        }
    
    def clear(self) -> None:
        """Clear all tracked data."""
        self.frequency_counter = FrequencyCounter()
        self.metadata = HashTable()
        self.platform_counts = HashTable()
        self.total_hashtags = 0
