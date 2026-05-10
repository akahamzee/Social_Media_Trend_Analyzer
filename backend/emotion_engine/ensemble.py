"""
Emotion Ensemble Classifier.

Combines lexicon-based and transformer-based classifiers using weighted ensemble.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

from .lexicon_classifier import LexiconEmotionClassifier, EmotionScores
from .transformer_classifier import TransformerEmotionClassifier, TransformerPrediction


@dataclass
class EnsemblePrediction:
    """Combined prediction from ensemble classifier."""
    emotions: Dict[str, float]
    lexicon_scores: EmotionScores
    transformer_prediction: TransformerPrediction
    confidence: float
    dominant_emotion: str
    dominant_score: float
    
    def to_dict(self) -> Dict:
        return {
            'emotions': self.emotions,
            'lexicon_scores': self.lexicon_scores.to_dict(),
            'transformer_scores': self.transformer_prediction.emotions,
            'confidence': self.confidence,
            'dominant_emotion': self.dominant_emotion,
            'dominant_score': self.dominant_score
        }


class EmotionEnsemble:
    """
    Ensemble classifier combining lexicon and transformer approaches.
    
    Uses weighted averaging to combine predictions:
    - Lexicon: Fast, interpretable, good for explicit emotion words
    - Transformer: Context-aware, handles nuance and implicit emotions
    
    The ensemble provides more robust predictions than either alone.
    """
    
    EMOTIONS = ['joy', 'anger', 'sadness', 'fear', 'disgust', 'surprise']
    
    def __init__(self, 
                 lexicon_weight: float = 0.4,
                 transformer_weight: float = 0.6):
        """
        Initialize ensemble classifier.
        
        Args:
            lexicon_weight: Weight for lexicon classifier (0-1)
            transformer_weight: Weight for transformer classifier (0-1)
        """
        if not (0 <= lexicon_weight <= 1) or not (0 <= transformer_weight <= 1):
            raise ValueError("Weights must be between 0 and 1")
        
        total = lexicon_weight + transformer_weight
        self.lexicon_weight = lexicon_weight / total
        self.transformer_weight = transformer_weight / total
        
        self.lexicon_classifier = LexiconEmotionClassifier()
        self.transformer_classifier = TransformerEmotionClassifier()
    
    def _normalize_lexicon_scores(self, scores: EmotionScores) -> Dict[str, float]:
        """Normalize lexicon scores to probabilities."""
        score_dict = scores.to_dict()
        total = sum(score_dict.values())
        
        if total == 0:
            # Equal distribution if no scores
            return {e: 1/6 for e in self.EMOTIONS}
        
        return {e: s / total for e, s in score_dict.items()}
    
    def predict(self, text: str, tokens: Optional[List[str]] = None) -> EnsemblePrediction:
        """
        Predict emotions using ensemble.
        
        Args:
            text: Raw text for transformer
            tokens: Preprocessed tokens for lexicon (if None, text is tokenized)
            
        Returns:
            EnsemblePrediction with combined scores
        """
        # Get lexicon prediction
        if tokens:
            lexicon_scores = self.lexicon_classifier.classify(tokens)
        else:
            lexicon_scores = self.lexicon_classifier.classify_text(text)
        
        # Get transformer prediction
        transformer_pred = self.transformer_classifier.predict(text)
        
        # Normalize lexicon scores to probabilities
        lexicon_probs = self._normalize_lexicon_scores(lexicon_scores)
        
        # Combine with weighted average
        combined = {}
        for emotion in self.EMOTIONS:
            lexicon_score = lexicon_probs.get(emotion, 0)
            transformer_score = transformer_pred.emotions.get(emotion, 0)
            combined[emotion] = (
                self.lexicon_weight * lexicon_score +
                self.transformer_weight * transformer_score
            )
        
        # Normalize combined scores
        total = sum(combined.values())
        if total > 0:
            combined = {e: s / total for e, s in combined.items()}
        
        # Find dominant emotion
        dominant = max(combined, key=combined.get)
        dominant_score = combined[dominant]
        
        # Calculate ensemble confidence
        # Higher if both classifiers agree
        lexicon_dom, _ = lexicon_scores.dominant_emotion()
        transformer_dom, _ = transformer_pred.dominant_emotion()
        
        agreement_bonus = 0.1 if lexicon_dom == transformer_dom else 0
        confidence = min(dominant_score + agreement_bonus, 1.0)
        
        return EnsemblePrediction(
            emotions=combined,
            lexicon_scores=lexicon_scores,
            transformer_prediction=transformer_pred,
            confidence=confidence,
            dominant_emotion=dominant,
            dominant_score=dominant_score
        )
    
    def predict_batch(self, texts: List[str], 
                      tokens_list: Optional[List[List[str]]] = None) -> List[EnsemblePrediction]:
        """
        Predict emotions for multiple texts.
        
        Args:
            texts: List of raw texts
            tokens_list: Optional list of token lists
            
        Returns:
            List of EnsemblePrediction objects
        """
        if tokens_list is None:
            tokens_list = [None] * len(texts)
        
        return [
            self.predict(text, tokens)
            for text, tokens in zip(texts, tokens_list)
        ]
    
    def get_emotion_summary(self, predictions: List[EnsemblePrediction]) -> Dict:
        """
        Get summary statistics for a list of predictions.
        
        Args:
            predictions: List of EnsemblePrediction objects
            
        Returns:
            Summary dictionary with emotion distributions
        """
        if not predictions:
            return {}
        
        # Aggregate emotions
        emotion_totals = {e: 0.0 for e in self.EMOTIONS}
        dominant_counts = {e: 0 for e in self.EMOTIONS}
        
        for pred in predictions:
            for emotion, score in pred.emotions.items():
                emotion_totals[emotion] += score
            dominant_counts[pred.dominant_emotion] += 1
        
        # Calculate averages
        n = len(predictions)
        emotion_averages = {e: t / n for e, t in emotion_totals.items()}
        dominant_distribution = {e: c / n for e, c in dominant_counts.items()}
        
        return {
            'average_scores': emotion_averages,
            'dominant_distribution': dominant_distribution,
            'total_posts': n,
            'most_common_emotion': max(dominant_counts, key=dominant_counts.get)
        }
    
    def set_weights(self, lexicon_weight: float, transformer_weight: float) -> None:
        """Update ensemble weights."""
        total = lexicon_weight + transformer_weight
        self.lexicon_weight = lexicon_weight / total
        self.transformer_weight = transformer_weight / total
    
    def get_weights(self) -> Dict[str, float]:
        """Get current ensemble weights."""
        return {
            'lexicon': self.lexicon_weight,
            'transformer': self.transformer_weight
        }
