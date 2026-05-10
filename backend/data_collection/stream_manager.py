"""
Stream Manager for unified multi-platform data collection.

Uses Queue data structure for real-time streaming.
"""

from typing import List, Dict, Any, Optional, Generator
from datetime import datetime
from dataclasses import dataclass
import time

from .twitter_api import TwitterMockAPI, Tweet
from .facebook_api import FacebookMockAPI, FacebookPost
from .instagram_api import InstagramMockAPI, InstagramPost
from .reddit_api import RedditAPI, RedditPost
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from dsa_structures.queue_ds import Queue, TimestampedQueue


@dataclass
class UnifiedPost:
    """Unified post format for all platforms."""
    id: str
    text: str
    user_id: str
    username: str
    created_at: datetime
    platform: str
    hashtags: List[str]
    engagement: Dict[str, int]
    original_data: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'text': self.text,
            'user_id': self.user_id,
            'username': self.username,
            'created_at': self.created_at.isoformat(),
            'platform': self.platform,
            'hashtags': self.hashtags,
            'engagement': self.engagement
        }


class StreamManager:
    """
    Manages streaming from multiple social media platforms.
    
    Uses Queue data structure for buffering incoming posts
    and provides unified interface for data processing.
    """
    
    def __init__(self, buffer_size: int = 1000, use_reddit: bool = True):
        """
        Initialize stream manager.
        
        Args:
            buffer_size: Maximum number of posts to buffer
            use_reddit: Whether to include Reddit data (free real API)
        """
        self.twitter_api = TwitterMockAPI()
        self.facebook_api = FacebookMockAPI()
        self.instagram_api = InstagramMockAPI()
        self.reddit_api = RedditAPI() if use_reddit else None
        self.use_reddit = use_reddit
        
        # Use Queue for buffering incoming posts
        self.post_queue = Queue(max_size=buffer_size)
        self.timestamped_queue = TimestampedQueue(max_size=buffer_size)
        
        self.stats = {
            'twitter': 0,
            'facebook': 0,
            'instagram': 0,
            'reddit': 0,
            'total': 0
        }
    
    def _convert_tweet(self, tweet: Tweet) -> UnifiedPost:
        """Convert Tweet to UnifiedPost."""
        return UnifiedPost(
            id=tweet.id,
            text=tweet.text,
            user_id=tweet.user_id,
            username=tweet.username,
            created_at=tweet.created_at,
            platform='twitter',
            hashtags=tweet.hashtags,
            engagement={
                'likes': tweet.like_count,
                'retweets': tweet.retweet_count,
                'replies': tweet.reply_count
            },
            original_data=tweet.to_dict()
        )
    
    def _convert_facebook_post(self, post: FacebookPost) -> UnifiedPost:
        """Convert FacebookPost to UnifiedPost."""
        total_reactions = sum(post.reactions.values())
        return UnifiedPost(
            id=post.id,
            text=post.text,
            user_id=post.user_id,
            username=post.user_name,
            created_at=post.created_at,
            platform='facebook',
            hashtags=post.hashtags,
            engagement={
                'reactions': total_reactions,
                'comments': post.comments_count,
                'shares': post.shares_count
            },
            original_data=post.to_dict()
        )
    
    def _convert_instagram_post(self, post: InstagramPost) -> UnifiedPost:
        """Convert InstagramPost to UnifiedPost."""
        return UnifiedPost(
            id=post.id,
            text=post.caption,
            user_id=post.user_id,
            username=post.username,
            created_at=post.created_at,
            platform='instagram',
            hashtags=post.hashtags,
            engagement={
                'likes': post.likes_count,
                'comments': post.comments_count
            },
            original_data=post.to_dict()
        )
    
    def _convert_reddit_post(self, post: RedditPost) -> UnifiedPost:
        """Convert RedditPost to UnifiedPost."""
        return UnifiedPost(
            id=post.id,
            text=post.text,
            user_id=post.user_id,
            username=post.username,
            created_at=post.created_at,
            platform='reddit',
            hashtags=post.hashtags,
            engagement={
                'score': post.score,
                'comments': post.num_comments
            },
            original_data=post.to_dict()
        )
    
    def fetch_batch(self, count_per_platform: int = 5) -> List[UnifiedPost]:
        """
        Fetch a batch of posts from all platforms.
        
        Args:
            count_per_platform: Number of posts to fetch per platform
            
        Returns:
            List of unified posts from all platforms
        """
        posts = []
        
        # Fetch from Twitter
        tweets = self.twitter_api.get_tweets(count=count_per_platform)
        for tweet in tweets:
            unified = self._convert_tweet(tweet)
            posts.append(unified)
            self.stats['twitter'] += 1
        
        # Fetch from Facebook
        fb_posts = self.facebook_api.get_posts(count=count_per_platform)
        for fb_post in fb_posts:
            unified = self._convert_facebook_post(fb_post)
            posts.append(unified)
            self.stats['facebook'] += 1
        
        # Fetch from Instagram
        ig_posts = self.instagram_api.get_posts(count=count_per_platform)
        for ig_post in ig_posts:
            unified = self._convert_instagram_post(ig_post)
            posts.append(unified)
            self.stats['instagram'] += 1
        
        # Fetch from Reddit (if enabled)
        if self.use_reddit and self.reddit_api:
            reddit_posts = self.reddit_api.get_domain_posts('general', limit=count_per_platform)
            for reddit_post in reddit_posts:
                unified = self._convert_reddit_post(reddit_post)
                posts.append(unified)
                self.stats['reddit'] += 1
        
        self.stats['total'] += len(posts)
        
        # Add to queue
        for post in posts:
            self.post_queue.enqueue(post)
        
        return posts
    
    def stream(self, batch_size: int = 5, 
               interval: float = 1.0,
               max_batches: Optional[int] = None) -> Generator[List[UnifiedPost], None, None]:
        """
        Stream posts continuously.
        
        Args:
            batch_size: Posts per platform per batch
            interval: Seconds between batches
            max_batches: Maximum batches to stream (None for infinite)
            
        Yields:
            Batches of unified posts
        """
        batch_count = 0
        
        while max_batches is None or batch_count < max_batches:
            posts = self.fetch_batch(count_per_platform=batch_size)
            yield posts
            batch_count += 1
            
            if max_batches is None or batch_count < max_batches:
                time.sleep(interval)
    
    def get_queued_posts(self, count: Optional[int] = None) -> List[UnifiedPost]:
        """
        Get posts from the queue.
        
        Args:
            count: Number of posts to get (None for all)
            
        Returns:
            List of posts from queue
        """
        posts = []
        max_count = count or self.post_queue.size()
        
        for _ in range(max_count):
            post = self.post_queue.dequeue()
            if post is None:
                break
            posts.append(post)
        
        return posts
    
    def get_stats(self) -> Dict[str, int]:
        """Get collection statistics."""
        return self.stats.copy()
    
    def reset_stats(self) -> None:
        """Reset collection statistics."""
        self.stats = {
            'twitter': 0,
            'facebook': 0,
            'instagram': 0,
            'reddit': 0,
            'total': 0
        }

