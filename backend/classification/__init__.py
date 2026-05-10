"""
Classification Module for Multi-Domain Analytics.

Provides classifiers for:
- Fashion interests
- Food preferences
- Meme engagement patterns
- Lifestyle interests
- Extended emotions (sarcasm, excitement, boredom, curiosity)
"""

from .fashion_classifier import FashionClassifier
from .food_classifier import FoodClassifier
from .meme_classifier import MemeClassifier
from .lifestyle_classifier import LifestyleClassifier
from .entertainment_classifier import EntertainmentClassifier
from .sports_classifier import SportsClassifier
from .politics_classifier import PoliticsClassifier
from .extended_emotion_classifier import ExtendedEmotionClassifier

__all__ = [
    'FashionClassifier',
    'FoodClassifier',
    'MemeClassifier',
    'LifestyleClassifier',
    'EntertainmentClassifier',
    'SportsClassifier',
    'PoliticsClassifier',
    'ExtendedEmotionClassifier'
]
