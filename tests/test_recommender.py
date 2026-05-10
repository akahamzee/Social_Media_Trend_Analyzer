"""
Tests for Recommendation Engine.
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from recommender import RecommendationEngine
from user_profiling import ProfileBuilder


class TestRecommendationEngine:
    """Tests for DSA-based Recommendation Engine."""
    
    def test_init(self):
        engine = RecommendationEngine()
        assert engine.alpha == 0.4
        assert engine.similarity_graph.vertex_count > 0
    
    def test_record_interaction(self):
        engine = RecommendationEngine()
        engine.record_interaction('user1', 'fashion', 'streetwear')
        engine.record_interaction('user1', 'fashion', 'casual')
        
        stats = engine.get_stats()
        assert stats['total_users'] == 1
    
    def test_get_recommendations_cold_start(self):
        engine = RecommendationEngine()
        recs = engine.get_recommendations('new_user', top_k=5)
        
        assert 'fashion' in recs
        assert 'food' in recs
        assert 'lifestyle' in recs
    
    def test_get_recommendations_with_history(self):
        engine = RecommendationEngine()
        
        # Record multiple interactions
        for _ in range(5):
            engine.record_interaction('user1', 'fashion', 'streetwear')
            engine.record_interaction('user1', 'food', 'italian')
        
        recs = engine.get_recommendations('user1', top_k=5)
        
        # Should have recommendations for user with history
        assert len(recs['fashion']) > 0
        assert len(recs['food']) > 0
    
    def test_set_trend_boost(self):
        engine = RecommendationEngine()
        engine.set_trend_boost('fashion', 'streetwear', 2.0)
        
        # Boost should affect recommendations
        recs = engine.get_recommendations('new_user', top_k=10)
        assert len(recs['fashion']) > 0
    
    def test_get_similar_categories(self):
        engine = RecommendationEngine()
        similar = engine.get_similar_categories('fashion', 'streetwear', limit=3)
        
        assert isinstance(similar, list)
    
    def test_export_recommendations(self):
        engine = RecommendationEngine()
        engine.record_interaction('user1', 'lifestyle', 'gaming')
        
        exported = engine.export_recommendations('user1', top_k=5)
        
        assert 'fashion' in exported
        assert 'trending' in exported
    
    def test_get_recommendations_flat(self):
        engine = RecommendationEngine()
        engine.record_interaction('user1', 'food', 'asian')
        
        flat_recs = engine.get_recommendations_flat('user1', top_k=10)
        
        assert isinstance(flat_recs, list)


class TestProfileBuilder:
    """Tests for User Profile Builder."""
    
    def test_init(self):
        pb = ProfileBuilder()
        assert pb.alpha == 0.3
    
    def test_get_or_create_profile(self):
        pb = ProfileBuilder()
        profile = pb.get_or_create_profile('user1')
        
        assert profile.user_id == 'user1'
        assert profile.interaction_count == 0
    
    def test_update_profile(self):
        pb = ProfileBuilder()
        
        profile = pb.update_profile('user1', "Love my new Supreme hoodie!")
        
        assert profile.interaction_count == 1
        assert sum(profile.fashion_scores.values()) > 0
    
    def test_update_profile_batch(self):
        pb = ProfileBuilder()
        
        texts = [
            "Pizza and pasta night!",
            "Gaming on my new PC",
            "Just bought Gucci shoes"
        ]
        profile = pb.update_profile_batch('user1', texts)
        
        assert profile.interaction_count == 3
    
    def test_get_top_preferences(self):
        pb = ProfileBuilder()
        
        pb.update_profile('user1', "Love streetwear, Supreme, and sneakers")
        
        top = pb.get_top_preferences('user1', 'fashion', top_k=3)
        
        assert len(top) <= 3
    
    def test_get_profile_summary(self):
        pb = ProfileBuilder()
        
        pb.update_profile('user1', "Playing Valorant and eating pizza")
        
        summary = pb.get_profile_summary('user1')
        
        assert 'user_id' in summary
        assert 'interaction_count' in summary
    
    def test_delete_profile(self):
        pb = ProfileBuilder()
        
        pb.update_profile('user1', "Test text")
        assert pb.delete_profile('user1') == True
        assert pb.delete_profile('nonexistent') == False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
