# Trend Detection Package
"""
Trend detection using hashtag tracking, topic graphs, and spike detection.
Extended with multi-domain tracking for fashion, food, meme, lifestyle trends.
"""

from .hashtag_tracker import HashtagTracker
from .topic_graph import TopicGraph
from .spike_detector import SpikeDetector
from .multi_domain_tracker import MultiDomainTracker

__all__ = ['HashtagTracker', 'TopicGraph', 'SpikeDetector', 'MultiDomainTracker']
