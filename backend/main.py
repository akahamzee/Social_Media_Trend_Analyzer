"""
Main Backend Application for Emotion-Based Social Media Trend Analyzer.

This module integrates all components and provides the main analysis pipeline.
"""

import sys
import os
from datetime import datetime
from typing import Dict, List, Any, Optional

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def safe_print(text: str) -> None:
    """Safely print text, handling Unicode encoding issues."""
    try:
        print(text)
    except UnicodeEncodeError:
        # Replace problematic characters
        print(text.encode('ascii', 'replace').decode('ascii'))


from data_collection import StreamManager
from preprocessing import PreprocessingPipeline
from emotion_engine import EmotionEnsemble
from trend_detection import HashtagTracker, TopicGraph, SpikeDetector
from database import Database, PostRepository, EmotionRepository, TrendRepository, AlertRepository


class EmotionAnalyzer:
    """
    Main orchestrator for the emotion analysis pipeline.
    
    Integrates:
    - Data collection from multiple platforms
    - Text preprocessing
    - Emotion detection (lexicon + transformer ensemble)
    - Trend detection (hashtags, topics, spikes)
    - Database persistence
    """
    
    def __init__(self, db_path: str = "emotion_analyzer.db"):
        """
        Initialize the emotion analyzer.
        
        Args:
            db_path: Path to SQLite database
        """
        print("Initializing Emotion Analyzer...")
        
        # Initialize components
        self.stream_manager = StreamManager()
        self.preprocessor = PreprocessingPipeline()
        self.emotion_classifier = EmotionEnsemble()
        self.hashtag_tracker = HashtagTracker()
        self.topic_graph = TopicGraph()
        self.spike_detector = SpikeDetector()
        
        # Initialize database
        self.db = Database(db_path)
        self.post_repo = PostRepository(self.db)
        self.emotion_repo = EmotionRepository(self.db)
        self.trend_repo = TrendRepository(self.db)
        self.alert_repo = AlertRepository(self.db)
        
        self.stats = {
            'posts_analyzed': 0,
            'alerts_generated': 0,
            'start_time': datetime.now()
        }
        
        print("Emotion Analyzer initialized successfully!")
    
    def analyze_post(self, post: Any) -> Dict:
        """
        Analyze a single post through the full pipeline.
        
        Args:
            post: Post object from data collection
            
        Returns:
            Analysis results dictionary
        """
        # Preprocess
        preprocessed = self.preprocessor.process_post(post)
        
        # Classify emotions
        prediction = self.emotion_classifier.predict(
            preprocessed.original_text,
            preprocessed.tokens
        )
        
        # Track hashtags
        for hashtag in preprocessed.hashtags:
            self.hashtag_tracker.track(hashtag, preprocessed.platform)
            self.trend_repo.upsert(hashtag, preprocessed.platform)
        
        # Track topic co-occurrence
        if len(preprocessed.hashtags) > 1:
            self.topic_graph.add_hashtag_co_occurrence(preprocessed.hashtags)
        
        # Check for spikes
        # Use top 3 hashtags as context for alerts
        context = ", ".join(preprocessed.hashtags[:3]) if preprocessed.hashtags else None
        alerts = self.spike_detector.add_post_emotions(prediction.emotions, context=context)
        
        # Store in database
        post_data = {
            'id': preprocessed.post_id,
            'text': preprocessed.original_text,
            'cleaned_text': preprocessed.cleaned_text,
            'platform': preprocessed.platform,
            'username': getattr(post, 'username', None),
            'user_id': getattr(post, 'user_id', None),
            'created_at': preprocessed.created_at.isoformat(),
            'hashtags': preprocessed.hashtags,
            'mentions': preprocessed.mentions,
            'engagement': getattr(post, 'engagement', {})
        }
        self.post_repo.create(post_data)
        
        emotion_data = {
            'post_id': preprocessed.post_id,
            **prediction.emotions,
            'dominant_emotion': prediction.dominant_emotion,
            'confidence': prediction.confidence,
            'classifier_type': 'ensemble'
        }
        self.emotion_repo.create(emotion_data)
        
        # Store alerts
        for alert in alerts:
            self.alert_repo.create(alert.to_dict())
            self.stats['alerts_generated'] += 1
        
        self.stats['posts_analyzed'] += 1
        
        return {
            'post_id': preprocessed.post_id,
            'text': preprocessed.original_text,
            'emotions': prediction.emotions,
            'dominant_emotion': prediction.dominant_emotion,
            'confidence': prediction.confidence,
            'hashtags': preprocessed.hashtags,
            'alerts': [a.to_dict() for a in alerts]
        }
    
    def analyze_batch(self, posts: List[Any]) -> List[Dict]:
        """
        Analyze multiple posts.
        
        Args:
            posts: List of post objects
            
        Returns:
            List of analysis results
        """
        return [self.analyze_post(post) for post in posts]
    
    def fetch_and_analyze(self, count_per_platform: int = 5) -> List[Dict]:
        """
        Fetch posts from all platforms and analyze them.
        
        Args:
            count_per_platform: Posts to fetch per platform
            
        Returns:
            List of analysis results
        """
        posts = self.stream_manager.fetch_batch(count_per_platform)
        return self.analyze_batch(posts)
    
    def get_trending_hashtags(self, top_k: int = 10) -> List[Dict]:
        """Get current trending hashtags."""
        trending = self.hashtag_tracker.get_trending(top_k)
        return [t.to_dict() for t in trending]
    
    def get_topic_communities(self) -> List[Dict]:
        """Get topic communities from co-occurrence graph."""
        clusters = self.topic_graph.find_communities_bfs()
        return [
            {
                'topics': c.topics,
                'central': c.central_topic,
                'size': c.size,
                'weight': c.total_weight
            }
            for c in clusters
        ]
    
    def get_emotion_distribution(self) -> Dict[str, float]:
        """Get current emotion distribution."""
        return self.emotion_repo.get_emotion_distribution()
    
    def get_recent_alerts(self, minutes: int = 60) -> List[Dict]:
        """Get recent alerts."""
        alerts = self.spike_detector.get_recent_alerts(minutes)
        return [a.to_dict() for a in alerts]
    
    def get_network_data(self) -> Dict:
        """Get topic network data for visualization."""
        return self.topic_graph.get_network_data()
    
    def get_stats(self) -> Dict:
        """Get analyzer statistics."""
        runtime = (datetime.now() - self.stats['start_time']).total_seconds()
        
        return {
            'posts_analyzed': self.stats['posts_analyzed'],
            'alerts_generated': self.stats['alerts_generated'],
            'runtime_seconds': runtime,
            'posts_per_second': self.stats['posts_analyzed'] / runtime if runtime > 0 else 0,
            'database_counts': self.db.get_table_counts(),
            'hashtag_stats': self.hashtag_tracker.get_stats(),
            'topic_stats': self.topic_graph.get_stats()
        }
    
    def close(self):
        """Close database connection."""
        self.db.close()


def main():
    """Main entry point for the analyzer."""
    print("=" * 60)
    print("EMOTION-BASED SOCIAL MEDIA TREND ANALYZER")
    print("=" * 60)
    print()
    
    # Initialize analyzer
    analyzer = EmotionAnalyzer()
    
    # Demonstrate functionality
    print("\n[1] Fetching and analyzing posts from all platforms...")
    # Fetch 125 posts per platform to reach ~500 total posts
    results = analyzer.fetch_and_analyze(count_per_platform=125)
    print(f"    Analyzed {len(results)} posts")
    
    # Show sample result
    if results:
        sample = results[0]
        # Clean text for console display
        clean_text = sample['text'][:50].encode('ascii', 'ignore').decode('ascii')
        print(f"\n    Sample Post: {clean_text}...")
        print(f"    Dominant Emotion: {sample['dominant_emotion']}")
        print(f"    Confidence: {sample['confidence']:.2f}")
    
    print("\n[2] Trending Hashtags:")
    trending = analyzer.get_trending_hashtags(5)
    for i, t in enumerate(trending, 1):
        print(f"    {i}. {t['hashtag']} (count: {t['count']})")
    
    print("\n[3] Emotion Distribution:")
    emotions = analyzer.get_emotion_distribution()
    for emotion, score in sorted(emotions.items(), key=lambda x: x[1], reverse=True):
        bar = "#" * int(score * 20)  # Use safe char for Windows console
        print(f"    {emotion:10} {bar} {score:.2%}")
    
    print("\n[4] Topic Communities:")
    communities = analyzer.get_topic_communities()[:3]
    for i, c in enumerate(communities, 1):
        print(f"    Community {i}: {', '.join(c['topics'][:5])}")
    
    print("\n[5] Recent Alerts:")
    alerts = analyzer.get_recent_alerts()
    if alerts:
        for alert in alerts[:3]:
            print(f"    - [{alert['severity'].upper()}] {alert['description']}")
    else:
        print("    No alerts detected")
    
    print("\n[6] Statistics:")
    stats = analyzer.get_stats()
    print(f"    Posts Analyzed: {stats['posts_analyzed']}")
    print(f"    Alerts Generated: {stats['alerts_generated']}")
    print(f"    Unique Hashtags: {stats['hashtag_stats']['unique_hashtags']}")
    print(f"    Topic Communities: {stats['topic_stats']['communities']}")
    
    print("\n" + "=" * 60)
    print("Analysis Complete!")
    print("=" * 60)
    
    # Cleanup
    analyzer.close()
    
    return analyzer


if __name__ == "__main__":
    main()
