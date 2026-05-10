# Data Collection Package
"""
API connectors for social media platforms.
Includes mock APIs for Twitter, Facebook, Instagram and real Reddit API.
"""

from .twitter_api import TwitterMockAPI
from .facebook_api import FacebookMockAPI
from .instagram_api import InstagramMockAPI
from .reddit_api import RedditAPI
from .stream_manager import StreamManager

__all__ = [
    'TwitterMockAPI',
    'FacebookMockAPI',
    'InstagramMockAPI',
    'RedditAPI',
    'StreamManager'
]
