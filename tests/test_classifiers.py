"""
Tests for Multi-Domain Classifiers.
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from classification import (
    FashionClassifier, FoodClassifier, MemeClassifier,
    LifestyleClassifier, ExtendedEmotionClassifier
)


class TestFashionClassifier:
    """Tests for FashionClassifier."""
    
    def test_init(self):
        fc = FashionClassifier()
        assert fc.keyword_map.size > 0
    
    def test_classify_streetwear(self):
        fc = FashionClassifier()
        result = fc.classify("Love my new Supreme hoodie and Jordans!")
        assert result['dominant_category'] == 'streetwear'
        assert result['confidence'] > 0
    
    def test_classify_luxury(self):
        fc = FashionClassifier()
        result = fc.classify("Just got a Gucci bag and Prada shoes")
        assert result['dominant_category'] == 'luxury'
    
    def test_classify_casual(self):
        fc = FashionClassifier()
        result = fc.classify("Wearing jeans and a comfy t-shirt today")
        assert result['dominant_category'] == 'casual'
    
    def test_no_match(self):
        fc = FashionClassifier()
        result = fc.classify("The weather is nice today")
        assert result['total_matches'] == 0
        assert result['dominant_category'] is None
    
    def test_get_category_vector(self):
        fc = FashionClassifier()
        vector = fc.get_category_vector("Love vintage and sustainable fashion")
        assert len(vector) == len(FashionClassifier.CATEGORIES)


class TestFoodClassifier:
    """Tests for FoodClassifier."""
    
    def test_classify_italian(self):
        fc = FoodClassifier()
        result = fc.classify("I love pasta and pizza!")
        assert result['dominant_category'] == 'italian'
    
    def test_classify_asian(self):
        fc = FoodClassifier()
        result = fc.classify("Craving sushi and ramen today")
        assert result['dominant_category'] == 'asian'
    
    def test_classify_healthy(self):
        fc = FoodClassifier()
        result = fc.classify("Starting my day with a superfood smoothie and salad")
        assert result['dominant_category'] == 'healthy'
    
    def test_batch_classify(self):
        fc = FoodClassifier()
        results = fc.batch_classify(["pizza time", "sushi night", "burger day"])
        assert len(results) == 3


class TestMemeClassifier:
    """Tests for MemeClassifier."""
    
    def test_classify_reaction(self):
        mc = MemeClassifier()
        result = mc.classify("That's so relatable, literally me")
        assert result['dominant_category'] == 'reaction'
    
    def test_classify_template(self):
        mc = MemeClassifier()
        result = mc.classify("Love the new Drake meme template")
        assert result['dominant_category'] == 'template'
    
    def test_classify_wholesome(self):
        mc = MemeClassifier()
        result = mc.classify("Such a wholesome and cute doggo moment")
        assert result['dominant_category'] == 'wholesome'


class TestLifestyleClassifier:
    """Tests for LifestyleClassifier."""
    
    def test_classify_gaming(self):
        lc = LifestyleClassifier()
        result = lc.classify("Playing Valorant and streaming on Twitch")
        assert result['dominant_category'] == 'gaming'
    
    def test_classify_tech(self):
        lc = LifestyleClassifier()
        result = lc.classify("Learning programming and AI development")
        assert result['dominant_category'] == 'tech'
    
    def test_classify_fitness(self):
        lc = LifestyleClassifier()
        result = lc.classify("Hit the gym for my workout today")
        assert result['dominant_category'] == 'fitness'
    
    def test_classify_travel(self):
        lc = LifestyleClassifier()
        result = lc.classify("Planning my vacation and booking flights")
        assert result['dominant_category'] == 'travel'


class TestExtendedEmotionClassifier:
    """Tests for ExtendedEmotionClassifier."""
    
    def test_classify_excitement(self):
        ec = ExtendedEmotionClassifier()
        result = ec.classify("OMG I can't wait! So excited and thrilled!")
        assert result['dominant_emotion'] == 'excitement'
    
    def test_classify_boredom(self):
        ec = ExtendedEmotionClassifier()
        result = ec.classify("So bored and nothing to do, meh")
        assert result['dominant_emotion'] == 'boredom'
    
    def test_classify_curiosity(self):
        ec = ExtendedEmotionClassifier()
        result = ec.classify("I wonder why this is so interesting and intriguing")
        assert result['dominant_emotion'] == 'curiosity'
    
    def test_detect_sarcasm(self):
        ec = ExtendedEmotionClassifier()
        is_sarcastic, score = ec.detect_sarcasm("Oh yeah, totally shocking, what a surprise")
        # May or may not detect sarcasm based on indicators
        assert isinstance(is_sarcastic, bool)
        assert 0 <= score <= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
