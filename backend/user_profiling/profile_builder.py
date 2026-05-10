"""
Profile Builder for aggregating user preferences across all classifiers.

DSA Used:
- Arrays: Preference vector storage
- Hash Tables: Category scoring and user preference storage
- Min/Max Heaps: Top category determination

Aggregates data from:
- Fashion classifier
- Food classifier
- Meme classifier
- Lifestyle classifier
- Extended emotion classifier
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass, field

from dsa_structures.hash_table import HashTable
from dsa_structures.heap import MaxHeap
from classification import (
    FashionClassifier, FoodClassifier, MemeClassifier,
    LifestyleClassifier, ExtendedEmotionClassifier,
    EntertainmentClassifier, SportsClassifier, PoliticsClassifier
)


@dataclass
class UserProfile:
    """Represents a user's aggregated preference profile."""
    user_id: str
    fashion_scores: Dict[str, float] = field(default_factory=dict)
    food_scores: Dict[str, float] = field(default_factory=dict)
    meme_scores: Dict[str, float] = field(default_factory=dict)
    lifestyle_scores: Dict[str, float] = field(default_factory=dict)
    entertainment_scores: Dict[str, float] = field(default_factory=dict)
    sports_scores: Dict[str, float] = field(default_factory=dict)
    politics_scores: Dict[str, float] = field(default_factory=dict)
    emotion_scores: Dict[str, float] = field(default_factory=dict)
    interaction_count: int = 0
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert profile to dictionary."""
        return {
            'user_id': self.user_id,
            'fashion_scores': self.fashion_scores,
            'food_scores': self.food_scores,
            'meme_scores': self.meme_scores,
            'lifestyle_scores': self.lifestyle_scores,
            'entertainment_scores': self.entertainment_scores,
            'sports_scores': self.sports_scores,
            'politics_scores': self.politics_scores,
            'emotion_scores': self.emotion_scores,
            'interaction_count': self.interaction_count,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class ProfileBuilder:
    """
    Builds and maintains user preference profiles.
    
    Aggregates classification results across all domains using DSA-based
    scoring and preference tracking.
    """
    
    def __init__(self, alpha: float = 0.3):
        """
        Initialize profile builder.
        
        Args:
            alpha: Weight for recency vs frequency (0-1)
                   Higher alpha = more weight on recent interactions
        """
        # Initialize classifiers
        self.fashion_classifier = FashionClassifier()
        self.food_classifier = FoodClassifier()
        self.meme_classifier = MemeClassifier()
        self.lifestyle_classifier = LifestyleClassifier()
        self.entertainment_classifier = EntertainmentClassifier()
        self.sports_classifier = SportsClassifier()
        self.politics_classifier = PoliticsClassifier()
        self.emotion_classifier = ExtendedEmotionClassifier()
        
        # Hash table for storing user profiles - O(1) access
        self.profiles = HashTable()
        
        # Recency weight parameter
        self.alpha = alpha
        
        # Decay factor for older interactions
        self.decay_factor = 0.95
    
    def get_or_create_profile(self, user_id: str) -> UserProfile:
        """
        Get existing profile or create new one.
        
        Time Complexity: O(1) hash table lookup
        """
        profile = self.profiles.get(user_id)
        if profile is None:
            profile = UserProfile(user_id=user_id)
            # Initialize category scores with zeros
            profile.fashion_scores = {cat: 0.0 for cat in FashionClassifier.CATEGORIES}
            profile.food_scores = {cat: 0.0 for cat in FoodClassifier.CATEGORIES}
            profile.meme_scores = {cat: 0.0 for cat in MemeClassifier.CATEGORIES}
            profile.lifestyle_scores = {cat: 0.0 for cat in LifestyleClassifier.CATEGORIES}
            profile.entertainment_scores = {cat: 0.0 for cat in EntertainmentClassifier.CATEGORIES}
            profile.sports_scores = {cat: 0.0 for cat in SportsClassifier.CATEGORIES}
            profile.politics_scores = {cat: 0.0 for cat in PoliticsClassifier.CATEGORIES}
            profile.emotion_scores = {cat: 0.0 for cat in ExtendedEmotionClassifier.CATEGORIES}
            self.profiles.put(user_id, profile)
        return profile
    
    def update_profile(self, user_id: str, text: str) -> UserProfile:
        """
        Update user profile based on new text content.
        
        Uses weighted scoring: score = α * recency + (1-α) * frequency
        
        Args:
            user_id: Unique user identifier
            text: Text content to analyze
            
        Returns:
            Updated user profile
        """
        profile = self.get_or_create_profile(user_id)
        
        # Apply decay to existing scores (recency weight)
        self._apply_decay(profile)
        
        # Classify text with all classifiers
        fashion_result = self.fashion_classifier.classify(text)
        food_result = self.food_classifier.classify(text)
        meme_result = self.meme_classifier.classify(text)
        lifestyle_result = self.lifestyle_classifier.classify(text)
        entertainment_result = self.entertainment_classifier.classify(text)
        sports_result = self.sports_classifier.classify(text)
        politics_result = self.politics_classifier.classify(text)
        emotion_result = self.emotion_classifier.classify(text)
        
        # Update scores using weighted combination
        self._update_scores(profile.fashion_scores, fashion_result['scores'])
        self._update_scores(profile.food_scores, food_result['scores'])
        self._update_scores(profile.meme_scores, meme_result['scores'])
        self._update_scores(profile.lifestyle_scores, lifestyle_result['scores'])
        self._update_scores(profile.entertainment_scores, entertainment_result['scores'])
        self._update_scores(profile.sports_scores, sports_result['scores'])
        self._update_scores(profile.politics_scores, politics_result['scores'])
        self._update_scores(profile.emotion_scores, emotion_result['scores'])
        
        # Update metadata
        profile.interaction_count += 1
        profile.updated_at = datetime.now()
        
        # Save updated profile
        self.profiles.put(user_id, profile)
        
        return profile
    
    def _apply_decay(self, profile: UserProfile) -> None:
        """Apply decay to existing scores for recency weighting."""
        for scores in [profile.fashion_scores, profile.food_scores, 
                       profile.meme_scores, profile.lifestyle_scores,
                       profile.entertainment_scores, profile.sports_scores,
                       profile.politics_scores, profile.emotion_scores]:
            for key in scores:
                scores[key] *= self.decay_factor
    
    def _update_scores(self, existing: Dict[str, float], 
                       new_scores: Dict[str, float]) -> None:
        """
        Update scores using weighted combination.
        
        Formula: score = α * new_score + (1-α) * existing_score
        """
        for category, new_score in new_scores.items():
            if category in existing:
                existing[category] = (self.alpha * new_score + 
                                     (1 - self.alpha) * existing[category])
            else:
                existing[category] = new_score
    
    def update_profile_batch(self, user_id: str, texts: List[str]) -> UserProfile:
        """Update profile with multiple texts."""
        profile = self.get_or_create_profile(user_id)
        for text in texts:
            self.update_profile(user_id, text)
        return profile
    
    def get_top_preferences(self, user_id: str, 
                           domain: str, 
                           top_k: int = 3) -> List[tuple]:
        """
        Get top-K preferences in a domain using MaxHeap.
        
        Time Complexity: O(n log k)
        
        Args:
            user_id: User identifier
            domain: One of 'fashion', 'food', 'meme', 'lifestyle', 'emotion'
            top_k: Number of top preferences to return
            
        Returns:
            List of (category, score) tuples
        """
        profile = self.profiles.get(user_id)
        if profile is None:
            return []
        
        # Get scores for the domain
        scores_map = {
            'fashion': profile.fashion_scores,
            'food': profile.food_scores,
            'meme': profile.meme_scores,
            'lifestyle': profile.lifestyle_scores,
            'entertainment': profile.entertainment_scores,
            'sports': profile.sports_scores,
            'politics': profile.politics_scores,
            'emotion': profile.emotion_scores
        }
        
        scores = scores_map.get(domain, {})
        
        # Use MaxHeap to find top-K
        heap = MaxHeap()
        for category, score in scores.items():
            heap.push(score, category)
        
        return [(cat, score) for score, cat in heap.get_top_k(top_k)]
    
    def get_affinity_vector(self, user_id: str) -> Dict[str, List[float]]:
        """
        Get complete affinity vectors for all domains.
        
        Returns normalized score arrays for each domain.
        """
        profile = self.profiles.get(user_id)
        if profile is None:
            return {}
        
        def normalize_scores(scores: Dict[str, float]) -> List[float]:
            values = list(scores.values())
            total = sum(values) if values else 1
            return [v / total if total > 0 else 0 for v in values]
        
        return {
            'fashion': normalize_scores(profile.fashion_scores),
            'food': normalize_scores(profile.food_scores),
            'meme': normalize_scores(profile.meme_scores),
            'lifestyle': normalize_scores(profile.lifestyle_scores),
            'entertainment': normalize_scores(profile.entertainment_scores),
            'sports': normalize_scores(profile.sports_scores),
            'politics': normalize_scores(profile.politics_scores),
            'emotion': normalize_scores(profile.emotion_scores)
        }
    
    def compute_affinity_score(self, user_id: str, 
                               domain: str, 
                               category: str) -> float:
        """
        Compute affinity score for a specific category.
        
        Time Complexity: O(1)
        """
        profile = self.profiles.get(user_id)
        if profile is None:
            return 0.0
        
        scores_map = {
            'fashion': profile.fashion_scores,
            'food': profile.food_scores,
            'meme': profile.meme_scores,
            'lifestyle': profile.lifestyle_scores,
            'entertainment': profile.entertainment_scores,
            'sports': profile.sports_scores,
            'politics': profile.politics_scores,
            'emotion': profile.emotion_scores
        }
        
        domain_scores = scores_map.get(domain, {})
        return domain_scores.get(category, 0.0)
    
    def get_profile_summary(self, user_id: str) -> Dict[str, Any]:
        """Get summary of user preferences."""
        profile = self.profiles.get(user_id)
        if profile is None:
            return {'error': 'Profile not found'}
        
        return {
            'user_id': user_id,
            'interaction_count': profile.interaction_count,
            'top_fashion': self.get_top_preferences(user_id, 'fashion', 3),
            'top_food': self.get_top_preferences(user_id, 'food', 3),
            'top_meme': self.get_top_preferences(user_id, 'meme', 3),
            'top_lifestyle': self.get_top_preferences(user_id, 'lifestyle', 3),
            'top_entertainment': self.get_top_preferences(user_id, 'entertainment', 3),
            'top_sports': self.get_top_preferences(user_id, 'sports', 3),
            'top_politics': self.get_top_preferences(user_id, 'politics', 3),
            'dominant_emotion': self.get_top_preferences(user_id, 'emotion', 1),
            'updated_at': profile.updated_at.isoformat()
        }
    
    def delete_profile(self, user_id: str) -> bool:
        """Delete a user profile."""
        if self.profiles.contains(user_id):
            self.profiles.remove(user_id)
            return True
        return False
    
    def get_all_profiles(self) -> List[UserProfile]:
        """Get all stored profiles."""
        return list(self.profiles.values())
    
    def get_profile_count(self) -> int:
        """Get number of stored profiles."""
        return self.profiles.size
