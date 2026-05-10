"""
Emoji Mapper for converting emojis to text.

Maps emojis to their semantic meaning for emotion analysis.
"""

from typing import Dict, Optional
import re


class EmojiMapper:
    """
    Maps emojis to text descriptions for emotion analysis.
    
    Uses a dictionary (hash table) for O(1) lookup.
    """
    
    # Comprehensive emoji to text mapping with emotion hints
    EMOJI_MAP: Dict[str, str] = {
        # Happy/Joy
        '😀': 'grinning face happy',
        '😃': 'grinning face big eyes happy excited',
        '😄': 'grinning face smiling eyes happy',
        '😁': 'beaming face smiling eyes happy',
        '😆': 'grinning squinting face laughing happy',
        '😅': 'grinning face sweat relief nervous happy',
        '🤣': 'rolling floor laughing hilarious',
        '😂': 'face tears joy laughing happy',
        '🙂': 'slightly smiling face content',
        '😊': 'smiling face blush happy warm',
        '😇': 'smiling face halo innocent angel',
        '🥰': 'smiling face hearts love adore',
        '😍': 'heart eyes love adore',
        '🤩': 'star struck excited amazed',
        '😘': 'face blowing kiss love affection',
        '😗': 'kissing face love',
        '☺️': 'smiling face relaxed happy',
        '😚': 'kissing closed eyes love',
        '😙': 'kissing smiling eyes love',
        '🥲': 'smiling face tear bittersweet',
        '😋': 'face savoring food yummy delicious',
        '😛': 'face tongue playful silly',
        '😜': 'winking face tongue playful joking',
        '🤪': 'zany face crazy wild silly',
        '😝': 'squinting face tongue playful',
        '🤑': 'money mouth face rich greedy',
        
        # Love
        '❤️': 'red heart love',
        '🧡': 'orange heart love warm',
        '💛': 'yellow heart love friendship',
        '💚': 'green heart love nature',
        '💙': 'blue heart love trust',
        '💜': 'purple heart love',
        '🖤': 'black heart love dark',
        '🤍': 'white heart love pure',
        '🤎': 'brown heart love',
        '💕': 'two hearts love',
        '💞': 'revolving hearts love',
        '💓': 'beating heart love',
        '💗': 'growing heart love',
        '💖': 'sparkling heart love',
        '💘': 'heart arrow love cupid',
        '💝': 'heart ribbon love gift',
        
        # Sad
        '😔': 'pensive face sad thoughtful',
        '😞': 'disappointed face sad',
        '😟': 'worried face concerned anxious',
        '😕': 'confused face uncertain',
        '🙁': 'slightly frowning face sad',
        '☹️': 'frowning face sad unhappy',
        '😢': 'crying face sad tears',
        '😭': 'loudly crying face very sad sobbing',
        '😿': 'crying cat sad',
        '😥': 'sad relieved face',
        '😰': 'anxious face sweat worried nervous',
        '😨': 'fearful face scared afraid',
        '💔': 'broken heart sad heartbreak',
        
        # Angry
        '😠': 'angry face mad upset',
        '😡': 'pouting face very angry furious',
        '🤬': 'face symbols mouth cursing angry',
        '😤': 'face steam nose frustrated angry',
        '👿': 'angry face horns devil mad',
        '💢': 'anger symbol mad furious',
        '🔥': 'fire hot burning intense',
        
        # Fear/Worry
        '😰': 'anxious face sweat worried',
        '😨': 'fearful face scared afraid terrified',
        '😱': 'face screaming fear horror shocked',
        '🥶': 'cold face freezing scared',
        '😳': 'flushed face embarrassed shocked',
        '🤯': 'exploding head mind blown shocked',
        '😬': 'grimacing face awkward nervous',
        
        # Surprise
        '😮': 'face open mouth surprised',
        '😯': 'hushed face surprised quiet',
        '😲': 'astonished face shocked surprised',
        '😱': 'face screaming fear surprised shocked',
        '🤯': 'exploding head mind blown surprised',
        '😳': 'flushed face surprised embarrassed',
        '🙀': 'weary cat surprised shocked',
        '❗': 'exclamation mark surprised important',
        '❓': 'question mark confused curious',
        '⁉️': 'exclamation question surprised confused',
        
        # Disgust
        '🤢': 'nauseated face sick disgusted',
        '🤮': 'face vomiting sick disgusted',
        '😖': 'confounded face frustrated disgusted',
        '😣': 'persevering face frustrated',
        '🤧': 'sneezing face sick',
        '💩': 'poop pile gross',
        
        # Other emotions
        '🤔': 'thinking face pondering',
        '🧐': 'face monocle curious examining',
        '🤨': 'face raised eyebrow skeptical',
        '😐': 'neutral face expressionless',
        '😑': 'expressionless face blank',
        '😶': 'face mouth speechless',
        '🙄': 'face rolling eyes annoyed',
        '😏': 'smirking face smug knowing',
        '😴': 'sleeping face tired sleepy',
        '😪': 'sleepy face tired',
        '🥱': 'yawning face tired bored',
        '😷': 'face mask sick medical',
        '🤒': 'face thermometer sick fever',
        '🤕': 'face bandage hurt injured',
        '🤐': 'zipper mouth face secret quiet',
        
        # Hand gestures
        '👍': 'thumbs up good approve like',
        '👎': 'thumbs down bad disapprove dislike',
        '👏': 'clapping hands applause good',
        '🙌': 'raising hands celebration praise',
        '👋': 'waving hand hello goodbye',
        '🤝': 'handshake agreement deal',
        '🙏': 'folded hands prayer thanks please',
        '💪': 'flexed bicep strong power',
        '✌️': 'victory hand peace win',
        '🤞': 'crossed fingers hope luck',
        
        # Celebration
        '🎉': 'party popper celebration',
        '🎊': 'confetti ball celebration',
        '🥳': 'partying face celebration happy',
        '🎈': 'balloon party celebration',
        '🎁': 'wrapped gift present',
        '🏆': 'trophy winner champion',
        '🥇': 'first place medal winner gold',
        '⭐': 'star great excellent',
        '🌟': 'glowing star amazing excellent',
        '✨': 'sparkles magical special',
        '💫': 'dizzy star amazing',
        
        # Nature/Weather (mood indicators)
        '☀️': 'sun sunny bright happy',
        '🌈': 'rainbow hope colorful happy',
        '🌧️': 'rain cloud sad gloomy',
        '⛈️': 'thunderstorm angry intense',
        '🌩️': 'lightning cloud intense',
        '❄️': 'snowflake cold winter',
        '🌸': 'cherry blossom beautiful spring',
        '🌺': 'hibiscus beautiful',
        '🌻': 'sunflower happy bright',
        '🌹': 'rose love beautiful romantic',
    }
    
    # Emoji unicode ranges for detection
    EMOJI_PATTERN = re.compile(
        "["
        "\U0001F600-\U0001F64F"  # emoticons
        "\U0001F300-\U0001F5FF"  # symbols & pictographs
        "\U0001F680-\U0001F6FF"  # transport & map symbols
        "\U0001F1E0-\U0001F1FF"  # flags
        "\U00002702-\U000027B0"  # dingbats
        "\U0001F900-\U0001F9FF"  # supplemental symbols
        "\U00002600-\U000026FF"  # misc symbols
        "\U0001FA00-\U0001FA6F"  # chess symbols
        "\U0001FA70-\U0001FAFF"  # symbols and pictographs extended-a
        "]+",
        flags=re.UNICODE
    )
    
    def __init__(self):
        """Initialize emoji mapper."""
        pass
    
    def get_emoji_text(self, emoji: str) -> Optional[str]:
        """
        Get text description for an emoji.
        
        Uses hash table lookup - O(1) average.
        
        Args:
            emoji: Emoji character
            
        Returns:
            Text description or None if not found
        """
        return self.EMOJI_MAP.get(emoji)
    
    def extract_emojis(self, text: str) -> list:
        """Extract all emojis from text."""
        return self.EMOJI_PATTERN.findall(text)
    
    def replace_emojis(self, text: str) -> str:
        """Replace emojis with their text descriptions."""
        result = text
        
        # Find all emojis
        for emoji in self.extract_emojis(text):
            for char in emoji:
                replacement = self.EMOJI_MAP.get(char, '')
                if replacement:
                    result = result.replace(char, f' {replacement} ')
        
        # Clean up extra spaces
        result = ' '.join(result.split())
        return result
    
    def get_emoji_emotions(self, text: str) -> Dict[str, float]:
        """
        Analyze emojis in text for emotion indicators.
        
        Returns a dictionary of emotion scores based on emojis.
        """
        emotions = {
            'joy': 0.0,
            'sadness': 0.0,
            'anger': 0.0,
            'fear': 0.0,
            'surprise': 0.0,
            'disgust': 0.0,
            'love': 0.0
        }
        
        # Emotion keywords to look for in emoji descriptions
        emotion_keywords = {
            'joy': ['happy', 'joy', 'laugh', 'grin', 'smile', 'excited', 'celebration', 'party'],
            'sadness': ['sad', 'cry', 'tear', 'disappointed', 'heartbreak', 'broken'],
            'anger': ['angry', 'mad', 'furious', 'frustrated', 'upset'],
            'fear': ['fear', 'scared', 'afraid', 'worried', 'anxious', 'nervous', 'terrified'],
            'surprise': ['surprise', 'shocked', 'amazed', 'astonished', 'mind blown'],
            'disgust': ['disgust', 'sick', 'nauseated', 'vomit', 'gross'],
            'love': ['love', 'heart', 'adore', 'kiss', 'romantic']
        }
        
        for emoji_group in self.extract_emojis(text):
            for char in emoji_group:
                description = self.EMOJI_MAP.get(char, '').lower()
                if description:
                    for emotion, keywords in emotion_keywords.items():
                        for keyword in keywords:
                            if keyword in description:
                                emotions[emotion] += 1.0
                                break
        
        # Normalize scores
        total = sum(emotions.values())
        if total > 0:
            emotions = {k: v / total for k, v in emotions.items()}
        
        return emotions
