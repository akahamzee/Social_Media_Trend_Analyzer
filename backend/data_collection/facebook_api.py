"""
Mock Facebook API for simulating post collection.
"""

import random
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import uuid


@dataclass
class FacebookPost:
    """Represents a Facebook post."""
    id: str
    text: str
    user_id: str
    user_name: str
    created_at: datetime
    reactions: Dict[str, int]
    comments_count: int
    shares_count: int
    hashtags: List[str]
    platform: str = "facebook"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'text': self.text,
            'user_id': self.user_id,
            'user_name': self.user_name,
            'created_at': self.created_at.isoformat(),
            'reactions': self.reactions,
            'comments_count': self.comments_count,
            'shares_count': self.shares_count,
            'hashtags': self.hashtags,
            'platform': self.platform
        }


class FacebookMockAPI:
    """Mock Facebook API for generating synthetic posts."""
    
    TEMPLATES = {
        'joy': [
            "Feeling blessed today! Life is beautiful 🌈 #grateful #blessed",
            "Just received amazing news! So happy right now! 🎊",
            "Celebrating another milestone! Thank you all for the support! 🙏",
            "Best weekend ever with the family! ❤️ #familytime #happiness",
        ],
        'anger': [
            "Seriously frustrated with the current situation. Something needs to change!",
            "Can't believe what I just witnessed. This is NOT okay! 😤",
            "Why is this still happening in 2024?! #frustrated #change",
            "I've had enough of this nonsense. Time to speak up! 🔥",
        ],
        'sadness': [
            "Missing someone special today. The memories never fade. 💔",
            "Some days are harder than others. Trying to stay strong. 😢",
            "Reflecting on the past. Wish I could go back sometimes.",
            "Heavy heart today. Sending love to everyone going through tough times.",
        ],
        'fear': [
            "Worried about what the future holds. Uncertainty is overwhelming.",
            "Trying to stay positive but feeling anxious about everything. 😰",
            "So many unknowns right now. Taking it one day at a time.",
            "The news lately has been really concerning. #worried",
        ],
        'surprise': [
            "YOU WON'T BELIEVE what just happened! 😱 Check this out!",
            "Completely unexpected turn of events! Mind = blown! 🤯",
            "Life never stops surprising me! This was NOT on the plan!",
            "Wait... is this real?! Someone pinch me! 😲",
        ],
        'disgust': [
            "Absolutely appalled by what I'm seeing. Do better, people.",
            "This makes me sick. We need to address this immediately. 🤢",
            "Disappointed doesn't even begin to describe it. #shameful",
            "Lost all respect. This behavior is unacceptable.",
        ]
    }
    
    REACTION_TYPES = ['like', 'love', 'haha', 'wow', 'sad', 'angry']
    
    # Multi-domain content templates for Facebook
    DOMAIN_TEMPLATES = {
        'fashion': [
            "Asking for advice: Where do you guys shop for affordable work clothes? Looking for business casual. 👔👗",
            "Found this amazing vintage shop downtown today! Look at this jacket I scored for $20! 🧥😲",
            "My daughter looked so beautiful in her prom dress last night! So proud. ❤️💃",
            "Does anyone have recommendations for comfortable walking shoes for my trip to Europe? 👟🌍",
            "Just reorganized my entire closet. Feels so good to declutter! 🧹👕",
        ],
        'food': [
            "Tried that new Italian place on Main St. last night. The lasagna was to die for! Highly recommend. 🍝🇮🇹",
            "Made my grandmother's famous apple pie recipe today. The whole house smells amazing! 🍎🥧",
            "Does anyone want to join us for a potluck this weekend? I'm bringing my spicy chili! 🌶️🍖",
            "Trying to eat healthier this year. Any good salad recipes that aren't boring? 🥗🥦",
            "Best burger in town, hands down! You have to try their secret sauce. 🍔🍟",
        ],
        'meme': [
            "This is so me on Mondays! 😂 Who else relates?",
            "Shared from a friend: 'Why is adulthood just constantly figuring out what to make for dinner?' 🤣",
            "Tag a friend who would totally do this! 👇🤕",
            "Saw this and thought of our group immediately! crying laughing emoji 😂💀",
            "The accuracy of this is painful! 😅",
        ],
        'lifestyle': [
            "So excited to announce that we are moving to our dream home next month! 🏡🔑",
            "Just finished reading 'The Midnight Library'. What a beautiful book! Any other book club recommendations? 📚✨",
            "Finally committed to my fitness journey. Day 1 at the gym was tough but worth it! 💪🏋️‍♂️",
            "Planning our family vacation to Disney World! The kids are going to flip! 🏰✨",
            "Spent the day gardening. My tomatoes are finally coming in! 🍅🌱",
            "Anyone interested in a local hiking group? Looking to explore more trails this summer! 🥾🌲",
        ],
        'entertainment': [
            "Who else is watching the season finale tonight?! I'm on the edge of my seat! 😱📺",
            "Just came back from the cinema. The new biopic was incredibly moving. A must-watch. 🎬😢",
            "Taking the kids to see the new animated movie this weekend. Any reviews from other parents? 🍿👨‍👩‍👧‍👦",
            "Can we talk about that halftime show?! Absolutely legendary performance! 🎤🔥",
            "Binge-watching 90s sitcoms this weekend. The nostalgia is real! 😂📺",
        ],
        'sports': [
            "So proud of our local high school team for making it to the state championships! Go Tigers! 🐯🏈",
            "Does anyone have extra tickets for the baseball game this Saturday? Looking for 2. ⚾🎫",
            "Unbelievable game last night! I was screaming at the TV the whole time! 🏀🙌",
            "Getting the kids signed up for soccer league. Time to be a soccer mom again! ⚽🚙",
            "Who's hosting a Super Bowl party this year? I'll bring the dip! 🏈🥑",
        ],
        'politics': [
            "Just cast my vote! It's important to make your voice heard in local elections. 🗳️🇺🇸",
            "Concerned about the new zoning laws proposed for our neighborhood. We should attend the town hall. 🏘️📢",
            "Interesting article about the economic outlook for next year. Worth a read. 📈🤔",
            "Regardless of who you support, it's vital to stay informed on the issues. 📰🎓",
            "Volunteering at the polling station today. Great to see so many people turning out! 🇺🇸👋",
        ]
    }
    
    NAMES = [
        "John Smith", "Sarah Johnson", "Michael Brown", "Emily Davis",
        "David Wilson", "Jennifer Taylor", "Robert Anderson", "Lisa Martin",
        "James Thompson", "Mary White", "William Garcia", "Patricia Martinez"
    ]
    
    def __init__(self, seed: Optional[int] = None):
        if seed:
            random.seed(seed)
        self.post_count = 0
    
    def _generate_reactions(self) -> Dict[str, int]:
        """Generate random reaction counts."""
        reactions = {}
        for reaction_type in self.REACTION_TYPES:
            if random.random() < 0.7:
                reactions[reaction_type] = random.randint(0, 500)
        return reactions
    
    def _extract_hashtags(self, text: str) -> List[str]:
        return [w for w in text.split() if w.startswith('#')]

    def get_posts(self, count: int = 10) -> List[FacebookPost]:
        """Fetch simulated Facebook posts."""
        from .content_data import DOMAIN_USERS, GENERAL_USERS, HASHTAGS
        
        posts = []
        base_time = datetime.now()
        
        for i in range(count):
            # Default to generic
            domain = None
            username = random.choice(GENERAL_USERS)
            
            # Generate domain-specific content
            if random.random() < 0.7:  # 70% chance for domain-specific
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
                    
                    extracted_tags = random.sample(HASHTAGS.get(category, HASHTAGS[domain]), k=random.randint(1, 2))
                    text += " " + " ".join(extracted_tags)
                    
            else:
                # Generic content
                emotion = random.choice(list(self.TEMPLATES.keys()))
                text = random.choice(self.TEMPLATES[emotion])
                extracted_tags = []

            post = FacebookPost(
                id=str(uuid.uuid4()),
                text=text,
                user_id=str(uuid.uuid4())[:12],
                user_name=username,
                created_at=base_time - timedelta(seconds=random.randint(0, 7200)),
                hashtags=extracted_tags,
                reactions={
                    'like': random.randint(0, 500),
                    'love': random.randint(0, 200),
                    'wow': random.randint(0, 50),
                    'haha': random.randint(0, 100),
                    'sad': random.randint(0, 20),
                    'angry': random.randint(0, 20)
                },
                comments_count=random.randint(0, 100),
                shares_count=random.randint(0, 50)
            )
            posts.append(post)
            self.post_count += 1
            
        return posts
    
    def stream_posts(self, batch_size: int = 5) -> List[FacebookPost]:
        """Simulate streaming posts."""
        return self.get_posts(count=batch_size)
