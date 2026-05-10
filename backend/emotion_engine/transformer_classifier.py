"""
Transformer-Based Emotion Classifier.

Uses a simulated transformer model for emotion classification.
In production, this would use HuggingFace transformers.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import random
import math


@dataclass
class TransformerPrediction:
    """Prediction from transformer model."""
    emotions: Dict[str, float]
    confidence: float
    model_name: str
    
    def dominant_emotion(self) -> Tuple[str, float]:
        """Get the emotion with highest probability."""
        max_emotion = max(self.emotions, key=self.emotions.get)
        return max_emotion, self.emotions[max_emotion]


class TransformerEmotionClassifier:
    """
    Transformer-based emotion classifier.
    
    This is a simulated version that mimics transformer behavior.
    In production, replace with actual HuggingFace model like:
    - j-hartmann/emotion-english-distilroberta-base
    - bhadresh-savani/distilbert-base-uncased-emotion
    
    The simulation uses keyword patterns and context analysis
    to generate realistic-looking predictions.
    """
    
    MODEL_NAME = "simulated-emotion-transformer-v1"
    
    # Keyword patterns for simulation (in production, model handles this)
    EMOTION_PATTERNS = {
        'joy': [
            'happy', 'joy', 'excited', 'amazing', 'wonderful', 'love',
            'great', 'awesome', 'fantastic', 'celebrate', 'blessed',
            'grateful', 'best', 'perfect', 'beautiful', 'smile', 'laugh',
            '😊', '😄', '🎉', '❤️', '😍', '🥳', '✨'
        ],
        'anger': [
            'angry', 'mad', 'furious', 'hate', 'annoyed', 'frustrated',
            'outrage', 'unacceptable', 'terrible', 'awful',
            '😠', '😡', '🤬', '😤', '💢'
        ],
        'sadness': [
            'sad', 'depressed', 'unhappy', 'crying', 'tears', 'lonely',
            'heartbroken', 'miss', 'lost', 'pain', 'hurt', 'grief',
            '😢', '😭', '💔', '😞', '😔'
        ],
        'fear': [
            'afraid', 'scared', 'fear', 'terrified', 'anxious', 'worried',
            'nervous', 'panic', 'dread', 'horror', 'uncertain',
            '😰', '😨', '😱', '😬'
        ],
        'disgust': [
            'disgusting', 'gross', 'nasty', 'horrible', 'awful', 'sick',
            'revolting', 'pathetic', 'shame', 'toxic',
            '🤢', '🤮', '😖'
        ],
        'surprise': [
            'surprised', 'shocked', 'amazed', 'unexpected', 'wow', 'omg',
            'unbelievable', 'incredible', 'sudden', 'plot twist',
            '😱', '🤯', '😲', '😮'
        ]
    }
    
    def __init__(self, use_gpu: bool = False):
        """
        Initialize the transformer classifier.
        
        Args:
            use_gpu: Whether to use GPU (simulated, no effect)
        """
        self.use_gpu = use_gpu
        self.emotions = ['joy', 'anger', 'sadness', 'fear', 'disgust', 'surprise']
        self._is_loaded = True
    
    def _softmax(self, scores: List[float]) -> List[float]:
        """Apply softmax to convert scores to probabilities."""
        max_score = max(scores)
        exp_scores = [math.exp(s - max_score) for s in scores]
        sum_exp = sum(exp_scores)
        return [s / sum_exp for s in exp_scores]
    
    def _analyze_text(self, text: str) -> Dict[str, float]:
        """
        Analyze text using keyword patterns.
        
        This simulates transformer attention mechanism.
        """
        text_lower = text.lower()
        scores = {emotion: 0.0 for emotion in self.emotions}
        
        # Count keyword matches
        for emotion, keywords in self.EMOTION_PATTERNS.items():
            for keyword in keywords:
                if keyword in text_lower:
                    # Weight by keyword position (early = more important)
                    pos = text_lower.find(keyword)
                    position_weight = 1.0 - (pos / (len(text_lower) + 1)) * 0.3
                    scores[emotion] += position_weight
        
        # Add contextual analysis (simulated)
        # Exclamation marks indicate intensity
        exclamation_count = text.count('!')
        if exclamation_count > 0:
            max_emotion = max(scores, key=scores.get)
            scores[max_emotion] += exclamation_count * 0.2
        
        # Questions might indicate surprise or fear
        if '?' in text:
            scores['surprise'] += 0.3
            scores['fear'] += 0.2
        
        # Add small random noise (simulates model uncertainty)
        for emotion in scores:
            scores[emotion] += random.uniform(0, 0.1)
        
        # Ensure positive scores
        min_score = min(scores.values())
        if min_score < 0:
            for emotion in scores:
                scores[emotion] -= min_score
        
        # Apply softmax for probabilities
        score_list = [scores[e] for e in self.emotions]
        probs = self._softmax(score_list)
        
        return {e: p for e, p in zip(self.emotions, probs)}
    
    def predict(self, text: str) -> TransformerPrediction:
        """
        Predict emotions for a single text.
        
        Args:
            text: Input text
            
        Returns:
            TransformerPrediction with emotion probabilities
        """
        emotions = self._analyze_text(text)
        
        # Calculate confidence based on probability distribution
        max_prob = max(emotions.values())
        second_max = sorted(emotions.values())[-2]
        confidence = max_prob - second_max  # Higher if clear winner
        
        return TransformerPrediction(
            emotions=emotions,
            confidence=min(confidence + 0.5, 1.0),  # Adjust confidence
            model_name=self.MODEL_NAME
        )
    
    def predict_batch(self, texts: List[str]) -> List[TransformerPrediction]:
        """
        Predict emotions for multiple texts.
        
        Args:
            texts: List of input texts
            
        Returns:
            List of TransformerPrediction objects
        """
        return [self.predict(text) for text in texts]
    
    def get_top_emotions(self, text: str, top_k: int = 3) -> List[Tuple[str, float]]:
        """
        Get top k emotions for a text.
        
        Args:
            text: Input text
            top_k: Number of top emotions to return
            
        Returns:
            List of (emotion, probability) tuples
        """
        prediction = self.predict(text)
        sorted_emotions = sorted(
            prediction.emotions.items(), 
            key=lambda x: x[1], 
            reverse=True
        )
        return sorted_emotions[:top_k]
    
    def is_loaded(self) -> bool:
        """Check if model is loaded."""
        return self._is_loaded
    
    def get_model_info(self) -> Dict:
        """Get model information."""
        return {
            'model_name': self.MODEL_NAME,
            'emotions': self.emotions,
            'is_loaded': self._is_loaded,
            'use_gpu': self.use_gpu,
            'description': 'Simulated transformer classifier for emotion detection'
        }


# Optional: Real transformer implementation (commented out)
# Uncomment and install transformers package to use real model
"""
try:
    from transformers import pipeline
    
    class RealTransformerClassifier:
        def __init__(self, model_name="j-hartmann/emotion-english-distilroberta-base"):
            self.classifier = pipeline(
                "text-classification",
                model=model_name,
                return_all_scores=True
            )
            self.model_name = model_name
        
        def predict(self, text: str) -> TransformerPrediction:
            results = self.classifier(text)[0]
            emotions = {r['label'].lower(): r['score'] for r in results}
            max_score = max(r['score'] for r in results)
            return TransformerPrediction(
                emotions=emotions,
                confidence=max_score,
                model_name=self.model_name
            )
except ImportError:
    pass
"""
