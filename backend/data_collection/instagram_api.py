"""
Mock Instagram API for simulating caption collection.
"""

import random
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import uuid


@dataclass
class InstagramPost:
    """Represents an Instagram post."""
    id: str
    caption: str
    user_id: str
    username: str
    created_at: datetime
    likes_count: int
    comments_count: int
    hashtags: List[str]
    media_type: str
    platform: str = "instagram"
    
    @property
    def text(self) -> str:
        """Alias for caption to maintain consistency."""
        return self.caption
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'text': self.caption,
            'caption': self.caption,
            'user_id': self.user_id,
            'username': self.username,
            'created_at': self.created_at.isoformat(),
            'likes_count': self.likes_count,
            'comments_count': self.comments_count,
            'hashtags': self.hashtags,
            'media_type': self.media_type,
            'platform': self.platform
        }


class InstagramMockAPI:
    """Mock Instagram API for generating synthetic posts."""
    
    TEMPLATES = {
        'joy': [
            "Living my best life ✨ #blessed #goodvibes #happy #lifestyle",
            "Can't stop smiling! 😊 #happiness #positivity #love",
            "Today was perfect! 🌟 #grateful #amazing #bestday",
            "Spreading good vibes only! 🌈 #positivevibes #joy #blessed",
        ],
        'anger': [
            "Fed up with fake people 😤 #real #truth #done",
            "Some people really test my patience #frustrated #enough",
            "No more tolerating negativity 🔥 #boundaries #selfcare",
            "Speaking my truth, like it or not #authentic #rage",
        ],
        'sadness': [
            "Healing takes time 💔 #healing #growth #journey",
            "Missing you always 🕊️ #memories #love #forever",
            "Rainy day mood 🌧️ #melancholy #thoughts #reflection",
            "Sometimes silence says it all #sad #feelings",
        ],
        'fear': [
            "Stepping out of my comfort zone 😰 #anxious #growth",
            "Facing my fears, one day at a time #brave #scared",
            "Uncertain future but pushing forward #anxiety #hope",
            "The unknown is scary but necessary #fear #courage",
        ],
        'surprise': [
            "WHAT JUST HAPPENED?! 😱 #shocked #surprise #omg",
            "Did NOT expect this! 🤯 #unexpected #wow #amazed",
            "Life is full of surprises! #mindblown #incredible",
            "Plot twist! 😲 #unexpected #crazy #wow",
        ],
        'disgust': [
            "Some things should never happen #disappointed #no",
            "The audacity of some people 🤢 #toxic #done",
            "Not here for this energy #disgusted #byebye",
            "Draw the line somewhere #unacceptable #enough",
        ]
    }
    
    # Multi-domain content templates for Instagram
    DOMAIN_TEMPLATES = {
        'fashion': [
            "OOTD: Sustainable vintage vibes today 🌿👗",
            "New collection drop! Obsessed with these colors 🎨✨",
            "Streetwear essentials. Hoodie season is here 🔥",
            "Minimalist wardrobe goals. Less is more 🤍",
            "Luxury bag unboxing! A dream come true 👜💫",
            "Summer fit check! Ready for the beach 🏖️👙",
            "Styling my new boots for fall. Which look is your fav? 1, 2, or 3? 👢🍂",
        ],
        'food': [
            "Sunday brunch spread! Avocado toast and endless mimosas 🥑🥂",
            "Homemade pasta night! 🍝🇮🇹 Made from scratch with love",
            "Sushi platter of dreams 🍣🥢 Fresh and delicious",
            "Healthy bowl for lunch. Quinoa, kale, and all the veggies 🥗💚",
            "Chocolate lava cake... pure indulgence 🍫🍰",
            "Exploring the local street food market! So many smells and tastes 🌮🍜",
            "Coffee art on point this morning ☕🦢",
        ],
        'meme': [
            "Tag a friend who does this 😂👇",
            "Current mood: hiding under a blanket until Monday is over 🐢",
            "When the food finally arrives... 🤩🤤",
            "Me explaining my conspiracy theories to my cat 🐈👽",
            "Scrolling through Instagram instead of sleeping like... 📱👀",
            "That moment when you realize you forgot your headphones 😱🎧",
            "Sending this to the group chat immediately 🤣💀",
        ],
        'lifestyle': [
            "Morning routine: Gym, meditation, coffee. Sets the tone for the day 🧘‍♀️💪☕",
            "Travel diary: Bali sunsets are unlike anything else 🌅✈️",
            "New gaming setup is complete! RGB everything 🌈🖥️",
            "Current read: 'Atomic Habits'. Changing my life one page at a time 📖✨",
            "Productivity hack: Pomodoro technique + Lofi beats 🍅🎵",
            "Self-care Sunday: Face mask, bath, and relaxation 🛁🕯️",
        ],
        'entertainment': [
            "Red carpet ready! ✨💃",
            "Concert photo dump! 📸🎤 Best night of my life!",
            "Netflix and chill setup using my new projector 📽️🍿",
            "Backstage pass access! 🎫🤫",
            "Cosplay progress: 90% done! developing the armor was tough but worth it 🤖🧵",
        ],
        'sports': [
            "Game day fit! Jersey on and ready to cheer 🏀👕",
            "POV: Court side seats! 🤩🏀",
            "Gym selfie because if you didn't post it, did you really workout? 🏋️‍♂️🤳",
            "Training camp starts today. rigorous but rewarding 🏈🏃",
            "Championship trophy! 🏆🥇 We did it team!",
            "Golf course views this morning were immaculate ⛳☀️",
        ],
        'politics': [
            "I voted! 🗳️ and got the sticker to prove it. Go exercise your right! 🇺🇸",
            "Attending the climate march today. There is no Planet B 🌍✊",
            "Behind the scenes at the campaign rally 📢🇺🇸",
            "Reading up on the new policies over coffee. Staying informed is sexy ☕📰",
            "Community cleanup day! Politics starts at the local level 🏘️♻️",
        ]
    }

    USERNAMES = [
        "lifestyle_lover", "daily_inspo", "travel_dreams", "fitness_journey",
        "foodie_vibes", "art_creator", "music_soul", "nature_child",
        "fashion_icon", "meme_lord", "tech_guru", "healthy_living"
    ]
    
    MEDIA_TYPES = ["image", "carousel", "video", "reel"]
    
    def __init__(self, seed: Optional[int] = None):
        if seed:
            random.seed(seed)
        self.post_count = 0
    
    def _extract_hashtags(self, text: str) -> List[str]:
        return [w for w in text.split() if w.startswith('#')]

    def get_posts(self, count: int = 10) -> List[InstagramPost]:
        """Fetch simulated Instagram posts."""
        from .content_data import DOMAIN_USERS, GENERAL_USERS, HASHTAGS
        
        posts = []
        base_time = datetime.now()
        
        for i in range(count):
            # Default to generic
            domain = None
            username = random.choice(GENERAL_USERS)
            
            # Generate domain-specific content
            if random.random() < 0.8:  # 80% chance for domain-specific (Insta is niche-heavy)
                domain = random.choice(list(self.DOMAIN_TEMPLATES.keys()))
                text = random.choice(self.DOMAIN_TEMPLATES[domain])
                
                # Assign domain-specific user
                if domain in DOMAIN_USERS and random.random() < 0.8:
                    username = random.choice(DOMAIN_USERS[domain])
                    
                # Inject specific hashtags
                extracted_tags = []
                if domain in HASHTAGS:
                   category = domain
                   if domain == 'lifestyle' and 'food' in text.lower(): category = 'food'
                   
                   # Instagram uses more tags
                   extracted_tags = random.sample(HASHTAGS.get(category, HASHTAGS[domain]), k=random.randint(2, 4))
                   text += " " + " ".join(extracted_tags)
                   
            else:
                emotion = random.choice(list(self.TEMPLATES.keys()))
                text = random.choice(self.TEMPLATES[emotion])
                # Generic templates have no tags
                extracted_tags = []

            post = InstagramPost(
                id=str(uuid.uuid4()),
                caption=text, # Field name is caption for Insta
                user_id=str(uuid.uuid4())[:12],
                username=username,
                created_at=base_time - timedelta(seconds=random.randint(0, 3600)),
                hashtags=extracted_tags,
                likes_count=random.randint(10, 5000),
                comments_count=random.randint(0, 300),
                media_type=random.choice(self.MEDIA_TYPES)
            )
            posts.append(post)
            self.post_count += 1
            
        return posts
    
    def stream_posts(self, batch_size: int = 5) -> List[InstagramPost]:
        """Simulate streaming posts."""
        return self.get_posts(count=batch_size)
