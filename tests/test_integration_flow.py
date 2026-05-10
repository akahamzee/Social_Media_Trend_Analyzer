
import unittest
import sys
import os
from datetime import datetime

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.data_collection.stream_manager import StreamManager
from backend.classification import (
    FashionClassifier, FoodClassifier, MemeClassifier, 
    LifestyleClassifier, EntertainmentClassifier, 
    SportsClassifier, PoliticsClassifier
)
from backend.user_profiling.profile_builder import ProfileBuilder
from backend.recommender.recommendation_engine import RecommendationEngine

class TestIntegrationFlow(unittest.TestCase):
    def setUp(self):
        # Initialize all components
        self.stream_manager = StreamManager(buffer_size=100)
        self.profile_builder = ProfileBuilder()
        self.recommender = RecommendationEngine()
        
        # Initialize classifiers
        self.classifiers = {
            'fashion': FashionClassifier(),
            'food': FoodClassifier(),
            'meme': MemeClassifier(),
            'lifestyle': LifestyleClassifier(),
            'entertainment': EntertainmentClassifier(),
            'sports': SportsClassifier(),
            'politics': PoliticsClassifier()
        }

    def test_mock_data_generation_and_classification(self):
        """Test that mock data contains new categories and they are classified correctly."""
        
        # Fetch a batch of posts
        posts = self.stream_manager.fetch_batch(count_per_platform=10)
        self.assertGreater(len(posts), 0, "Should fetch posts")
        
        detected_domains = {
            'fashion': 0, 'food': 0, 'meme': 0, 'lifestyle': 0,
            'entertainment': 0, 'sports': 0, 'politics': 0
        }
        
        for post in posts:
            text = post.text
            
            # Run all classifiers
            for domain, classifier in self.classifiers.items():
                result = classifier.classify(text)
                if result['dominant_category']:
                    detected_domains[domain] += 1
                    
                    # Update profile
                    self.profile_builder.update_profile('test_user', text)
                    
                    # Record interaction in recommender
                    self.recommender.record_interaction(
                        'test_user', domain, result['dominant_category']
                    )

        # Check that we detected new categories
        print("\nDetected Domain Counts:", detected_domains)
        
        self.assertGreater(detected_domains['entertainment'], 0, "Should detect entertainment posts")
        self.assertGreater(detected_domains['sports'], 0, "Should detect sports posts")
        self.assertGreater(detected_domains['politics'], 0, "Should detect politics posts")

    def test_recommender_integration(self):
        """Test that recommendations are generated for new categories."""
        
        # Simulate interactions
        user_id = 'integration_test_user'
        
        # Simulate strong sports interest
        sports_terms = [
            "I love watching the NBA finals!",
            "Lionel Messi is the greatest football player.",
            "Going to the gym for a workout.",
            "Touchdown! What a game!",
            "The Olympics are always exciting to watch."
        ]
        
        for text in sports_terms:
            self.profile_builder.update_profile(user_id, text)
            result = self.classifiers['sports'].classify(text)
            if result['dominant_category']:
                self.recommender.record_interaction(user_id, 'sports', result['dominant_category'])

        # Get recommendations
        recs = self.recommender.get_recommendations(user_id)
        
        # Verification
        self.assertIn('sports', recs, "Should have sports recommendations")
        self.assertGreater(len(recs['sports']), 0, "Should return sports items")
        
        print("\nTop Sports Recommendation:", recs['sports'][0].item)
        print("Reason:", recs['sports'][0].reason)

if __name__ == '__main__':
    unittest.main()
