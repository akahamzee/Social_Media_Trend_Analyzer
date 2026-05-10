# Emotion Engine Package
"""
Emotion detection using lexicon-based and transformer-based approaches.
"""

from .lexicon_classifier import LexiconEmotionClassifier
from .transformer_classifier import TransformerEmotionClassifier
from .ensemble import EmotionEnsemble

__all__ = ['LexiconEmotionClassifier', 'TransformerEmotionClassifier', 'EmotionEnsemble']
