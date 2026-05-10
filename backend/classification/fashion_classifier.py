"""
Fashion Classifier for detecting fashion interests in text.

DSA Used:
- Hash Table: O(1) keyword-to-category mapping
- Arrays: Scoring vectors for categories

Categories: streetwear, formal, casual, vintage, sportswear, luxury, sustainable
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from typing import Dict, List, Tuple, Any
from dsa_structures.hash_table import HashTable


class FashionClassifier:
    """
    Classifies text content for fashion interests.
    
    Uses keyword-based detection with hash tables for O(1) lookups.
    """
    
    # Fashion categories
    CATEGORIES = [
        'streetwear', 'formal', 'casual', 'vintage', 
        'sportswear', 'luxury', 'sustainable'
    ]
    
    def __init__(self):
        """Initialize fashion classifier with keyword mappings from JSON."""
        # Hash table for keyword -> category mapping
        self.keyword_map = HashTable()
        
        # Hash table for category weights
        self.category_weights = HashTable()
        
        self._load_data()
    
    def _load_data(self) -> None:
        """Load keyword data from external JSON file."""
        import json
        
        try:
            # Construct path to data file
            current_dir = os.path.dirname(__file__)
            data_path = os.path.join(current_dir, '..', 'data', 'fashion_keywords.json')
            
            with open(data_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            for category, info in data.items():
                # Set category weight
                weight = info.get('weight', 1.0)
                self.category_weights.put(category, weight)
                
                # Map keywords to category
                for keyword in info.get('keywords', []):
                    # Store as (category, weight)
                    # We use the category's weight as the base score for the keyword
                    self.keyword_map.put(keyword.lower(), (category, weight))
                    
        except Exception as e:
            print(f"Error loading fashion data: {e}")
            # Fallback to empty checks if file fails (or could implement backup hardcoded list)

    def _init_weights(self) -> None:
        # Deprecated: weights loaded from JSON
        pass

    def _init_keywords(self) -> None:
        # Deprecated: keywords loaded from JSON
        pass
    def classify(self, text: str) -> Dict[str, Any]:
        """
        Classify text for fashion interests.
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary with category scores and dominant category
        """
        text_lower = text.lower()
        words = self._tokenize(text_lower)
        
        # Initialize score array for categories (using dynamic categories from weights if possible, 
        # but for safety we'll use the class CATEGORIES list or keys from category_weights)
        # We'll use a dict for scores to be more flexible with dynamic categories from JSON
        scores_map = {} 
        
        matched_keywords = []
        
        # Helper to process a keyword match
        def process_match(term):
            result = self.keyword_map.get(term)
            if result:
                category, weight = result
                # Get current category weight
                cat_weight_val = self.category_weights.get(category)
                if cat_weight_val is None:
                    cat_weight_val = 1.0
                
                # Update score
                scores_map[category] = scores_map.get(category, 0.0) + (weight * cat_weight_val)
                matched_keywords.append((term, category, weight))
                return True
            return False

        # Scan text with N-Grams (up to 3 words)
        n = len(words)
        for i in range(n):
            # Try 3-gram
            if i + 2 < n:
                term = f"{words[i]} {words[i+1]} {words[i+2]}"
                process_match(term)
            
            # Try 2-gram
            if i + 1 < n:
                term = f"{words[i]} {words[i+1]}"
                process_match(term)
            
            # Try 1-gram
            term = words[i]
            process_match(term)
            
        # Convert map back to list/structure expected by callers if needed, 
        # but returning a map is cleaner. However, existing code expects 'scores' dict.
        
        # Ensure all defined categories are present
        final_scores = {}
        for cat in self.CATEGORIES: # Use class constant as fallback or base
            final_scores[cat] = scores_map.get(cat, 0.0)
            
        # Also add any new categories found in JSON that aren't in class constant
        for cat, score in scores_map.items():
            if cat not in final_scores:
                final_scores[cat] = score
                
        scores = list(final_scores.values()) # For normalization logic below
        categories_list = list(final_scores.keys())
        
        # Normalize scores
        total = sum(scores)
        if total > 0:
            scores_norm = {cat: s / total for cat, s in final_scores.items()}
        else:
            scores_norm = {cat: 0.0 for cat in final_scores}
        
        # Build result dictionary
        result = {
            'scores': scores_norm,
            'matched_keywords': matched_keywords,
            'total_matches': len(matched_keywords)
        }
        
        # Determine dominant category
        if total > 0:
            dominant_cat = max(scores_norm, key=scores_norm.get)
            result['dominant_category'] = dominant_cat
            result['confidence'] = scores_norm[dominant_cat]
        else:
            result['dominant_category'] = None
            result['confidence'] = 0.0
            result['confidence'] = 0.0
        
        return result
    
    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization of text."""
        import re
        # Remove special chars and split
        text = re.sub(r'[^\w\s#@]', ' ', text)
        text = text.replace('#', ' ').replace('@', ' ')
        return text.split()
    
    def get_category_vector(self, text: str) -> List[float]:
        """
        Get normalized score vector for all categories.
        
        Returns:
            List of scores in category order
        """
        result = self.classify(text)
        return [result['scores'].get(cat, 0.0) for cat in self.CATEGORIES]
    
    def batch_classify(self, texts: List[str]) -> List[Dict[str, Any]]:
        """Classify multiple texts."""
        return [self.classify(text) for text in texts]
