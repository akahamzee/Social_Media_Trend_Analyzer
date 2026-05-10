"""
Meme Classifier for detecting meme engagement patterns in text.

DSA Used:
- Hash Table: O(1) keyword-to-category mapping
- Arrays: Engagement scoring vectors

Categories: reaction, template, text_based, video, wholesome, dark_humor, meta
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from typing import Dict, List, Any
from dsa_structures.hash_table import HashTable


class MemeClassifier:
    """
    Classifies text content for meme engagement patterns.
    
    Uses keyword-based detection with hash tables for O(1) lookups.
    """
    
    # Meme categories
    CATEGORIES = [
        'reaction', 'template', 'text_based', 'video',
        'wholesome', 'dark_humor', 'meta'
    ]
    
    def __init__(self):
        """Initialize meme classifier with keyword mappings from JSON."""
        self.keyword_map = HashTable()
        self.category_weights = HashTable()
        self._load_data()
    
    def _load_data(self) -> None:
        """Load keyword data from external JSON file."""
        import json
        try:
            current_dir = os.path.dirname(__file__)
            data_path = os.path.join(current_dir, '..', 'data', 'meme_keywords.json')
            with open(data_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            for category, info in data.items():
                weight = info.get('weight', 1.0)
                self.category_weights.put(category, weight)
                for keyword in info.get('keywords', []):
                    self.keyword_map.put(keyword.lower(), (category, weight))
        except Exception as e:
            print(f"Error loading meme data: {e}")

    def _init_keywords(self) -> None:
        pass
    
    def _init_weights(self) -> None:
        pass
    
    def classify(self, text: str) -> Dict[str, Any]:
        """
        Classify text for meme engagement patterns.
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary with category scores and dominant category
        """
        text_lower = text.lower()
        words = self._tokenize(text_lower)
        
        text_lower = text.lower()
        words = self._tokenize(text_lower)
        
        scores_map = {}
        matched_keywords = []
        
        def process_match(term):
            result = self.keyword_map.get(term)
            if result:
                category, weight = result
                cat_weight_val = self.category_weights.get(category) or 1.0
                scores_map[category] = scores_map.get(category, 0.0) + (weight * cat_weight_val)
                matched_keywords.append((term, category, weight))
        
        n = len(words)
        for i in range(n):
            if i + 2 < n: process_match(f"{words[i]} {words[i+1]} {words[i+2]}")
            if i + 1 < n: process_match(f"{words[i]} {words[i+1]}")
            process_match(words[i])
        
        final_scores = {}
        for cat in self.CATEGORIES:
            final_scores[cat] = scores_map.get(cat, 0.0)
        for cat, score in scores_map.items():
            if cat not in final_scores:
                final_scores[cat] = score
        
        scores_val = list(final_scores.values())
        total = sum(scores_val)
        
        if total > 0:
            scores_norm = {cat: s / total for cat, s in final_scores.items()}
        else:
            scores_norm = {cat: 0.0 for cat in final_scores}
        
        result = {
            'scores': scores_norm,
            'matched_keywords': matched_keywords,
            'total_matches': len(matched_keywords)
        }
        
        if total > 0:
            dominant_cat = max(scores_norm, key=scores_norm.get)
            result['dominant_category'] = dominant_cat
            result['confidence'] = scores_norm[dominant_cat]
        else:
            result['dominant_category'] = None
            result['confidence'] = 0.0
        
        return result
    
    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization of text."""
        import re
        text = re.sub(r'[^\w\s#@]', ' ', text)
        text = text.replace('#', ' ').replace('@', ' ')
        return text.split()
    
    def get_category_vector(self, text: str) -> List[float]:
        """Get normalized score vector for all categories."""
        result = self.classify(text)
        return [result['scores'].get(cat, 0.0) for cat in self.CATEGORIES]
    
    def batch_classify(self, texts: List[str]) -> List[Dict[str, Any]]:
        """Classify multiple texts."""
        return [self.classify(text) for text in texts]
