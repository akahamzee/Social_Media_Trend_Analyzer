"""
Spike Detector for Real-Time Emotional Surge Detection.

Uses Sliding Window Algorithm for detecting sudden changes.
"""

from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from dsa_structures.sliding_window import SlidingWindow, EmotionSlidingWindow


@dataclass
class Alert:
    """Alert for detected spike."""
    alert_id: str
    alert_type: str  # 'emotion_spike', 'volume_spike', 'trend_spike'
    severity: str  # 'low', 'medium', 'high', 'critical'
    emotion: Optional[str]
    value: float
    baseline: float
    z_score: float
    timestamp: datetime
    description: str
    context: Optional[str] = None
    explanation: str = ""
    possible_causes: Optional[List[str]] = None
    
    def to_dict(self) -> Dict:
        return {
            'alert_id': self.alert_id,
            'alert_type': self.alert_type,
            'severity': self.severity,
            'emotion': self.emotion,
            'value': self.value,
            'baseline': self.baseline,
            'z_score': self.z_score,
            'timestamp': self.timestamp.isoformat(),
            'description': self.description,
            'context': self.context,
            'explanation': self.explanation,
            'possible_causes': self.possible_causes or []
        }


class SpikeDetector:
    """
    Detects emotional spikes and volume surges in social media streams.
    
    DSA Used:
    - SlidingWindow for time-based windowing
    - Z-score calculation for anomaly detection
    - Alert queue for notifications
    
    Algorithm:
    1. Maintain sliding windows for each emotion
    2. Calculate running statistics (mean, std)
    3. When new value arrives, compute z-score
    4. If z-score exceeds threshold, generate alert
    """
    
    EMOTIONS = ['joy', 'anger', 'sadness', 'fear', 'disgust', 'surprise']
    
    SEVERITY_THRESHOLDS = {
        'low': 2.0,      # z-score >= 2.0
        'medium': 2.5,   # z-score >= 2.5
        'high': 3.0,     # z-score >= 3.0
        'critical': 3.5  # z-score >= 3.5
    }
    
    def __init__(self, 
                 window_minutes: int = 60,
                 z_threshold: float = 2.0,
                 min_samples: int = 10):
        """
        Initialize spike detector.
        
        Args:
            window_minutes: Size of sliding window in minutes
            z_threshold: Z-score threshold for spike detection
            min_samples: Minimum samples needed before detection
        """
        self.window_size = timedelta(minutes=window_minutes)
        self.z_threshold = z_threshold
        self.min_samples = min_samples
        
        # Sliding windows for each emotion
        self.emotion_windows: Dict[str, SlidingWindow] = {}
        for emotion in self.EMOTIONS:
            self.emotion_windows[emotion] = SlidingWindow(
                self.window_size,
                value_extractor=lambda x: x
            )
        
        # Volume tracking
        self.volume_window = SlidingWindow(
            self.window_size,
            value_extractor=lambda x: x
        )
        
        # Alert history
        self.alerts: List[Alert] = []
        self._alert_counter = 0
    
    def _get_severity(self, z_score: float) -> str:
        """Determine alert severity based on z-score."""
        abs_z = abs(z_score)
        if abs_z >= self.SEVERITY_THRESHOLDS['critical']:
            return 'critical'
        elif abs_z >= self.SEVERITY_THRESHOLDS['high']:
            return 'high'
        elif abs_z >= self.SEVERITY_THRESHOLDS['medium']:
            return 'medium'
        else:
            return 'low'
    
    def _generate_alert_id(self) -> str:
        """Generate unique alert ID."""
        self._alert_counter += 1
        return f"ALERT-{self._alert_counter:05d}"
    
    def _calculate_z_score(self, value: float, mean: float, std: float) -> float:
        """Calculate z-score for a value."""
        if std == 0:
            return 0.0
        return (value - mean) / std
    
    def _generate_reasoning(self, emotion: str, severity: str, context: Optional[str]) -> str:
        """Generate AI-like reasoning for the alert."""
        
        # Knowledge base of causal patterns
        patterns = {
            'anger': {
                'sports': ["Referee made a controversial call", "Favorite team is losing badly", "Player misconduct or injury"],
                'politics': ["Controversial policy announcement", "Heated debate or statement", "Scandal or corruption news"],
                'tech': ["Service outage or bug", "Unpopular feature update", "Security breach or privacy concern"],
                'traffic': ["Severe congestion or accident", "Road construction delays", "Public transit failure"],
                'general': ["Negative viral content", "Public injustice event", "Frustrating user experience"]
            },
            'joy': {
                'sports': ["Team won a major game", "Record-breaking performance", "Underdog victory"],
                'entertainment': ["New movie/album release", "Celebrity good news", "Viral wholesome meme"],
                'crypto': ["Market bull run", "Positive regulatory news", "New partnership announcement"],
                'general': ["Holiday or celebration", "Positive community event", "Inspiring news story"]
            },
            'fear': {
                'economy': ["Market crash or recession fears", "Inflation spike", "Job market uncertainty"],
                'health': ["Disease outbreak news", "Safety recall", "Health warning"],
                'politics': ["Geopolitical tension", "Civil unrest warning", "Uncertain election outcome"],
                'general': ["Natural disaster warning", "Crime report", "Uncertain future event"]
            },
            'sadness': {
                'entertainment': ["Celebrity death or tragedy", "Series finale of beloved show", "Sad movie release"],
                'sports': ["Retirement of legend", "Team relegation", "Season-ending injury"],
                'general': ["Tragic news event", "Remembrance day", "Negative community impact"]
            },
            'surprise': {
                'tech': ["Unexpected product launch", "Major acquisition", "Scientific breakthrough"],
                'politics': ["Election upset", "Unexpected resignation", "Sudden policy shift"],
                'sports': ["Major upset victory", "Shocking trade or transfer", "Unbelievable play"],
                'general': ["Viral plot twist", "Unexpected weather event", "Sudden revelation"]
            }
        }
        
        # Determine context category
        category = 'general'
        if context:
            ctx_lower = context.lower()
            if any(x in ctx_lower for x in ['sport', 'game', 'match', 'team', 'league', 'cup']): category = 'sports'
            elif any(x in ctx_lower for x in ['politic', 'vote', 'election', 'minist', 'gov']): category = 'politics'
            elif any(x in ctx_lower for x in ['tech', 'app', 'update', 'cyber', 'data', 'ai']): category = 'tech'
            elif any(x in ctx_lower for x in ['movie', 'show', 'music', 'song', 'star', 'film']): category = 'entertainment'
            elif any(x in ctx_lower for x in ['market', 'stock', 'coin', 'econ', 'money']): category = 'economy'

        # Get specific causes
        causes = patterns.get(emotion, {}).get(category, patterns.get(emotion, {}).get('general', ["Unknown specific trigger"]))
        
        # Format explanation
        explanation = f"Sudden surge in {emotion} detected within {category} context."
        if severity == 'critical':
            explanation += " Intensity is unusually high, suggesting a major underlying event."
        
        return explanation, causes

    def add_emotion_score(self, emotion: str, score: float,
                          timestamp: Optional[datetime] = None,
                          context: Optional[str] = None) -> Optional[Alert]:
        """
        Add an emotion score and check for spikes.
        
        Args:
            emotion: Emotion type
            score: Emotion score (0-1)
            timestamp: When the score was recorded
            context: Optional context (e.g. hashtags/topic) associated with this score
            
        Returns:
            Alert if spike detected, None otherwise
        """
        emotion = emotion.lower()
        if emotion not in self.emotion_windows:
            return None
        
        timestamp = timestamp or datetime.now()
        window = self.emotion_windows[emotion]
        
        # Get current stats before adding
        stats = window.get_stats()
        
        # Add to window
        window.add(score, timestamp)
        
        # Check for spike if we have enough samples
        if stats and stats.count >= self.min_samples:
            z_score = self._calculate_z_score(score, stats.mean, stats.std_dev)
            
            if abs(z_score) >= self.z_threshold:
                severity = self._get_severity(z_score)
                explanation, causes = self._generate_reasoning(emotion, severity, context)
                
                # Format causes list
                causes_str = "\n".join([f"\n{cause}" for cause in causes])
                
                description = (
                    f"Alert Severity: {severity.upper()}\n"
                    f"Emotion Spike: {emotion.capitalize()}\n"
                    f"Intensity: {score:.3f}\n"
                    f"Detected: {timestamp.strftime('%H:%M:%S')}\n"
                    f"Explanation: {explanation}\n"
                    f"Possible Real-World Causes:\n"
                    f"{causes_str}"
                )
                
                alert = Alert(
                    alert_id=self._generate_alert_id(),
                    alert_type='emotion_spike',
                    severity=severity,
                    emotion=emotion,
                    value=score,
                    baseline=stats.mean,
                    z_score=z_score,
                    timestamp=timestamp,
                    description=description,
                    context=context,
                    explanation=explanation,
                    possible_causes=causes
                )
                self.alerts.append(alert)
                return alert
        
        return None
    
    def add_post_emotions(self, emotions: Dict[str, float],
                          timestamp: Optional[datetime] = None,
                          context: Optional[str] = None) -> List[Alert]:
        """
        Add emotion scores from a post and check for spikes.
        
        Args:
            emotions: Dictionary of emotion -> score
            timestamp: When the post was created
            context: Optional context (e.g. hashtags/topic)
            
        Returns:
            List of alerts for any detected spikes
        """
        timestamp = timestamp or datetime.now()
        alerts = []
        
        for emotion, score in emotions.items():
            alert = self.add_emotion_score(emotion, score, timestamp, context)
            if alert:
                alerts.append(alert)
        
        # Track volume
        self.volume_window.add(1, timestamp)
        
        return alerts
    
    def check_volume_spike(self, current_count: int,
                           timestamp: Optional[datetime] = None) -> Optional[Alert]:
        """
        Check for volume spike.
        
        Args:
            current_count: Current post count
            timestamp: Timestamp
            
        Returns:
            Alert if volume spike detected
        """
        timestamp = timestamp or datetime.now()
        
        stats = self.volume_window.get_stats()
        
        if stats and stats.count >= self.min_samples:
            z_score = self._calculate_z_score(current_count, stats.mean, stats.std_dev)
            
            if abs(z_score) >= self.z_threshold:
                alert = Alert(
                    alert_id=self._generate_alert_id(),
                    alert_type='volume_spike',
                    severity=self._get_severity(z_score),
                    emotion=None,
                    value=float(current_count),
                    baseline=stats.mean,
                    z_score=z_score,
                    timestamp=timestamp,
                    description=f"Post volume spike: count={current_count}, "
                               f"baseline={stats.mean:.1f}, z-score={z_score:.2f}",
                    explanation="Sudden surge in post volume detected.",
                    possible_causes=["Viral event", "Breaking news", "Bot activity"]
                )
                self.alerts.append(alert)
                return alert
        
        return None
    
    def get_alerts(self, 
                   since: Optional[datetime] = None,
                   severity: Optional[str] = None,
                   emotion: Optional[str] = None) -> List[Alert]:
        """
        Get alerts with optional filters.
        
        Args:
            since: Only alerts after this time
            severity: Filter by severity level
            emotion: Filter by emotion type
            
        Returns:
            List of matching alerts
        """
        result = self.alerts
        
        if since:
            result = [a for a in result if a.timestamp >= since]
        
        if severity:
            result = [a for a in result if a.severity == severity]
        
        if emotion:
            result = [a for a in result if a.emotion == emotion]
        
        return result
    
    def get_recent_alerts(self, minutes: int = 60) -> List[Alert]:
        """Get alerts from the last N minutes."""
        since = datetime.now() - timedelta(minutes=minutes)
        return self.get_alerts(since=since)
    
    def get_emotion_stats(self, emotion: str) -> Optional[Dict]:
        """Get current statistics for an emotion."""
        emotion = emotion.lower()
        if emotion not in self.emotion_windows:
            return None
        
        stats = self.emotion_windows[emotion].get_stats()
        if not stats:
            return None
        
        return {
            'emotion': emotion,
            'count': stats.count,
            'mean': stats.mean,
            'std_dev': stats.std_dev,
            'min': stats.min_val,
            'max': stats.max_val
        }
    
    def get_all_stats(self) -> Dict[str, Dict]:
        """Get statistics for all emotions."""
        return {e: self.get_emotion_stats(e) for e in self.EMOTIONS}
    
    def clear_alerts(self) -> None:
        """Clear alert history."""
        self.alerts.clear()
    
    def reset(self) -> None:
        """Reset all windows and alerts."""
        for emotion in self.EMOTIONS:
            self.emotion_windows[emotion] = SlidingWindow(
                self.window_size,
                value_extractor=lambda x: x
            )
        self.volume_window = SlidingWindow(
            self.window_size,
            value_extractor=lambda x: x
        )
        self.alerts.clear()
        self._alert_counter = 0
