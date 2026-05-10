import sys
import os
import pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from backend.classification.fashion_classifier import FashionClassifier
from backend.classification.meme_classifier import MemeClassifier
from backend.classification.food_classifier import FoodClassifier
from backend.classification.lifestyle_classifier import LifestyleClassifier

class TestDataLoading:
    """Test valid loading of JSON datasets."""
    
    def test_fashion_loading(self):
        classifier = FashionClassifier()
        # Check if keyword map is populated
        assert classifier.keyword_map.size > 100
        # Check specific new keywords
        assert classifier.keyword_map.get("gorpcore") is not None
        assert classifier.keyword_map.get("quiet luxury") is not None # Bigram check stored? 
        # Actually my implementation stores "quiet luxury" in valid keys only if I put "quiet luxury" in keys.
        # The JSON does contain "quiet luxury", so it should be in there.

    def test_meme_loading(self):
        classifier = MemeClassifier()
        assert classifier.keyword_map.size > 100
        assert classifier.keyword_map.get("skibidi") is not None
        assert classifier.keyword_map.get("no cap") is not None

    def test_food_loading(self):
        classifier = FoodClassifier()
        assert classifier.keyword_map.size > 100
        assert classifier.keyword_map.get("pad thai") is not None

    def test_lifestyle_loading(self):
        classifier = LifestyleClassifier()
        assert classifier.keyword_map.size > 100
        assert classifier.keyword_map.get("elden ring") is not None

class TestClassificationLogic:
    """Test n-gram classification logic."""

    def test_bigram_detection(self):
        classifier = FoodClassifier()
        text = "I love eating pad thai for dinner"
        result = classifier.classify(text)
        
        # Should detect 'pad thai' which maps to 'asian'
        assert result['dominant_category'] == 'asian'
        assert result['confidence'] > 0.0
        
        # Verify matched keywords contain the bigram
        matches = [m[0] for m in result['matched_keywords']]
        assert "pad thai" in matches

    def test_trigram_detection(self):
        classifier = LifestyleClassifier()
        text = "I play league of legends every day"
        result = classifier.classify(text)
        
        # 'league of legends' is in the JSON under gaming
        assert result['dominant_category'] == 'gaming'
        matches = [m[0] for m in result['matched_keywords']]
        assert "league of legends" in matches

    def test_mixed_categories(self):
        classifier = FashionClassifier()
        text = "wearing supreme hoodie with vintage jeans"
        result = classifier.classify(text)
        
        # Should detect streetwear (supreme, hoodie) and vintage (vintage) and casual (jeans)
        scores = result['scores']
        assert scores['streetwear'] > 0
        assert scores['vintage'] > 0
        
        # Dominant should likely be streetwear due to weight
        assert result['dominant_category'] is not None

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
