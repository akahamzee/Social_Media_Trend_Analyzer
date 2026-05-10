"""
Mock Twitter API for simulating tweet collection.

Generates realistic synthetic tweets with hashtags, mentions, and emojis.
"""

import random
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
import uuid
from .content_data import HASHTAGS, DOMAIN_USERS, GENERAL_USERS


@dataclass
class Tweet:
    """Represents a tweet from the mock API."""
    id: str
    text: str
    user_id: str
    username: str
    created_at: datetime
    hashtags: List[str]
    mentions: List[str]
    retweet_count: int = 0
    like_count: int = 0
    reply_count: int = 0
    platform: str = "twitter"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'text': self.text,
            'user_id': self.user_id,
            'username': self.username,
            'created_at': self.created_at.isoformat(),
            'hashtags': self.hashtags,
            'mentions': self.mentions,
            'retweet_count': self.retweet_count,
            'like_count': self.like_count,
            'reply_count': self.reply_count,
            'platform': self.platform
        }


class TwitterMockAPI:
    """Mock Twitter API that generates realistic synthetic data."""
    
    # Sample tweet templates by emotion
    # Extensive specific hashtag lists by category
    # Extensive specific hashtag lists by category
    HASHTAGS = HASHTAGS
    DOMAIN_USERS = DOMAIN_USERS
    GENERAL_USERS = GENERAL_USERS

    # Enhanced templates with placeholders for specific context
    DOMAIN_TEMPLATES = {
        'entertainment': [
            "Just watched {entity} and I'm speechless! 🎬 {tags}",
            "Can't believe what happened in the season finale of {entity}! 😱 {tags}",
            "Listening to {entity} on repeat all day! 🎵 {tags}",
            "{entity} definitely deserved that award! 🏆 {tags}",
            "Who else is excited for {entity}? It's going to be epic! 🍿 {tags}",
            "The cinematography in {entity} is a masterpiece. 🎨 {tags}",
            "Tickets for {entity} secured! Let's go! 🎫 {tags}"
        ],
        'sports': [
            "What a performance by {entity} tonight! 🐐 {tags}",
            "{entity} is dominating the league right now! 🔥 {tags}",
            "Heartbreaking loss for {entity}, but we'll bounce back. 💔 {tags}",
            "The atmosphere at the {entity} game is electric! 🏟️ {tags}",
            "Did you see that play by {entity}?! Insane! 🤯 {tags}",
            "{entity} are the champions! 🏆 {tags}",
            "Can't wait for the {entity} match this weekend! ⚽ {tags}"
        ],
        'tech': [
            "Just tried {entity} and it's mind-blowing! 🤖 {tags}",
            "The new update for {entity} is a game changer. 💻 {tags}",
            "{entity} is changing the world as we know it. 🌍 {tags}",
            "Learning {entity} has been such a journey. 📚 {tags}",
            "Is {entity} the future of tech? 🤔 {tags}",
            "My {entity} setup is finally complete! 🖥️ {tags}",
            "Investing in {entity} right now. To the moon! 🚀 {tags}"
        ],
        'politics': [
            "The debate on {entity} is heating up. Important times. 🗳️ {tags}",
            "We need real action on {entity} now. 🌍 {tags}",
            "{entity} is failing the people. Time for change. 😤 {tags}",
            "Supporting the movement for {entity}. ✊ {tags}",
            "Read the new report on {entity}. Very concerning. 📉 {tags}",
            "{entity} is the most important issue of our generation. 📢 {tags}",
            "Voting is crucial for the future of {entity}. 🇺🇸 {tags}"
        ],
        'lifestyle': [
            "Trying out the best {entity} spot in town! 🍴 {tags}",
            "My new {entity} fit is fire! 🔥 {tags}",
            "Obsessed with this {entity} trend. ✨ {tags}",
            "Travel vibes: {entity} is beautiful this time of year. ✈️ {tags}",
            "Self-care sunday with some {entity}. 🧖‍♀️ {tags}",
            "Just bought some fresh {entity}. yummy! 🥗 {tags}",
            "Workout complete! Crushed some {entity} today. 💪 {tags}"
        ]
    }
    
    # Keeping some generic ones for fallback
    GENERIC_TEMPLATES = {
        'joy': ["So happy today! 😊", "Great vibes only! ✨", "What a day! 🎉"],
        'sadness': ["Feeling blue. 😢", "Tough day. 💔", "Miss you. 😞"],
        'anger': ["So annoyed! 😤", "This is ridiculous. 😡", "Can't believe this. 🔥"],
        'fear': ["So nervous about this. 😰", "Anxiety is high. 😨", "What if? 🤔"],
        'surprise': ["Wow! 😲", "Did not expect that! 🤯", "Unbelievable! 😱"]
    }

    USERNAMES = [
        "techie_user", "news_junkie", "happy_camper", "daily_thoughts",
        "random_person", "social_butterfly", "trend_watcher", "opinion_haver",
        "casual_poster", "active_user", "night_owl", "early_bird",
        "coffee_lover", "music_fan", "sports_enthusiast", "foodie_life"
    ]

    EMOJIS = ["😊", "😢", "😠", "😱", "🤔", "❤️", "🔥", "💪", "🎉", "😤", "😞", "🤯"]
    
    def __init__(self, seed: Optional[int] = None):
        """Initialize with optional random seed for reproducibility."""
        if seed:
            random.seed(seed)
        self.post_count = 0
    
    def _generate_tweet_text(self, emotion: Optional[str] = None) -> tuple:
        """Generate tweet text, returns (text, detected_emotion, domain)."""
        domain = 'generic'
        # 95% chance to generate specific domain content with specific hashtags
        if random.random() < 0.95:
            # Pick a random domain
            domain_keys = list(self.DOMAIN_TEMPLATES.keys())
            domain = random.choice(domain_keys)
            
            # Map domain to specific hashtag categories
            if domain == 'entertainment':
                sub_cat = random.choice(['movies', 'shows', 'music'])
            elif domain == 'sports':
                sub_cat = 'sports'
            elif domain == 'tech':
                sub_cat = random.choice(['tech', 'esports'])
            elif domain == 'politics':
                sub_cat = 'politics'
            elif domain == 'lifestyle':
                sub_cat = random.choice(['food', 'fashion'])
            else:
                sub_cat = 'tech' # fallback
            
            # Pick a specific entity tag from that category
            entity_tag = random.choice(self.HASHTAGS[sub_cat])
            # Clean tag for text insertion (remove #)
            entity_name = entity_tag.replace('#', '').replace('The', 'The ').replace('Of', ' Of ')
            
            # Get other related tags from same category
            related_tags = random.sample(self.HASHTAGS[sub_cat], k=random.randint(1, 2))
            # Ensure entity tag is included in hashtags
            all_tags = [entity_tag] + [t for t in related_tags if t != entity_tag]
            tags_str = " ".join(all_tags)
            
            # Select template
            template = random.choice(self.DOMAIN_TEMPLATES[domain])
            text = template.format(entity=entity_name, tags=tags_str)
            
            # Determine emotion based on domain/content (simplified logic)
            if domain in ['entertainment', 'lifestyle']:
                emotion = random.choice(['joy', 'excitement', 'surprise'])
            elif domain == 'sports':
                emotion = random.choice(['joy', 'excitement', 'anger', 'sadness'])
            elif domain == 'politics':
                emotion = random.choice(['anger', 'fear', 'disgust', 'hope']) # hope maps to joy usually
                if emotion == 'hope': emotion = 'joy'
            elif domain == 'tech':
                emotion = random.choice(['curiosity', 'joy', 'fear']) # fear of AI etc
            else:
                emotion = 'joy'
                
        else:
            # Fallback to generic
            if emotion is None:
                emotion = random.choice(list(self.GENERIC_TEMPLATES.keys()))
            elif emotion not in self.GENERIC_TEMPLATES:
                 emotion = 'joy'
                 
            text = random.choice(self.GENERIC_TEMPLATES[emotion])
            
        return text, emotion, domain
    
    def _extract_hashtags(self, text: str) -> List[str]:
        """Extract hashtags from text."""
        words = text.split()
        return [w for w in words if w.startswith('#')]
    
    def _extract_mentions(self, text: str) -> List[str]:
        """Extract mentions from text."""
        words = text.split()
        return [w for w in words if w.startswith('@')]
    
    def get_tweets(self, count: int = 10, emotion_filter: Optional[str] = None) -> List[Tweet]:
        """
        Fetch simulated tweets.
        
        Args:
            count: Number of tweets to generate
            emotion_filter: Optional filter for specific emotion
            
        Returns:
            List of Tweet objects
        """
        tweets = []
        base_time = datetime.now()
        
        for i in range(count):
            text, emotion, domain = self._generate_tweet_text(emotion_filter)
            
            # Select user based on domain
            if domain in self.DOMAIN_USERS:
                # 80% chance to pick a domain expert
                if random.random() < 0.8:
                    username = random.choice(self.DOMAIN_USERS[domain])
                else:
                    username = random.choice(self.GENERAL_USERS)
            else:
                 username = random.choice(self.GENERAL_USERS)

            tweet = Tweet(
                id=str(uuid.uuid4()),
                text=text,
                user_id=str(uuid.uuid4())[:8],
                username=username,
                created_at=base_time - timedelta(seconds=random.randint(0, 3600)),
                hashtags=self._extract_hashtags(text),
                mentions=self._extract_mentions(text),
                retweet_count=random.randint(0, 1000),
                like_count=random.randint(0, 5000),
                reply_count=random.randint(0, 200)
            )
            tweets.append(tweet)
            self.post_count += 1
        
        return tweets
    
    def stream_tweets(self, batch_size: int = 5) -> List[Tweet]:
        """Simulate streaming tweets in batches."""
        return self.get_tweets(count=batch_size)
    
    def search_tweets(self, query: str, count: int = 10) -> List[Tweet]:
        """Search for tweets containing a query term."""
        tweets = self.get_tweets(count=count * 2)
        # Filter tweets that might match (simulate search)
        return tweets[:count]
