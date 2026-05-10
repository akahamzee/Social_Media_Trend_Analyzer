"""
Extended Emotion Classifier for detecting nuanced emotions in text.

Extends the base emotion detection with:
- Sarcasm detection
- Excitement detection
- Boredom detection
- Curiosity detection

DSA Used:
- Hash Table: O(1) keyword and pattern mapping
- Arrays: Emotion scoring vectors
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from typing import Dict, List, Any, Tuple
from dsa_structures.hash_table import HashTable
import re


class ExtendedEmotionClassifier:
    """
    Classifies text for extended/nuanced emotions.
    
    Complements the base emotion classifier with sarcasm, excitement, 
    boredom, and curiosity detection.
    """
    
    # Extended emotion categories
    CATEGORIES = ['sarcasm', 'excitement', 'boredom', 'curiosity']
    
    def __init__(self):
        """Initialize extended emotion classifier."""
        self.keyword_map = HashTable()
        self.pattern_rules = HashTable()
        self._init_keywords()
        self._init_patterns()
    
    def _init_keywords(self) -> None:
        """Initialize keyword-to-emotion mappings."""
        keywords = {
            # Sarcasm indicators
            'obviously': ('sarcasm', 0.6),
            'clearly': ('sarcasm', 0.5),
            'sure': ('sarcasm', 0.4),
            'right': ('sarcasm', 0.3),
            'totally': ('sarcasm', 0.5),
            'definitely': ('sarcasm', 0.4),
            'shocking': ('sarcasm', 0.7),
            'surprised': ('sarcasm', 0.4),
            'wow': ('sarcasm', 0.4),
            'great': ('sarcasm', 0.3),
            'brilliant': ('sarcasm', 0.5),
            'genius': ('sarcasm', 0.6),
            'thanks': ('sarcasm', 0.3),
            'wonderful': ('sarcasm', 0.4),
            
            # Excitement indicators
            'excited': ('excitement', 0.9),
            'exciting': ('excitement', 0.9),
            'amazing': ('excitement', 0.8),
            'awesome': ('excitement', 0.8),
            'incredible': ('excitement', 0.8),
            'fantastic': ('excitement', 0.8),
            'omg': ('excitement', 0.9),
            'cant wait': ('excitement', 0.9),
            'hyped': ('excitement', 0.9),
            'pumped': ('excitement', 0.8),
            'thrilled': ('excitement', 0.9),
            'stoked': ('excitement', 0.9),
            'yay': ('excitement', 0.8),
            'woohoo': ('excitement', 0.9),
            'finally': ('excitement', 0.6),
            'insane': ('excitement', 0.7),
            
            # Boredom indicators
            'bored': ('boredom', 0.9),
            'boring': ('boredom', 0.9),
            'meh': ('boredom', 0.8),
            'whatever': ('boredom', 0.7),
            'blah': ('boredom', 0.8),
            'dull': ('boredom', 0.8),
            'tedious': ('boredom', 0.9),
            'monotonous': ('boredom', 0.9),
            'tired': ('boredom', 0.5),
            'sleepy': ('boredom', 0.5),
            'uninteresting': ('boredom', 0.9),
            'yawn': ('boredom', 0.8),
            'sigh': ('boredom', 0.6),
            
            # Curiosity indicators
            'curious': ('curiosity', 0.9),
            'wonder': ('curiosity', 0.8),
            'wondering': ('curiosity', 0.9),
            'interesting': ('curiosity', 0.8),
            'intriguing': ('curiosity', 0.9),
            'fascinating': ('curiosity', 0.9),
            'how': ('curiosity', 0.4),
            'why': ('curiosity', 0.5),
            'what': ('curiosity', 0.3),
            'hmm': ('curiosity', 0.7),
            'huh': ('curiosity', 0.6),
            'really': ('curiosity', 0.4),
            'learn': ('curiosity', 0.6),
            'discover': ('curiosity', 0.7),
            'explore': ('curiosity', 0.7),
        }
        
        for keyword, (emotion, weight) in keywords.items():
            self.keyword_map.put(keyword.lower(), (emotion, weight))
    
    def _init_patterns(self) -> None:
        """Initialize regex patterns for emotion detection."""
        # Patterns that indicate specific emotions
        patterns = {
            # Sarcasm patterns
            'sarcasm': [
                (r'oh\s+really', 0.8),
                (r'no\s+way', 0.6),
                (r'how\s+surprising', 0.9),
                (r'what\s+a\s+surprise', 0.9),
                (r'color\s+me\s+shocked', 0.9),
                (r'who\s+would\s+have\s+thought', 0.9),
                (r'yeah\s+right', 0.8),
                (r'suuure+', 0.9),
                (r'riiiight+', 0.9),
            ],
            # Excitement patterns
            'excitement': [
                (r'!{2,}', 0.7),  # Multiple exclamation marks
                (r'so\s+excited', 0.9),
                (r'can\'?t\s+wait', 0.9),
                (r'lets\s+go+', 0.8),
                (r'yess+', 0.8),
                (r'woo+', 0.8),
            ],
            # Boredom patterns  
            'boredom': [
                (r'so\s+bored', 0.9),
                (r'nothing\s+to\s+do', 0.8),
                (r'same\s+old', 0.7),
                (r'zzz+', 0.8),
                (r'\.{3,}', 0.4),  # Ellipsis
            ],
            # Curiosity patterns
            'curiosity': [
                (r'\?{2,}', 0.6),  # Multiple question marks
                (r'i\s+wonder', 0.9),
                (r'makes\s+me\s+think', 0.8),
                (r'how\s+come', 0.8),
                (r'what\s+if', 0.8),
            ],
        }
        
        for emotion, pattern_list in patterns.items():
            compiled = [(re.compile(p, re.IGNORECASE), w) for p, w in pattern_list]
            self.pattern_rules.put(emotion, compiled)
    
    def classify(self, text: str) -> Dict[str, Any]:
        """
        Classify text for extended emotions.
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary with emotion scores and dominant emotion
        """
        text_lower = text.lower()
        words = self._tokenize(text_lower)
        
        # Initialize score array
        scores = [0.0] * len(self.CATEGORIES)
        category_to_idx = {cat: i for i, cat in enumerate(self.CATEGORIES)}
        
        matched_indicators = []
        
        # Keyword matching - O(n) with O(1) hash lookups
        for word in words:
            result = self.keyword_map.get(word)
            if result:
                emotion, weight = result
                idx = category_to_idx[emotion]
                scores[idx] += weight
                matched_indicators.append(('keyword', word, emotion, weight))
        
        # Pattern matching
        for emotion in self.CATEGORIES:
            patterns = self.pattern_rules.get(emotion, [])
            for pattern, weight in patterns:
                if pattern.search(text):
                    idx = category_to_idx[emotion]
                    scores[idx] += weight
                    matched_indicators.append(('pattern', pattern.pattern, emotion, weight))
        
        # Apply contextual adjustments for sarcasm
        sarcasm_idx = category_to_idx['sarcasm']
        if self._has_sarcasm_context(text):
            scores[sarcasm_idx] *= 1.5
        
        # Normalize scores
        total = sum(scores)
        if total > 0:
            scores = [s / total for s in scores]
        
        result = {
            'scores': {cat: scores[i] for i, cat in enumerate(self.CATEGORIES)},
            'matched_indicators': matched_indicators,
            'total_matches': len(matched_indicators)
        }
        
        # Determine dominant emotion
        if max(scores) > 0:
            dominant_idx = scores.index(max(scores))
            result['dominant_emotion'] = self.CATEGORIES[dominant_idx]
            result['confidence'] = scores[dominant_idx]
        else:
            result['dominant_emotion'] = None
            result['confidence'] = 0.0
        
        return result
    
    def _has_sarcasm_context(self, text: str) -> bool:
        """Check for contextual sarcasm indicators."""
        # Negative statement followed by positive word
        sarcasm_patterns = [
            r'(great|wonderful|amazing|fantastic)\s+(job|work)',
            r'oh\s+(great|wonderful|lovely)',
            r'just\s+(great|perfect|wonderful)',
        ]
        
        for pattern in sarcasm_patterns:
            if re.search(pattern, text.lower()):
                # Check if there's a negative context
                negative_words = ['not', 'never', "n't", 'fail', 'wrong', 'bad']
                for neg in negative_words:
                    if neg in text.lower():
                        return True
        
        # Check for quotation marks around positive words
        if re.search(r'"(great|amazing|wonderful|fantastic)"', text.lower()):
            return True
        
        return False
    
    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization of text."""
        text = re.sub(r'[^\w\s#@\'?!]', ' ', text)
        text = text.replace('#', ' ').replace('@', ' ')
        return text.split()
    
    def get_emotion_vector(self, text: str) -> List[float]:
        """Get normalized score vector for all emotions."""
        result = self.classify(text)
        return [result['scores'].get(cat, 0.0) for cat in self.CATEGORIES]
    
    def batch_classify(self, texts: List[str]) -> List[Dict[str, Any]]:
        """Classify multiple texts."""
        return [self.classify(text) for text in texts]
    
    def detect_sarcasm(self, text: str) -> Tuple[bool, float]:
        """
        Specialized sarcasm detection.
        
        Returns:
            Tuple of (is_sarcastic, confidence)
        """
        result = self.classify(text)
        sarcasm_score = result['scores'].get('sarcasm', 0.0)
        
        # Apply threshold
        threshold = 0.3
        is_sarcastic = sarcasm_score > threshold
        
        return is_sarcastic, sarcasm_score
