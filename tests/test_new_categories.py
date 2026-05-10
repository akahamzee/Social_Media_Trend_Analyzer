
import pytest
import sys
import os

# Ensure backend modules are importable
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'backend')))

from classification.entertainment_classifier import EntertainmentClassifier
from classification.sports_classifier import SportsClassifier
from classification.politics_classifier import PoliticsClassifier
from user_profiling.profile_builder import ProfileBuilder

class TestNewCategories:
    def test_entertainment_classifier(self):
        classifier = EntertainmentClassifier()
        
        # Movie test
        res1 = classifier.classify("I loved watching Oppenheimer at the cinema")
        assert res1['scores']['movies'] > 0
        assert res1['dominant_category'] == 'movies'
        
        # Music test
        res2 = classifier.classify("listening to taylor swift on spotify")
        assert res2['scores']['music'] > 0
        assert res2['dominant_category'] == 'music'

    def test_sports_classifier(self):
        classifier = SportsClassifier()
        
        # League test
        res1 = classifier.classify("watching the nba finals game")
        assert res1['scores']['leagues'] > 0 or res1['scores']['events'] > 0
        
        # Athlete test
        res2 = classifier.classify("messi scored a goal")
        assert res2['scores']['athletes'] > 0 or res2['scores']['terminology'] > 0

    def test_politics_classifier(self):
        classifier = PoliticsClassifier()
        
        # Election test
        res1 = classifier.classify("voting in the upcoming election for president")
        assert res1['scores']['topics'] > 0
        
        # Issue test
        res2 = classifier.classify("climate change is a serious threat")
        assert res2['scores']['issues'] > 0

    def test_profile_builder_integration(self):
        builder = ProfileBuilder()
        user_id = "test_user_new_cats"
        
        # Update with sports content
        builder.update_profile(user_id, "watching lebron play basketball")
        
        # Update with politics content
        builder.update_profile(user_id, "inflation is ruining the economy")
        
        # Check summary
        summary = builder.get_profile_summary(user_id)
        
        # Verify sports data
        top_sports = summary['top_sports']
        assert len(top_sports) > 0
        
        # Verify politics data
        top_politics = summary['top_politics']
        assert len(top_politics) > 0
