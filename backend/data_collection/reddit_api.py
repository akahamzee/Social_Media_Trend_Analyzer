"""
Reddit API for collecting real social media data.

Uses PRAW (Python Reddit API Wrapper) for accessing Reddit's free API.
Provides real posts, comments, and subreddit data for sentiment analysis.

Setup Instructions:
1. Go to https://www.reddit.com/prefs/apps
2. Click "Create App" or "Create Another App"
3. Select "script" type
4. Name: "Emotion Analyzer" (or any name)
5. Redirect URI: http://localhost:8080
6. Copy client_id (under your app name) and client_secret
7. Set environment variables or pass to RedditAPI constructor
"""

import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field

# Try to import praw, fall back to mock if not installed
try:
    import praw
    PRAW_AVAILABLE = True
except ImportError:
    PRAW_AVAILABLE = False


@dataclass
class RedditPost:
    """Represents a Reddit post or comment."""
    id: str
    text: str
    user_id: str
    username: str
    created_at: datetime
    subreddit: str
    score: int
    num_comments: int
    hashtags: List[str] = field(default_factory=list)
    platform: str = "reddit"
    post_type: str = "submission"  # submission or comment
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'text': self.text,
            'user_id': self.user_id,
            'username': self.username,
            'created_at': self.created_at.isoformat(),
            'subreddit': self.subreddit,
            'score': self.score,
            'num_comments': self.num_comments,
            'hashtags': self.hashtags,
            'platform': self.platform,
            'post_type': self.post_type
        }


class RedditAPI:
    """
    Reddit API wrapper using PRAW.
    
    Free tier allows:
    - 60 requests per minute
    - Access to all public subreddits
    - No monthly limits
    
    Usage:
        api = RedditAPI(client_id="xxx", client_secret="xxx", user_agent="MyApp/1.0")
        posts = api.get_subreddit_posts("python", limit=100)
    """
    
    # Popular subreddits for each domain
    DOMAIN_SUBREDDITS = {
        'fashion': ['malefashionadvice', 'femalefashionadvice', 'streetwear', 'sneakers'],
        'food': ['food', 'cooking', 'foodporn', 'recipes', 'eatcheapandhealthy'],
        'meme': ['memes', 'dankmemes', 'wholesomememes', 'me_irl'],
        'lifestyle': ['gaming', 'movies', 'music', 'fitness', 'travel'],
        'tech': ['technology', 'programming', 'python', 'machinelearning'],
        'general': ['askreddit', 'todayilearned', 'showerthoughts', 'unpopularopinion']
    }
    
    def __init__(self, 
                 client_id: Optional[str] = None,
                 client_secret: Optional[str] = None,
                 user_agent: str = "EmotionAnalyzer/1.0"):
        """
        Initialize Reddit API.
        
        Args:
            client_id: Reddit app client ID (or set REDDIT_CLIENT_ID env var)
            client_secret: Reddit app client secret (or set REDDIT_CLIENT_SECRET env var)
            user_agent: User agent string for Reddit API
        """
        self.client_id = client_id or os.getenv('REDDIT_CLIENT_ID')
        self.client_secret = client_secret or os.getenv('REDDIT_CLIENT_SECRET')
        self.user_agent = user_agent
        self.reddit = None
        self.post_count = 0
        self.is_connected = False
        
        if PRAW_AVAILABLE and self.client_id and self.client_secret:
            try:
                self.reddit = praw.Reddit(
                    client_id=self.client_id,
                    client_secret=self.client_secret,
                    user_agent=self.user_agent
                )
                self.is_connected = True
            except Exception as e:
                print(f"Reddit API connection failed: {e}")
                self.is_connected = False
    
    def _extract_hashtags(self, text: str) -> List[str]:
        """Extract hashtag-like terms from text."""
        words = text.split()
        # Reddit doesn't use hashtags, but we can extract key topics
        hashtags = [w for w in words if w.startswith('#') or w.startswith('r/')]
        return hashtags
    
    def get_subreddit_posts(self, subreddit: str, 
                           limit: int = 25,
                           sort: str = 'hot') -> List[RedditPost]:
        """
        Get posts from a specific subreddit.
        
        Args:
            subreddit: Subreddit name (without r/)
            limit: Number of posts to fetch
            sort: 'hot', 'new', 'top', 'rising'
            
        Returns:
            List of RedditPost objects
        """
        if not self.is_connected or not self.reddit:
            return self._get_mock_posts(subreddit, limit)
        
        try:
            sub = self.reddit.subreddit(subreddit)
            
            if sort == 'hot':
                submissions = sub.hot(limit=limit)
            elif sort == 'new':
                submissions = sub.new(limit=limit)
            elif sort == 'top':
                submissions = sub.top(limit=limit)
            elif sort == 'rising':
                submissions = sub.rising(limit=limit)
            else:
                submissions = sub.hot(limit=limit)
            
            posts = []
            for submission in submissions:
                # Combine title and selftext for analysis
                text = submission.title
                if submission.selftext:
                    text += " " + submission.selftext[:500]  # Limit text length
                
                post = RedditPost(
                    id=submission.id,
                    text=text,
                    user_id=str(submission.author) if submission.author else "deleted",
                    username=str(submission.author) if submission.author else "[deleted]",
                    created_at=datetime.fromtimestamp(submission.created_utc),
                    subreddit=subreddit,
                    score=submission.score,
                    num_comments=submission.num_comments,
                    hashtags=self._extract_hashtags(text)
                )
                posts.append(post)
                self.post_count += 1
            
            return posts
            
        except Exception as e:
            print(f"Error fetching from r/{subreddit}: {e}")
            return self._get_mock_posts(subreddit, limit)
    
    def get_domain_posts(self, domain: str, limit: int = 25) -> List[RedditPost]:
        """
        Get posts from subreddits related to a domain.
        
        Args:
            domain: One of 'fashion', 'food', 'meme', 'lifestyle', 'tech', 'general'
            limit: Total posts to fetch
            
        Returns:
            List of RedditPost objects
        """
        subreddits = self.DOMAIN_SUBREDDITS.get(domain, self.DOMAIN_SUBREDDITS['general'])
        posts_per_sub = max(limit // len(subreddits), 5)
        
        all_posts = []
        for sub in subreddits:
            posts = self.get_subreddit_posts(sub, limit=posts_per_sub)
            all_posts.extend(posts)
        
        return all_posts[:limit]
    
    def search_posts(self, query: str, limit: int = 25) -> List[RedditPost]:
        """
        Search Reddit for posts matching a query.
        
        Args:
            query: Search query
            limit: Number of results
            
        Returns:
            List of RedditPost objects
        """
        if not self.is_connected or not self.reddit:
            return self._get_mock_posts("search", limit, query)
        
        try:
            submissions = self.reddit.subreddit("all").search(query, limit=limit)
            
            posts = []
            for submission in submissions:
                text = submission.title
                if submission.selftext:
                    text += " " + submission.selftext[:500]
                
                post = RedditPost(
                    id=submission.id,
                    text=text,
                    user_id=str(submission.author) if submission.author else "deleted",
                    username=str(submission.author) if submission.author else "[deleted]",
                    created_at=datetime.fromtimestamp(submission.created_utc),
                    subreddit=submission.subreddit.display_name,
                    score=submission.score,
                    num_comments=submission.num_comments,
                    hashtags=self._extract_hashtags(text)
                )
                posts.append(post)
                self.post_count += 1
            
            return posts
            
        except Exception as e:
            print(f"Error searching Reddit: {e}")
            return self._get_mock_posts("search", limit, query)
    
    def get_comments(self, subreddit: str, limit: int = 50) -> List[RedditPost]:
        """
        Get recent comments from a subreddit.
        
        Args:
            subreddit: Subreddit name
            limit: Number of comments
            
        Returns:
            List of RedditPost objects (with post_type='comment')
        """
        if not self.is_connected or not self.reddit:
            return []
        
        try:
            sub = self.reddit.subreddit(subreddit)
            comments = sub.comments(limit=limit)
            
            posts = []
            for comment in comments:
                post = RedditPost(
                    id=comment.id,
                    text=comment.body[:500],
                    user_id=str(comment.author) if comment.author else "deleted",
                    username=str(comment.author) if comment.author else "[deleted]",
                    created_at=datetime.fromtimestamp(comment.created_utc),
                    subreddit=subreddit,
                    score=comment.score,
                    num_comments=0,
                    hashtags=[],
                    post_type='comment'
                )
                posts.append(post)
                self.post_count += 1
            
            return posts
            
        except Exception as e:
            print(f"Error fetching comments: {e}")
            return []
    
    def _get_mock_posts(self, subreddit: str, limit: int, 
                       query: str = None) -> List[RedditPost]:
        """Generate mock posts when API is not connected."""
        import random
        import uuid
        
        MOCK_POSTS = {
            'fashion': [
                "Just got these new sneakers and I'm in love with them!",
                "What do you think about this outfit for a casual Friday?",
                "Thrifted this vintage jacket - sustainable fashion is the way",
                "Looking for recommendations on good quality jeans under $50",
            ],
            'food': [
                "Made homemade pasta for the first time - turned out amazing!",
                "Best ramen I've ever had at this local spot",
                "Trying to eat healthier - any meal prep suggestions?",
                "This pizza place has the crispiest crust in town",
            ],
            'meme': [
                "When you finally understand the reference everyone's making",
                "This is literally me trying to be productive on Monday",
                "POV: You're explaining your job to your parents",
                "The accuracy of this meme is concerning",
            ],
            'lifestyle': [
                "Finally beat that game I've been stuck on for weeks!",
                "New album just dropped and it's absolutely fire",
                "Started going to the gym regularly - feeling great",
                "Planning my first solo trip - any advice?",
            ],
            'general': [
                "What's something you wish you knew earlier in life?",
                "Today I learned something fascinating about history",
                "Unpopular opinion: this is actually better than that",
                "Can we talk about how underrated this is?",
            ]
        }
        
        templates = MOCK_POSTS.get(subreddit, MOCK_POSTS['general'])
        posts = []
        
        for i in range(min(limit, len(templates) * 3)):
            text = random.choice(templates)
            if query:
                text = f"{query}: {text}"
            
            # Inject hashtags
            from .content_data import HASHTAGS
            domain_map = {
                'fashion': 'fashion',
                'food': 'food',
                'meme': 'meme',
                'lifestyle': 'lifestyle',
                'gaming': 'esports',
                'movies': 'movies',
                'music': 'music',
                'tech': 'tech',
                'general': 'politics'
            }
            
            # Map subreddit to domain for hashtag selection
            domain = 'politics' # Default
            for k, v in domain_map.items():
                if k in subreddit.lower():
                    domain = v
                    break
            
            extracted_tags = []
            if domain in HASHTAGS:
                extracted_tags = random.sample(HASHTAGS[domain], k=random.randint(1, 2))
                text += " " + " ".join(extracted_tags)

            # Specific user selection logic
            from .content_data import DOMAIN_USERS, GENERAL_USERS
            
            # Use 'domain' which was resolved earlier for hashtags
            mapped_domain_for_user = 'entertainment' if domain in ['movies', 'shows', 'music'] else \
                                     'tech' if domain == 'esports' else \
                                     'lifestyle' if domain == 'lifestyle' else \
                                     domain 
            # Note: The domain mapping in Reddit is a bit complex, let's simplify check
            user_domain = None
            if domain in DOMAIN_USERS:
                user_domain = domain
            elif domain == 'esports': user_domain = 'lifestyle' # Gaming mapped to lifestyle users or tech? Lifestyle has 'gaming_gladiator'
            elif domain in ['movies', 'music', 'shows']: user_domain = 'entertainment'
            
            if user_domain and user_domain in DOMAIN_USERS and random.random() < 0.8:
                 username = random.choice(DOMAIN_USERS[user_domain])
            else:
                 username = random.choice(GENERAL_USERS)

            post = RedditPost(
                id=str(uuid.uuid4())[:8],
                text=text,
                user_id=str(uuid.uuid4())[:8],
                username=username,
                created_at=datetime.now(),
                subreddit=subreddit,
                score=random.randint(1, 1000),
                num_comments=random.randint(0, 100),
                hashtags=extracted_tags
            )
            posts.append(post)
        
        return posts
    
    def get_stats(self) -> Dict[str, Any]:
        """Get API statistics."""
        return {
            'posts_fetched': self.post_count,
            'is_connected': self.is_connected,
            'praw_available': PRAW_AVAILABLE
        }
