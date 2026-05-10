"""
Topic Graph for Co-occurrence Network Analysis.

Uses Graph data structure with BFS/DFS for community detection.
"""

from typing import Dict, List, Set, Tuple, Optional
from dataclasses import dataclass
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from dsa_structures.graph import Graph, Edge


@dataclass
class TopicCluster:
    """A cluster of related topics."""
    topics: List[str]
    central_topic: str
    size: int
    total_weight: float


class TopicGraph:
    """
    Topic co-occurrence graph for analyzing relationships.
    
    DSA Used:
    - Graph with adjacency list representation
    - BFS for finding connected components (topic communities)
    - DFS for exploring topic chains
    - Edge weights for co-occurrence strength
    """
    
    def __init__(self):
        """Initialize topic graph."""
        self.graph = Graph(directed=False)
        self._co_occurrence_count = 0
    
    def add_co_occurrence(self, topics: List[str], weight: float = 1.0) -> None:
        """
        Add co-occurrence relationship between topics.
        
        All topics in the list are considered to co-occur.
        
        Args:
            topics: List of topics that appear together
            weight: Weight to add to each edge
        """
        topics = [t.lower() for t in topics]
        
        # Add edges between all pairs
        for i in range(len(topics)):
            for j in range(i + 1, len(topics)):
                self.graph.increment_edge_weight(topics[i], topics[j], weight)
        
        self._co_occurrence_count += 1
    
    def add_hashtag_co_occurrence(self, hashtags: List[str]) -> None:
        """
        Add co-occurrence for hashtags from a post.
        
        Args:
            hashtags: List of hashtags from a single post
        """
        # Normalize hashtags
        normalized = [h.lower().strip() for h in hashtags if h.strip()]
        if len(normalized) > 1:
            self.add_co_occurrence(normalized)
    
    def get_related_topics(self, topic: str, max_depth: int = 1) -> List[Tuple[str, float]]:
        """
        Get topics related to a given topic using BFS.
        
        Args:
            topic: The starting topic
            max_depth: How many hops to explore
            
        Returns:
            List of (topic, weight) tuples sorted by weight
        """
        topic = topic.lower()
        if not self.graph.has_vertex(topic):
            return []
        
        related = []
        visited = {topic}
        queue = [(topic, 0)]
        
        while queue:
            current, depth = queue.pop(0)
            
            if depth >= max_depth:
                continue
            
            for neighbor in self.graph.get_neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    weight = self.graph.get_edge_weight(current, neighbor)
                    related.append((neighbor, weight))
                    queue.append((neighbor, depth + 1))
        
        # Sort by weight descending
        related.sort(key=lambda x: x[1], reverse=True)
        return related
    
    def find_communities_bfs(self) -> List[TopicCluster]:
        """
        Find topic communities using BFS (connected components).
        
        Each connected component is a community of related topics.
        
        Returns:
            List of TopicCluster objects
        """
        components = self.graph.find_connected_components()
        clusters = []
        
        for component in components:
            if len(component) == 0:
                continue
            
            # Find central topic (highest degree)
            degrees = [(topic, self.graph.get_degree(topic)) for topic in component]
            central = max(degrees, key=lambda x: x[1])[0]
            
            # Calculate total weight
            total_weight = 0.0
            for topic in component:
                for neighbor in self.graph.get_neighbors(topic):
                    if neighbor in component:
                        total_weight += self.graph.get_edge_weight(topic, neighbor) or 0
            total_weight /= 2  # Each edge counted twice
            
            clusters.append(TopicCluster(
                topics=component,
                central_topic=central,
                size=len(component),
                total_weight=total_weight
            ))
        
        # Sort by size
        clusters.sort(key=lambda c: c.size, reverse=True)
        return clusters
    
    def explore_topic_chain(self, start_topic: str, max_length: int = 5) -> List[str]:
        """
        Explore a chain of related topics using DFS.
        
        Follows the strongest connections at each step.
        
        Args:
            start_topic: Starting topic
            max_length: Maximum chain length
            
        Returns:
            List of topics in the chain
        """
        start_topic = start_topic.lower()
        if not self.graph.has_vertex(start_topic):
            return []
        
        chain = [start_topic]
        visited = {start_topic}
        current = start_topic
        
        while len(chain) < max_length:
            # Get neighbors sorted by edge weight
            neighbors = []
            for neighbor in self.graph.get_neighbors(current):
                if neighbor not in visited:
                    weight = self.graph.get_edge_weight(current, neighbor)
                    neighbors.append((neighbor, weight))
            
            if not neighbors:
                break
            
            # Follow strongest connection
            neighbors.sort(key=lambda x: x[1], reverse=True)
            next_topic = neighbors[0][0]
            
            chain.append(next_topic)
            visited.add(next_topic)
            current = next_topic
        
        return chain
    
    def get_strongest_connections(self, top_k: int = 10) -> List[Edge]:
        """
        Get the strongest co-occurrence edges.
        
        Args:
            top_k: Number of edges to return
            
        Returns:
            List of Edge objects sorted by weight
        """
        return self.graph.get_strongest_edges(top_k)
    
    def get_most_connected_topics(self, top_k: int = 10) -> List[Tuple[str, int]]:
        """
        Get topics with most connections.
        
        Args:
            top_k: Number of topics to return
            
        Returns:
            List of (topic, degree) tuples
        """
        return self.graph.get_most_connected(top_k)
    
    def get_network_data(self) -> Dict:
        """
        Get network data for visualization.
        
        Returns:
            Dictionary with nodes and edges for visualization
        """
        nodes = []
        for vertex in self.graph.get_vertices():
            nodes.append({
                'id': vertex,
                'label': vertex,
                'degree': self.graph.get_degree(vertex)
            })
        
        edges = []
        for edge in self.graph.get_edges():
            edges.append({
                'source': edge.source,
                'target': edge.target,
                'weight': edge.weight
            })
        
        return {
            'nodes': nodes,
            'edges': edges,
            'node_count': len(nodes),
            'edge_count': len(edges)
        }
    
    def get_stats(self) -> Dict:
        """Get graph statistics."""
        return {
            'topics': self.graph.vertex_count,
            'connections': self.graph.edge_count,
            'co_occurrences_processed': self._co_occurrence_count,
            'communities': len(self.graph.find_connected_components())
        }
