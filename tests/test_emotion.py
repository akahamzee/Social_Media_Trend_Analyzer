"""
Tests for Emotion Detection Module.
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from emotion_engine.lexicon_classifier import LexiconEmotionClassifier, EmotionScores
from emotion_engine.transformer_classifier import TransformerEmotionClassifier
from emotion_engine.ensemble import EmotionEnsemble


class TestLexiconClassifier:
    """Tests for LexiconEmotionClassifier."""
    
    def test_classify_joy(self):
        classifier = LexiconEmotionClassifier()
        tokens = ["happy", "excited", "wonderful", "day"]
        result = classifier.classify(tokens)
        
        assert result.joy > 0
        dominant, _ = result.dominant_emotion()
        assert dominant == "joy"
    
    def test_classify_anger(self):
        classifier = LexiconEmotionClassifier()
        tokens = ["angry", "furious", "hate", "frustrated"]
        result = classifier.classify(tokens)
        
        assert result.anger > 0
        dominant, _ = result.dominant_emotion()
        assert dominant == "anger"
    
    def test_classify_sadness(self):
        classifier = LexiconEmotionClassifier()
        tokens = ["sad", "crying", "lonely", "heartbroken"]
        result = classifier.classify(tokens)
        
        assert result.sadness > 0
    
    def test_classify_text(self):
        classifier = LexiconEmotionClassifier()
        result = classifier.classify_text("I am so happy and excited today!")
        
        assert result.joy > 0
    
    def test_get_word_emotion(self):
        classifier = LexiconEmotionClassifier()
        result = classifier.get_word_emotion("happy")
        
        assert result is not None
        assert result[0] == "joy"
    
    def test_add_word(self):
        classifier = LexiconEmotionClassifier()
        classifier.add_word("customword", "joy", 0.8)
        result = classifier.get_word_emotion("customword")
        
        assert result is not None


class TestTransformerClassifier:
    """Tests for TransformerEmotionClassifier."""
    
    def test_predict(self):
        classifier = TransformerEmotionClassifier()
        result = classifier.predict("I am so happy today!")
        
        assert result.emotions is not None
        assert len(result.emotions) == 6
        assert sum(result.emotions.values()) > 0.99  # Should sum to ~1
    
    def test_predict_batch(self):
        classifier = TransformerEmotionClassifier()
        texts = ["Happy day!", "So sad", "Very angry"]
        results = classifier.predict_batch(texts)
        
        assert len(results) == 3
    
    def test_get_top_emotions(self):
        classifier = TransformerEmotionClassifier()
        top = classifier.get_top_emotions("Excited about the news!", 3)
        
        assert len(top) == 3
        assert top[0][1] >= top[1][1]  # Sorted by score
    
    def test_model_info(self):
        classifier = TransformerEmotionClassifier()
        info = classifier.get_model_info()
        
        assert "model_name" in info
        assert "emotions" in info


class TestEmotionEnsemble:
    """Tests for EmotionEnsemble."""
    
    def test_predict(self):
        ensemble = EmotionEnsemble()
        result = ensemble.predict("I am extremely happy and joyful!")
        
        assert result.emotions is not None
        assert result.dominant_emotion is not None
        assert 0 <= result.confidence <= 1
    
    def test_predict_with_tokens(self):
        ensemble = EmotionEnsemble()
        tokens = ["happy", "joyful", "amazing"]
        result = ensemble.predict("I am happy and joyful and amazing!", tokens)
        
        assert result.dominant_emotion in ["joy", "surprise"]
    
    def test_weights(self):
        ensemble = EmotionEnsemble(lexicon_weight=0.7, transformer_weight=0.3)
        weights = ensemble.get_weights()
        
        assert weights["lexicon"] == 0.7
        assert weights["transformer"] == 0.3
    
    def test_set_weights(self):
        ensemble = EmotionEnsemble()
        ensemble.set_weights(0.5, 0.5)
        weights = ensemble.get_weights()
        
        assert weights["lexicon"] == 0.5
        assert weights["transformer"] == 0.5
    
    def test_get_emotion_summary(self):
        ensemble = EmotionEnsemble()
        predictions = [
            ensemble.predict("Happy day!"),
            ensemble.predict("Sad news"),
            ensemble.predict("Amazing surprise!")
        ]
        
        summary = ensemble.get_emotion_summary(predictions)
        
        assert "average_scores" in summary
        assert "total_posts" in summary
        assert summary["total_posts"] == 3


class TestEmotionScores:
    """Tests for EmotionScores dataclass."""
    
    def test_to_dict(self):
        scores = EmotionScores(joy=0.5, anger=0.1, sadness=0.1, 
                               fear=0.1, disgust=0.1, surprise=0.1)
        d = scores.to_dict()
        
        assert d["joy"] == 0.5
        assert len(d) == 6
    
    def test_dominant_emotion(self):
        scores = EmotionScores(joy=0.8, anger=0.1)
        emotion, value = scores.dominant_emotion()
        
        assert emotion == "joy"
        assert value == 0.8
    
    def test_normalize(self):
        scores = EmotionScores(joy=2.0, anger=2.0)
        normalized = scores.normalize()
        
        assert normalized.joy == normalized.anger == 0.5


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
