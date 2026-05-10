"""
Sliding Window Algorithm for Spike Detection

Used for detecting sudden emotional surges in social media streams.
Time Complexity: O(1) per update, O(n) for statistics
"""

from typing import Any, List, Optional, Dict, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass
import statistics


@dataclass
class WindowStats:
    """Statistics for a sliding window."""
    count: int
    sum: float
    mean: float
    std_dev: float
    min_val: float
    max_val: float


class SlidingWindow:
    """
    Time-based sliding window for real-time spike detection.
    
    Used for:
    - Detecting emotional spikes in social media
    - Computing running statistics over time windows
    - Alerting when values exceed thresholds
    """
    
    def __init__(self, window_size: timedelta, value_extractor: Optional[Callable] = None):
        """
        Initialize sliding window.
        
        Args:
            window_size: Duration of the window
            value_extractor: Function to extract numeric value from items
        """
        self.window_size = window_size
        self.value_extractor = value_extractor or (lambda x: x)
        self._items: List[tuple] = []  # List of (timestamp, item)
    
    def add(self, item: Any, timestamp: Optional[datetime] = None) -> None:
        """Add an item to the window."""
        ts = timestamp or datetime.now()
        self._items.append((ts, item))
        self._cleanup(ts)
    
    def _cleanup(self, current_time: datetime) -> None:
        """Remove items outside the window."""
        cutoff = current_time - self.window_size
        self._items = [(ts, item) for ts, item in self._items if ts >= cutoff]
    
    def get_items(self) -> List[Any]:
        """Get all items currently in the window."""
        self._cleanup(datetime.now())
        return [item for _, item in self._items]
    
    def get_values(self) -> List[float]:
        """Get numeric values from all items in window."""
        return [self.value_extractor(item) for item in self.get_items()]
    
    def get_stats(self) -> Optional[WindowStats]:
        """Compute statistics for current window."""
        values = self.get_values()
        if not values:
            return None
        
        return WindowStats(
            count=len(values),
            sum=sum(values),
            mean=statistics.mean(values),
            std_dev=statistics.stdev(values) if len(values) > 1 else 0.0,
            min_val=min(values),
            max_val=max(values)
        )
    
    def count(self) -> int:
        """Count items in window."""
        self._cleanup(datetime.now())
        return len(self._items)
    
    def is_spike(self, current_value: float, z_threshold: float = 2.0) -> bool:
        """
        Check if current value represents a spike.
        
        Uses z-score to detect anomalies.
        
        Args:
            current_value: The value to check
            z_threshold: Z-score threshold for spike detection
            
        Returns:
            True if value is a spike
        """
        stats = self.get_stats()
        if not stats or stats.std_dev == 0:
            return False
        
        z_score = (current_value - stats.mean) / stats.std_dev
        return abs(z_score) > z_threshold
    
    def clear(self) -> None:
        """Clear all items from window."""
        self._items.clear()


class EmotionSlidingWindow:
    """Specialized sliding window for emotion tracking."""
    
    EMOTIONS = ['joy', 'anger', 'sadness', 'fear', 'disgust', 'surprise']
    
    def __init__(self, window_size: timedelta):
        self.window_size = window_size
        self._windows: Dict[str, SlidingWindow] = {
            emotion: SlidingWindow(window_size, lambda x: x)
            for emotion in self.EMOTIONS
        }
        self._post_window = SlidingWindow(window_size)
    
    def add_emotion_scores(self, scores: Dict[str, float], 
                           timestamp: Optional[datetime] = None) -> None:
        """Add emotion scores for a post."""
        ts = timestamp or datetime.now()
        for emotion, score in scores.items():
            if emotion in self._windows:
                self._windows[emotion].add(score, ts)
    
    def get_emotion_stats(self, emotion: str) -> Optional[WindowStats]:
        """Get statistics for a specific emotion."""
        if emotion not in self._windows:
            return None
        return self._windows[emotion].get_stats()
    
    def get_all_stats(self) -> Dict[str, Optional[WindowStats]]:
        """Get statistics for all emotions."""
        return {e: self.get_emotion_stats(e) for e in self.EMOTIONS}
    
    def detect_spikes(self, current_scores: Dict[str, float],
                      z_threshold: float = 2.0) -> List[str]:
        """Detect which emotions are spiking."""
        spikes = []
        for emotion, score in current_scores.items():
            if emotion in self._windows:
                if self._windows[emotion].is_spike(score, z_threshold):
                    spikes.append(emotion)
        return spikes


class CountSlidingWindow:
    """Fixed-size sliding window based on count rather than time."""
    
    def __init__(self, max_size: int):
        self.max_size = max_size
        self._items: List[Any] = []
    
    def add(self, item: Any) -> Optional[Any]:
        """Add item, returns evicted item if at capacity."""
        evicted = None
        if len(self._items) >= self.max_size:
            evicted = self._items.pop(0)
        self._items.append(item)
        return evicted
    
    def get_items(self) -> List[Any]:
        return self._items.copy()
    
    def get_mean(self, value_extractor: Callable = lambda x: x) -> float:
        if not self._items:
            return 0.0
        values = [value_extractor(item) for item in self._items]
        return sum(values) / len(values)
    
    def __len__(self) -> int:
        return len(self._items)
