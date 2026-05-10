"""
Lexicon-Based Emotion Classifier.

Uses a hash table for O(1) emotion word lookup.
Implements weighted scoring for 6 basic emotions.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from dsa_structures.hash_table import HashTable


@dataclass
class EmotionScores:
    """Emotion scores for a text."""
    joy: float = 0.0
    anger: float = 0.0
    sadness: float = 0.0
    fear: float = 0.0
    disgust: float = 0.0
    surprise: float = 0.0
    
    def to_dict(self) -> Dict[str, float]:
        return {
            'joy': self.joy,
            'anger': self.anger,
            'sadness': self.sadness,
            'fear': self.fear,
            'disgust': self.disgust,
            'surprise': self.surprise
        }
    
    def dominant_emotion(self) -> Tuple[str, float]:
        """Get the emotion with highest score."""
        scores = self.to_dict()
        max_emotion = max(scores, key=scores.get)
        return max_emotion, scores[max_emotion]
    
    def normalize(self) -> 'EmotionScores':
        """Normalize scores to sum to 1."""
        total = sum(self.to_dict().values())
        if total == 0:
            return self
        return EmotionScores(
            joy=self.joy / total,
            anger=self.anger / total,
            sadness=self.sadness / total,
            fear=self.fear / total,
            disgust=self.disgust / total,
            surprise=self.surprise / total
        )


class LexiconEmotionClassifier:
    """
    Lexicon-based emotion classifier using hash table for word lookup.
    
    This classifier uses:
    - Custom hash table for emotion lexicon storage (O(1) lookup)
    - Weighted scoring based on word frequencies
    - Support for 6 basic emotions: joy, anger, sadness, fear, disgust, surprise
    
    DSA Used:
    - HashTable for lexicon storage and lookup
    - Arrays for score accumulation
    """
    
    # Emotion lexicon - words mapped to emotions with weights
    # Based on NRC Emotion Lexicon patterns
    EMOTION_LEXICON = {
        # Joy words
        'happy': ('joy', 1.0),
        'happiness': ('joy', 1.0),
        'joy': ('joy', 1.0),
        'joyful': ('joy', 1.0),
        'excited': ('joy', 0.9),
        'exciting': ('joy', 0.9),
        'excitement': ('joy', 0.9),
        'delighted': ('joy', 0.9),
        'pleased': ('joy', 0.8),
        'glad': ('joy', 0.8),
        'cheerful': ('joy', 0.8),
        'wonderful': ('joy', 0.9),
        'amazing': ('joy', 0.9),
        'awesome': ('joy', 0.9),
        'fantastic': ('joy', 0.9),
        'great': ('joy', 0.7),
        'good': ('joy', 0.6),
        'love': ('joy', 0.9),
        'loving': ('joy', 0.9),
        'loved': ('joy', 0.9),
        'beautiful': ('joy', 0.7),
        'blessed': ('joy', 0.8),
        'grateful': ('joy', 0.8),
        'thankful': ('joy', 0.8),
        'celebrate': ('joy', 0.9),
        'celebration': ('joy', 0.9),
        'success': ('joy', 0.8),
        'successful': ('joy', 0.8),
        'win': ('joy', 0.8),
        'winning': ('joy', 0.8),
        'won': ('joy', 0.8),
        'perfect': ('joy', 0.8),
        'best': ('joy', 0.8),
        'laugh': ('joy', 0.9),
        'laughing': ('joy', 0.9),
        'smile': ('joy', 0.8),
        'smiling': ('joy', 0.8),
        'fun': ('joy', 0.8),
        'enjoy': ('joy', 0.8),
        'enjoying': ('joy', 0.8),
        'positive': ('joy', 0.7),
        'optimistic': ('joy', 0.7),
        'hope': ('joy', 0.6),
        'hopeful': ('joy', 0.7),
        
        # Anger words
        'angry': ('anger', 1.0),
        'anger': ('anger', 1.0),
        'mad': ('anger', 0.9),
        'furious': ('anger', 1.0),
        'rage': ('anger', 1.0),
        'outrage': ('anger', 1.0),
        'outraged': ('anger', 1.0),
        'hate': ('anger', 0.9),
        'hatred': ('anger', 0.9),
        'annoyed': ('anger', 0.7),
        'annoying': ('anger', 0.7),
        'frustrated': ('anger', 0.8),
        'frustration': ('anger', 0.8),
        'irritated': ('anger', 0.7),
        'irritating': ('anger', 0.7),
        'infuriated': ('anger', 0.9),
        'upset': ('anger', 0.7),
        'enraged': ('anger', 1.0),
        'hostile': ('anger', 0.8),
        'aggressive': ('anger', 0.8),
        'violent': ('anger', 0.9),
        'unacceptable': ('anger', 0.7),
        'terrible': ('anger', 0.7),
        'awful': ('anger', 0.7),
        'disgusted': ('anger', 0.6),
        'fed': ('anger', 0.5),  # "fed up"
        'enough': ('anger', 0.4),  # "had enough"
        
        # Sadness words
        'sad': ('sadness', 1.0),
        'sadness': ('sadness', 1.0),
        'unhappy': ('sadness', 0.9),
        'depressed': ('sadness', 1.0),
        'depression': ('sadness', 1.0),
        'depressing': ('sadness', 0.9),
        'miserable': ('sadness', 0.9),
        'sorrow': ('sadness', 0.9),
        'sorrowful': ('sadness', 0.9),
        'grief': ('sadness', 1.0),
        'grieving': ('sadness', 1.0),
        'crying': ('sadness', 0.9),
        'cry': ('sadness', 0.8),
        'tears': ('sadness', 0.8),
        'tear': ('sadness', 0.7),
        'heartbroken': ('sadness', 1.0),
        'heartbreak': ('sadness', 1.0),
        'lonely': ('sadness', 0.8),
        'loneliness': ('sadness', 0.8),
        'alone': ('sadness', 0.6),
        'disappointed': ('sadness', 0.7),
        'disappointment': ('sadness', 0.7),
        'hurt': ('sadness', 0.7),
        'hurting': ('sadness', 0.7),
        'pain': ('sadness', 0.7),
        'painful': ('sadness', 0.7),
        'suffering': ('sadness', 0.8),
        'suffer': ('sadness', 0.8),
        'miss': ('sadness', 0.6),
        'missing': ('sadness', 0.6),
        'lost': ('sadness', 0.6),
        'loss': ('sadness', 0.7),
        'down': ('sadness', 0.5),
        'blue': ('sadness', 0.5),
        'melancholy': ('sadness', 0.8),
        'gloomy': ('sadness', 0.7),
        'hopeless': ('sadness', 0.9),
        'despair': ('sadness', 0.9),
        'regret': ('sadness', 0.7),
        
        # Fear words
        'fear': ('fear', 1.0),
        'fearful': ('fear', 1.0),
        'afraid': ('fear', 1.0),
        'scared': ('fear', 1.0),
        'scary': ('fear', 0.8),
        'terrified': ('fear', 1.0),
        'terror': ('fear', 1.0),
        'horrified': ('fear', 0.9),
        'horror': ('fear', 0.9),
        'frightened': ('fear', 0.9),
        'frightening': ('fear', 0.8),
        'anxious': ('fear', 0.8),
        'anxiety': ('fear', 0.8),
        'worried': ('fear', 0.7),
        'worry': ('fear', 0.7),
        'worrying': ('fear', 0.7),
        'nervous': ('fear', 0.7),
        'panic': ('fear', 0.9),
        'panicking': ('fear', 0.9),
        'dread': ('fear', 0.9),
        'dreading': ('fear', 0.8),
        'threatened': ('fear', 0.8),
        'threat': ('fear', 0.7),
        'dangerous': ('fear', 0.7),
        'danger': ('fear', 0.7),
        'alarmed': ('fear', 0.7),
        'alarming': ('fear', 0.7),
        'uncertain': ('fear', 0.5),
        'uncertainty': ('fear', 0.5),
        'uneasy': ('fear', 0.6),
        'stress': ('fear', 0.6),
        'stressed': ('fear', 0.6),
        'overwhelmed': ('fear', 0.7),
        
        # Disgust words
        'disgust': ('disgust', 1.0),
        'disgusting': ('disgust', 1.0),
        'disgusted': ('disgust', 1.0),
        'gross': ('disgust', 0.9),
        'nasty': ('disgust', 0.9),
        'revolting': ('disgust', 0.9),
        'repulsive': ('disgust', 0.9),
        'sick': ('disgust', 0.7),
        'sickening': ('disgust', 0.8),
        'vile': ('disgust', 0.9),
        'horrible': ('disgust', 0.8),
        'awful': ('disgust', 0.7),
        'appalling': ('disgust', 0.8),
        'shameful': ('disgust', 0.7),
        'shame': ('disgust', 0.6),
        'pathetic': ('disgust', 0.7),
        'contempt': ('disgust', 0.8),
        'loathe': ('disgust', 0.9),
        'loathing': ('disgust', 0.9),
        'despise': ('disgust', 0.9),
        'toxic': ('disgust', 0.7),
        'unacceptable': ('disgust', 0.6),
        
        # Surprise words
        'surprise': ('surprise', 1.0),
        'surprised': ('surprise', 1.0),
        'surprising': ('surprise', 0.9),
        'shocked': ('surprise', 0.9),
        'shock': ('surprise', 0.9),
        'shocking': ('surprise', 0.8),
        'amazed': ('surprise', 0.8),
        'astonished': ('surprise', 0.9),
        'astonishing': ('surprise', 0.9),
        'stunned': ('surprise', 0.9),
        'unexpected': ('surprise', 0.8),
        'unbelievable': ('surprise', 0.8),
        'incredible': ('surprise', 0.7),
        'wow': ('surprise', 0.8),
        'omg': ('surprise', 0.8),
        'whoa': ('surprise', 0.7),
        'mindblown': ('surprise', 0.9),
        'speechless': ('surprise', 0.8),
        'startled': ('surprise', 0.7),
        'bewildered': ('surprise', 0.7),
        'confused': ('surprise', 0.5),
        'sudden': ('surprise', 0.5),
        'plot': ('surprise', 0.4),  # "plot twist"
        'twist': ('surprise', 0.5),
    }
    
    def __init__(self):
        """Initialize the lexicon classifier with hash table storage."""
        # Use custom hash table for lexicon storage
        self.lexicon = HashTable(capacity=512)
        
        # Load lexicon into hash table
        for word, (emotion, weight) in self.EMOTION_LEXICON.items():
            self.lexicon.put(word, (emotion, weight))
        
        self.emotions = ['joy', 'anger', 'sadness', 'fear', 'disgust', 'surprise']
    
    def get_word_emotion(self, word: str) -> Optional[Tuple[str, float]]:
        """
        Look up emotion for a word using hash table.
        
        Time Complexity: O(1) average
        
        Args:
            word: Word to look up
            
        Returns:
            Tuple of (emotion, weight) or None
        """
        return self.lexicon.get(word.lower())
    
    def classify(self, tokens: List[str]) -> EmotionScores:
        """
        Classify emotions based on token list.
        
        Uses hash table lookup for each token and accumulates scores.
        
        Args:
            tokens: List of preprocessed tokens
            
        Returns:
            EmotionScores object with scores for each emotion
        """
        # Initialize score accumulators (arrays)
        scores = {emotion: 0.0 for emotion in self.emotions}
        word_counts = {emotion: 0 for emotion in self.emotions}
        
        for token in tokens:
            # O(1) hash table lookup
            result = self.lexicon.get(token.lower())
            if result:
                emotion, weight = result
                scores[emotion] += weight
                word_counts[emotion] += 1
        
        return EmotionScores(
            joy=scores['joy'],
            anger=scores['anger'],
            sadness=scores['sadness'],
            fear=scores['fear'],
            disgust=scores['disgust'],
            surprise=scores['surprise']
        )
    
    def classify_text(self, text: str) -> EmotionScores:
        """
        Classify emotions from raw text.
        
        Args:
            text: Raw text to classify
            
        Returns:
            EmotionScores object
        """
        # Simple tokenization
        tokens = text.lower().split()
        return self.classify(tokens)
    
    def classify_with_details(self, tokens: List[str]) -> Tuple[EmotionScores, Dict]:
        """
        Classify with detailed word-level breakdown.
        
        Args:
            tokens: List of preprocessed tokens
            
        Returns:
            Tuple of (EmotionScores, details dict)
        """
        scores = {emotion: 0.0 for emotion in self.emotions}
        matched_words = {emotion: [] for emotion in self.emotions}
        
        for token in tokens:
            result = self.lexicon.get(token.lower())
            if result:
                emotion, weight = result
                scores[emotion] += weight
                matched_words[emotion].append((token, weight))
        
        emotion_scores = EmotionScores(
            joy=scores['joy'],
            anger=scores['anger'],
            sadness=scores['sadness'],
            fear=scores['fear'],
            disgust=scores['disgust'],
            surprise=scores['surprise']
        )
        
        details = {
            'matched_words': matched_words,
            'total_matches': sum(len(words) for words in matched_words.values()),
            'tokens_analyzed': len(tokens)
        }
        
        return emotion_scores, details
    
    def add_word(self, word: str, emotion: str, weight: float = 1.0) -> None:
        """
        Add a word to the lexicon.
        
        Args:
            word: Word to add
            emotion: Emotion category
            weight: Weight for the word (0-1)
        """
        if emotion in self.emotions:
            self.lexicon.put(word.lower(), (emotion, weight))
    
    def get_lexicon_size(self) -> int:
        """Get the number of words in the lexicon."""
        return self.lexicon.size
