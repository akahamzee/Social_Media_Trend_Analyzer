"""
Tests for Preprocessing Module.
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from preprocessing.text_processor import TextProcessor
from preprocessing.emoji_mapper import EmojiMapper
from preprocessing.pipeline import PreprocessingPipeline


class TestTextProcessor:
    """Tests for TextProcessor."""
    
    def test_extract_hashtags(self):
        tp = TextProcessor()
        text = "Check out #AI and #MachineLearning today!"
        hashtags = tp.extract_hashtags(text)
        assert "#AI" in hashtags
        assert "#MachineLearning" in hashtags
    
    def test_extract_mentions(self):
        tp = TextProcessor()
        text = "Thanks @user1 and @user2 for the help!"
        mentions = tp.extract_mentions(text)
        assert "@user1" in mentions
        assert "@user2" in mentions
    
    def test_clean_text(self):
        tp = TextProcessor()
        text = "Check this link https://example.com @mention #hashtag"
        cleaned = tp.clean_text(text)
        assert "https://example.com" not in cleaned
        assert "@mention" not in cleaned
    
    def test_tokenize(self):
        tp = TextProcessor()
        text = "hello world test"
        tokens = tp.tokenize(text)
        assert tokens == ["hello", "world", "test"]
    
    def test_process(self):
        tp = TextProcessor()
        text = "I am very happy today! #blessed 😊"
        result = tp.process(text)
        assert result.original == text
        assert "#blessed" in result.hashtags
        assert len(result.tokens) > 0


class TestEmojiMapper:
    """Tests for EmojiMapper."""
    
    def test_get_emoji_text(self):
        em = EmojiMapper()
        text = em.get_emoji_text("😊")
        assert text is not None
        assert "smiling" in text.lower() or "happy" in text.lower()
    
    def test_extract_emojis(self):
        em = EmojiMapper()
        text = "Hello 😊 World 🎉!"
        emojis = em.extract_emojis(text)
        assert len(emojis) >= 1
    
    def test_replace_emojis(self):
        em = EmojiMapper()
        text = "I'm so happy 😊"
        result = em.replace_emojis(text)
        assert "😊" not in result
    
    def test_get_emoji_emotions(self):
        em = EmojiMapper()
        text = "😊 ❤️ 😢"
        emotions = em.get_emoji_emotions(text)
        assert "joy" in emotions or "love" in emotions


class TestPreprocessingPipeline:
    """Tests for PreprocessingPipeline."""
    
    def test_process_text(self):
        pipeline = PreprocessingPipeline()
        result = pipeline.process_text("This is amazing! #happy 😊")
        
        assert result.original_text is not None
        assert result.cleaned_text is not None
        assert len(result.tokens) > 0
    
    def test_get_stats(self):
        pipeline = PreprocessingPipeline()
        pipeline.process_text("Test #one")
        pipeline.process_text("Test #two")
        stats = pipeline.get_stats()
        
        assert stats['posts_processed'] == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
