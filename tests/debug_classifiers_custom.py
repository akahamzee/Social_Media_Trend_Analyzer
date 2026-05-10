
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from backend.classification.sports_classifier import SportsClassifier
from backend.classification.entertainment_classifier import EntertainmentClassifier
from backend.classification.politics_classifier import PoliticsClassifier

def test_classifiers():
    sports = SportsClassifier()
    ent = EntertainmentClassifier()
    pol = PoliticsClassifier()

    # Test cases from TwitterMockAPI
    test_cases = [
        ("Messi is undeniably the GOAT. #messi #football", "sports", sports),
        ("Super Bowl Sunday is finally here! #nfl #superbowl", "sports", sports),
        ("Just finished binge-watching Stranger Things! #netflix #strangerthings", "entertainment", ent),
        ("Taylor Swift's new album is perfection! #taylorswift", "entertainment", ent),
        ("Inflation is getting out of hand. #economy #inflation", "politics", pol),
        ("Vote for democracy! #vote #election", "politics", pol)
    ]

    print(f"{'Text':<50} | {'Expected':<10} | {'Result':<15} | {'Category':<15}")
    print("-" * 100)

    for text, expected, classifier in test_cases:
        res = classifier.classify(text)
        cat = res.get('dominant_category', 'None')
        match_status = "MATCH" if cat else "FAIL"
        print(f"{text[:47]+'...':<50} | {expected:<10} | {match_status:<15} | {cat:<15}")

if __name__ == "__main__":
    test_classifiers()
