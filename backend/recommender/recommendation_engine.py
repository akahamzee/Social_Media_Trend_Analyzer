"""
DSA-Based Recommendation Engine.

Provides recommendations using pure data structure algorithms (no ML):
- Hash Tables: User preference storage and category lookups
- Priority Queues (MaxHeap): Top-K recommendation extraction
- Graph (Adjacency List): Category similarity via co-occurrence
- BFS/DFS: Related item discovery in similarity graph
- Sliding Windows: Recency-weighted recommendations
- Arrays: Scoring vectors

Recommendation Formula:
    score = α * recency_score + (1-α) * frequency_score

Input Sources:
- Extended emotion classifier
- Fashion classifier
- Food classifier
- Meme classifier
- Lifestyle classifier
- User profile builder
- Trend detection module
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, field

from dsa_structures.hash_table import HashTable
from dsa_structures.heap import MaxHeap
from dsa_structures.graph import Graph
from dsa_structures.sliding_window import CountSlidingWindow


@dataclass
class Recommendation:
    """A single recommendation item."""
    item: str
    domain: str
    score: float
    reason: str
    related_items: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'item': self.item,
            'domain': self.domain,
            'score': round(self.score, 4),
            'reason': self.reason,
            'related_items': self.related_items
        }


class RecommendationEngine:
    """
    DSA-driven recommendation engine.
    
    Uses graphs for category similarity, heaps for top-K extraction,
    and sliding windows for recency weighting.
    """
    
    # All domains and their categories
    DOMAINS = {
        'fashion': ['streetwear', 'formal', 'casual', 'vintage', 
                    'sportswear', 'luxury', 'sustainable'],
        'food': ['italian', 'asian', 'mexican', 'american',
                 'vegetarian', 'vegan', 'healthy', 'comfort'],
        'meme': ['reaction', 'template', 'text_based', 'video',
                 'wholesome', 'dark_humor', 'meta'],
        'lifestyle': ['gaming', 'tech', 'travel', 'fitness',
                      'productivity', 'art', 'news'],
        'entertainment': ['movies', 'music', 'tv', 'celebrities', 'streaming'],
        'sports': ['leagues', 'teams', 'events', 'athletes', 'terminology'],
        'politics': ['topics', 'issues', 'general'],
        'emotion': ['joy', 'anger', 'sadness', 'fear', 'surprise', 'disgust',
                    'sarcasm', 'excitement', 'boredom', 'curiosity']
    }
    
    def __init__(self, alpha: float = 0.4, window_size: int = 50):
        """
        Initialize recommendation engine.
        
        Args:
            alpha: Weight for recency vs frequency (0-1)
            window_size: Size of sliding window for recent interactions
        """
        self.alpha = alpha
        self.window_size = window_size
        
        # Hash table for user interaction history
        self.user_interactions = HashTable()
        
        # Similarity graph for categories (co-occurrence based)
        self.similarity_graph = Graph(directed=False)
        
        # Hash table for co-occurrence counts
        self.cooccurrence_counts = HashTable()
        
        # Sliding windows for recency per user
        self.recency_windows = HashTable()
        
        # Hash table for trend data integration
        self.trend_boosts = HashTable()
        
        # Initialize similarity graph with categories
        self._init_similarity_graph()
    
    def _init_similarity_graph(self) -> None:
        """
        Initialize similarity graph with predefined category relationships.
        
        Uses co-occurrence-based similarity structure.
        """
        # Add all categories as vertices
        for domain, categories in self.DOMAINS.items():
            for category in categories:
                node_id = f"{domain}:{category}"
                self.similarity_graph.add_vertex(node_id)
        
        # Define initial similarity edges (will be updated by co-occurrence)
        initial_similarities = [
            # Fashion similarities
            ('fashion:streetwear', 'fashion:casual', 0.6),
            ('fashion:streetwear', 'fashion:sportswear', 0.5),
            ('fashion:formal', 'fashion:luxury', 0.7),
            ('fashion:vintage', 'fashion:sustainable', 0.6),
            ('fashion:casual', 'fashion:sportswear', 0.5),
            
            # Food similarities
            ('food:healthy', 'food:vegetarian', 0.7),
            ('food:healthy', 'food:vegan', 0.8),
            ('food:vegetarian', 'food:vegan', 0.8),
            ('food:comfort', 'food:american', 0.6),
            ('food:asian', 'food:healthy', 0.4),
            
            # Meme similarities
            ('meme:reaction', 'meme:template', 0.6),
            ('meme:wholesome', 'meme:reaction', 0.5),
            ('meme:dark_humor', 'meme:meta', 0.4),
            ('meme:template', 'meme:video', 0.4),
            
            # Lifestyle similarities
            ('lifestyle:gaming', 'lifestyle:tech', 0.7),
            ('lifestyle:fitness', 'lifestyle:travel', 0.4),
            ('lifestyle:tech', 'lifestyle:productivity', 0.5),
            
            # Entertainment similarities
            ('entertainment:movies', 'entertainment:tv', 0.8),
            ('entertainment:music', 'entertainment:celebrities', 0.6),
            ('entertainment:streaming', 'entertainment:tv', 0.7),
            
            # Sports similarities
            ('sports:leagues', 'sports:teams', 0.9),
            ('sports:athletes', 'sports:teams', 0.8),
            ('sports:events', 'sports:leagues', 0.7),
            
            # Politics similarities
            ('politics:issues', 'politics:topics', 0.8),
            
            # Cross-domain similarities
            ('lifestyle:gaming', 'meme:reaction', 0.5),
            ('lifestyle:fitness', 'food:healthy', 0.6),
            ('lifestyle:tech', 'meme:template', 0.3),
            ('lifestyle:art', 'fashion:vintage', 0.4),
            ('sports:athletes', 'lifestyle:fitness', 0.7),
            ('sports:events', 'entertainment:tv', 0.4),
            ('entertainment:celebrities', 'fashion:luxury', 0.6),
            ('entertainment:music', 'lifestyle:art', 0.5),
            ('politics:issues', 'lifestyle:news', 0.6),
            ('politics:topics', 'meme:text_based', 0.3),
        ]
        
        for source, target, weight in initial_similarities:
            self.similarity_graph.add_edge(source, target, weight)
    
    def record_interaction(self, user_id: str, domain: str, 
                          category: str, timestamp: Optional[datetime] = None) -> None:
        """
        Record a user interaction with a category.
        
        Updates co-occurrence graph and recency window.
        
        Args:
            user_id: Unique user identifier
            domain: Domain of interaction (fashion, food, etc.)
            category: Category within domain
            timestamp: When interaction occurred
        """
        timestamp = timestamp or datetime.now()
        node_id = f"{domain}:{category}"
        
        # Get or create user's interaction history
        history = self.user_interactions.get(user_id)
        if history is None:
            history = {'frequency': HashTable(), 'recent': []}
            self.user_interactions.put(user_id, history)
        
        # Update frequency count
        history['frequency'].increment(node_id)
        
        # Update recency window
        window = self.recency_windows.get(user_id)
        if window is None:
            window = CountSlidingWindow(self.window_size)
            self.recency_windows.put(user_id, window)
        window.add((node_id, timestamp))
        
        # Update co-occurrence with other recent items
        recent_items = history['recent'][-10:]  # Last 10 items
        for recent_node, _ in recent_items:
            if recent_node != node_id:
                self._update_cooccurrence(node_id, recent_node)
        
        # Add to recent items
        history['recent'].append((node_id, timestamp))
        if len(history['recent']) > 100:
            history['recent'] = history['recent'][-100:]
    
    def _update_cooccurrence(self, node1: str, node2: str) -> None:
        """
        Update co-occurrence count between two categories.
        
        Updates similarity graph edge weight.
        """
        # Create consistent key for the pair
        key = tuple(sorted([node1, node2]))
        key_str = f"{key[0]}|{key[1]}"
        
        # Increment co-occurrence count
        count = self.cooccurrence_counts.get(key_str, 0) + 1
        self.cooccurrence_counts.put(key_str, count)
        
        # Update graph edge weight (normalized)
        max_count = 100  # Normalization factor
        weight = min(count / max_count, 1.0)
        self.similarity_graph.add_edge(node1, node2, weight)
    
    def set_trend_boost(self, domain: str, category: str, boost: float) -> None:
        """
        Set trend boost for a category from trend detection.
        
        Args:
            domain: Domain of category
            category: Category to boost
            boost: Boost factor (1.0 = no boost, 2.0 = double score)
        """
        node_id = f"{domain}:{category}"
        self.trend_boosts.put(node_id, boost)
    
    def get_recommendations(self, user_id: str, 
                           top_k: int = 10) -> Dict[str, List[Recommendation]]:
        """
        Get top-K recommendations for a user across all domains.
        
        Uses combined recency + frequency scoring with graph-based
        similarity for related item discovery.
        
        Time Complexity: O(n log k) for heap-based top-K extraction
        
        Args:
            user_id: User to get recommendations for
            top_k: Number of recommendations per domain
            
        Returns:
            Dictionary with domain -> list of Recommendation objects
        """
        history = self.user_interactions.get(user_id)
        if history is None:
            return self._get_cold_start_recommendations(top_k)
        
        frequency_table = history['frequency']
        recency_window = self.recency_windows.get(user_id)
        
        # Calculate combined scores for all categories
        all_scores = HashTable()
        
        for domain, categories in self.DOMAINS.items():
            for category in categories:
                node_id = f"{domain}:{category}"
                
                # Frequency score
                freq_count = frequency_table.get(node_id, 0)
                total_interactions = sum(frequency_table.get(f"{d}:{c}", 0) 
                                        for d, cats in self.DOMAINS.items() 
                                        for c in cats)
                freq_score = freq_count / max(total_interactions, 1)
                
                # Recency score from sliding window
                recency_score = self._calculate_recency_score(
                    recency_window, node_id) if recency_window else 0
                
                # Combined score: α * recency + (1-α) * frequency
                combined_score = (self.alpha * recency_score + 
                                 (1 - self.alpha) * freq_score)
                
                # Apply trend boost
                trend_boost = self.trend_boosts.get(node_id, 1.0)
                combined_score *= trend_boost
                
                # Add similarity boost from related high-scoring items
                similarity_boost = self._calculate_similarity_boost(
                    node_id, frequency_table)
                combined_score += 0.2 * similarity_boost
                
                all_scores.put(node_id, combined_score)
        
        # Extract top-K per domain using MaxHeap
        recommendations = {}
        for domain in self.DOMAINS:
            heap = MaxHeap()
            for category in self.DOMAINS[domain]:
                node_id = f"{domain}:{category}"
                score = all_scores.get(node_id, 0)
                heap.push(score, (category, node_id))
            
            domain_recs = []
            for score, (category, node_id) in heap.get_top_k(top_k):
                if score > 0:
                    # Find related items using BFS
                    related = self._find_related_items(node_id, limit=3)
                    reason = self._generate_reason(
                        user_id, node_id, score, history)
                    
                    domain_recs.append(Recommendation(
                        item=category,
                        domain=domain,
                        score=score,
                        reason=reason,
                        related_items=related
                    ))
            
            recommendations[domain] = domain_recs
        
        return recommendations
    
    def _calculate_recency_score(self, window: CountSlidingWindow, 
                                 target_node: str) -> float:
        """
        Calculate recency score from sliding window.
        
        More recent items get higher weight.
        """
        if window is None:
            return 0.0
        
        items = window.get_items()
        if not items:
            return 0.0
        
        score = 0.0
        for i, (node_id, _) in enumerate(items):
            if node_id == target_node:
                # Higher weight for more recent items
                recency_weight = (i + 1) / len(items)
                score += recency_weight
        
        return min(score, 1.0)
    
    def _calculate_similarity_boost(self, node_id: str, 
                                    frequency_table: HashTable) -> float:
        """
        Calculate boost from similar high-scoring items using BFS.
        
        Traverses similarity graph to find related items and weights
        by their frequency scores.
        """
        neighbors = self.similarity_graph.get_neighbors(node_id)
        if not neighbors:
            return 0.0
        
        boost = 0.0
        for neighbor in neighbors:
            edge_weight = self.similarity_graph.get_edge_weight(node_id, neighbor)
            neighbor_freq = frequency_table.get(neighbor, 0)
            boost += (edge_weight or 0) * neighbor_freq * 0.1
        
        return min(boost, 0.5)
    
    def _find_related_items(self, node_id: str, limit: int = 3) -> List[str]:
        """
        Find related items using BFS traversal of similarity graph.
        
        Time Complexity: O(V + E)
        """
        if not self.similarity_graph.has_vertex(node_id):
            return []
        
        # BFS with distance limit
        visited = set()
        related = []
        
        # Get direct neighbors sorted by edge weight
        neighbors = self.similarity_graph.get_neighbors(node_id)
        weighted_neighbors = []
        
        for neighbor in neighbors:
            weight = self.similarity_graph.get_edge_weight(node_id, neighbor)
            weighted_neighbors.append((weight or 0, neighbor))
        
        # Sort by weight descending
        weighted_neighbors.sort(reverse=True)
        
        for _, neighbor in weighted_neighbors[:limit]:
            # Extract category name from node_id
            if ':' in neighbor:
                category = neighbor.split(':')[1]
                related.append(category)
        
        return related
    
    def _generate_reason(self, user_id: str, node_id: str, 
                         score: float, history: Dict) -> str:
        """Generate explanation for recommendation."""
        freq_table = history['frequency']
        freq_count = freq_table.get(node_id, 0)
        
        trend_boost = self.trend_boosts.get(node_id, 1.0)
        
        if freq_count > 5:
            base = f"Frequently engaged ({freq_count} interactions)"
        elif freq_count > 0:
            base = f"Based on {freq_count} past interaction(s)"
        else:
            base = "Similar to your interests"
        
        if trend_boost > 1.2:
            base += " + Currently trending"
        
        return base
    
    def _get_cold_start_recommendations(self, top_k: int) -> Dict[str, List[Recommendation]]:
        """
        Get recommendations for new users with no history.
        
        Returns trending/popular items.
        """
        recommendations = {}
        
        for domain, categories in self.DOMAINS.items():
            heap = MaxHeap()
            for category in categories:
                node_id = f"{domain}:{category}"
                # Use trend boosts for cold start
                boost = self.trend_boosts.get(node_id, 0.5)
                heap.push(boost, category)
            
            domain_recs = []
            for score, category in heap.get_top_k(top_k):
                domain_recs.append(Recommendation(
                    item=category,
                    domain=domain,
                    score=score,
                    reason="Popular in this category",
                    related_items=[]
                ))
            
            recommendations[domain] = domain_recs
        
        return recommendations
    
    def get_recommendations_flat(self, user_id: str, 
                                  top_k: int = 10) -> List[Recommendation]:
        """
        Get flat list of top-K recommendations across all domains.
        
        Uses MaxHeap to merge all domain recommendations.
        """
        domain_recs = self.get_recommendations(user_id, top_k=20)
        
        # Merge all recommendations into single heap
        heap = MaxHeap()
        for domain, recs in domain_recs.items():
            for rec in recs:
                heap.push(rec.score, rec)
        
        # Extract global top-K
        result = []
        for score, rec in heap.get_top_k(top_k):
            result.append(rec)
        
        return result
    
    def get_similar_categories(self, domain: str, category: str, 
                               limit: int = 5) -> List[Tuple[str, str, float]]:
        """
        Get categories similar to given category using DFS.
        
        Returns:
            List of (domain, category, similarity_score) tuples
        """
        node_id = f"{domain}:{category}"
        if not self.similarity_graph.has_vertex(node_id):
            return []
        
        # DFS traversal for depth-first similarity
        visited = set()
        similar = []
        
        def dfs(node: str, depth: int, accumulated_weight: float):
            if depth > 2 or node in visited:
                return
            visited.add(node)
            
            if node != node_id:
                parts = node.split(':')
                if len(parts) == 2:
                    similar.append((parts[0], parts[1], accumulated_weight))
            
            for neighbor in self.similarity_graph.get_neighbors(node):
                edge_weight = self.similarity_graph.get_edge_weight(node, neighbor)
                if neighbor not in visited:
                    dfs(neighbor, depth + 1, accumulated_weight * (edge_weight or 0.5))
        
        dfs(node_id, 0, 1.0)
        
        # Sort by weight and return top results
        similar.sort(key=lambda x: x[2], reverse=True)
        return similar[:limit]
    
    def export_recommendations(self, user_id: str, 
                               top_k: int = 10) -> Dict[str, Any]:
        """
        Export recommendations in structured format.
        
        Returns:
            {
                "fashion": [{"item": "...", "score": ..., "reason": ...}],
                "food": [...],
                "memes": [...],
                "lifestyle": [...],
                "trending": [...]
            }
        """
        recs = self.get_recommendations(user_id, top_k)
        
        output = {}
        for domain, domain_recs in recs.items():
            output[domain] = [rec.to_dict() for rec in domain_recs]
        
        # Add global trending
        output['trending'] = [rec.to_dict() 
                             for rec in self.get_recommendations_flat(user_id, top_k)]
        
        return output
    
    def get_stats(self) -> Dict[str, Any]:
        """Get engine statistics."""
        return {
            'total_users': self.user_interactions.size,
            'graph_vertices': self.similarity_graph.vertex_count,
            'graph_edges': self.similarity_graph.edge_count,
            'cooccurrence_pairs': self.cooccurrence_counts.size,
            'alpha': self.alpha,
            'window_size': self.window_size
        }
