"""
Graph Implementation for Topic Co-occurrence Networks

This module implements a graph data structure using adjacency lists for:
- Modeling topic/hashtag co-occurrence relationships
- Finding connected topic communities using BFS/DFS
- Analyzing the structure of trending topic networks

Time Complexity:
    - Add vertex: O(1)
    - Add edge: O(1)
    - Remove vertex: O(V + E)
    - Remove edge: O(E)
    - BFS/DFS: O(V + E)

Space Complexity: O(V + E) where V = vertices, E = edges
"""

from typing import Any, Dict, List, Set, Optional, Tuple, Deque
from collections import deque
from dataclasses import dataclass


@dataclass
class Edge:
    """
    Represents an edge in the graph.
    
    Attributes:
        source: Source vertex
        target: Target vertex
        weight: Edge weight (e.g., co-occurrence count)
    """
    source: Any
    target: Any
    weight: float = 1.0
    
    def __repr__(self) -> str:
        return f"Edge({self.source} -> {self.target}, weight={self.weight})"


class Graph:
    """
    A weighted graph implementation using adjacency lists.
    
    This data structure is used in the project for:
    1. Topic co-occurrence networks (hashtags that appear together)
    2. Finding topic communities using connected components
    3. Identifying central/influential topics
    
    Attributes:
        directed: Whether the graph is directed
        adjacency_list: Dictionary mapping vertices to their neighbors
    """
    
    def __init__(self, directed: bool = False):
        """
        Initialize the graph.
        
        Args:
            directed: If True, creates a directed graph
        """
        self.directed = directed
        self._adjacency_list: Dict[Any, Dict[Any, float]] = {}
        self._vertex_count = 0
        self._edge_count = 0
    
    @property
    def vertex_count(self) -> int:
        """Return the number of vertices."""
        return self._vertex_count
    
    @property
    def edge_count(self) -> int:
        """Return the number of edges."""
        return self._edge_count
    
    def add_vertex(self, vertex: Any) -> bool:
        """
        Add a vertex to the graph.
        
        Time Complexity: O(1)
        
        Args:
            vertex: The vertex to add
            
        Returns:
            True if vertex was added, False if already exists
        """
        if vertex in self._adjacency_list:
            return False
        
        self._adjacency_list[vertex] = {}
        self._vertex_count += 1
        return True
    
    def add_edge(self, source: Any, target: Any, weight: float = 1.0) -> None:
        """
        Add an edge between two vertices.
        
        If vertices don't exist, they are created automatically.
        If edge already exists, the weight is updated.
        
        Time Complexity: O(1)
        
        Args:
            source: Source vertex
            target: Target vertex
            weight: Edge weight (default 1.0)
        """
        # Ensure vertices exist
        if source not in self._adjacency_list:
            self.add_vertex(source)
        if target not in self._adjacency_list:
            self.add_vertex(target)
        
        # Check if edge already exists
        is_new_edge = target not in self._adjacency_list[source]
        
        # Add edge
        self._adjacency_list[source][target] = weight
        
        # If undirected, add reverse edge
        if not self.directed:
            self._adjacency_list[target][source] = weight
        
        if is_new_edge:
            self._edge_count += 1
    
    def increment_edge_weight(self, source: Any, target: Any, amount: float = 1.0) -> float:
        """
        Increment the weight of an edge (or create with initial weight if not exists).
        
        Useful for counting co-occurrences.
        
        Args:
            source: Source vertex
            target: Target vertex
            amount: Amount to increment
            
        Returns:
            The new edge weight
        """
        current_weight = self.get_edge_weight(source, target) or 0.0
        new_weight = current_weight + amount
        self.add_edge(source, target, new_weight)
        return new_weight
    
    def remove_edge(self, source: Any, target: Any) -> bool:
        """
        Remove an edge from the graph.
        
        Args:
            source: Source vertex
            target: Target vertex
            
        Returns:
            True if edge was removed, False if didn't exist
        """
        if source not in self._adjacency_list:
            return False
        if target not in self._adjacency_list[source]:
            return False
        
        del self._adjacency_list[source][target]
        
        if not self.directed:
            del self._adjacency_list[target][source]
        
        self._edge_count -= 1
        return True
    
    def remove_vertex(self, vertex: Any) -> bool:
        """
        Remove a vertex and all its edges.
        
        Time Complexity: O(V + E)
        
        Args:
            vertex: The vertex to remove
            
        Returns:
            True if vertex was removed, False if didn't exist
        """
        if vertex not in self._adjacency_list:
            return False
        
        # Remove all edges to this vertex
        for other_vertex in self._adjacency_list:
            if vertex in self._adjacency_list[other_vertex]:
                del self._adjacency_list[other_vertex][vertex]
                if self.directed:
                    self._edge_count -= 1
        
        # Count edges from this vertex
        edges_from_vertex = len(self._adjacency_list[vertex])
        
        # Remove this vertex
        del self._adjacency_list[vertex]
        self._vertex_count -= 1
        
        if not self.directed:
            self._edge_count -= edges_from_vertex
        else:
            self._edge_count -= edges_from_vertex
        
        return True
    
    def has_vertex(self, vertex: Any) -> bool:
        """Check if a vertex exists."""
        return vertex in self._adjacency_list
    
    def has_edge(self, source: Any, target: Any) -> bool:
        """Check if an edge exists."""
        if source not in self._adjacency_list:
            return False
        return target in self._adjacency_list[source]
    
    def get_neighbors(self, vertex: Any) -> List[Any]:
        """
        Get all neighbors of a vertex.
        
        Args:
            vertex: The vertex to get neighbors for
            
        Returns:
            List of neighboring vertices
        """
        if vertex not in self._adjacency_list:
            return []
        return list(self._adjacency_list[vertex].keys())
    
    def get_edge_weight(self, source: Any, target: Any) -> Optional[float]:
        """
        Get the weight of an edge.
        
        Args:
            source: Source vertex
            target: Target vertex
            
        Returns:
            Edge weight, or None if edge doesn't exist
        """
        if source not in self._adjacency_list:
            return None
        return self._adjacency_list[source].get(target)
    
    def get_vertices(self) -> List[Any]:
        """Return all vertices in the graph."""
        return list(self._adjacency_list.keys())
    
    def get_edges(self) -> List[Edge]:
        """Return all edges in the graph."""
        edges = []
        seen = set()
        
        for source, neighbors in self._adjacency_list.items():
            for target, weight in neighbors.items():
                if self.directed:
                    edges.append(Edge(source, target, weight))
                else:
                    # For undirected, avoid duplicates
                    edge_key = tuple(sorted([str(source), str(target)]))
                    if edge_key not in seen:
                        edges.append(Edge(source, target, weight))
                        seen.add(edge_key)
        
        return edges
    
    def get_degree(self, vertex: Any) -> int:
        """Get the degree of a vertex."""
        if vertex not in self._adjacency_list:
            return 0
        return len(self._adjacency_list[vertex])
    
    def bfs(self, start: Any) -> List[Any]:
        """
        Perform Breadth-First Search from a starting vertex.
        
        Used for:
        - Finding all connected topics
        - Level-order traversal of topic relationships
        
        Time Complexity: O(V + E)
        
        Args:
            start: The starting vertex
            
        Returns:
            List of vertices in BFS order
        """
        if start not in self._adjacency_list:
            return []
        
        visited: Set[Any] = set()
        queue: Deque[Any] = deque([start])
        result: List[Any] = []
        
        visited.add(start)
        
        while queue:
            vertex = queue.popleft()
            result.append(vertex)
            
            for neighbor in self._adjacency_list[vertex]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        
        return result
    
    def dfs(self, start: Any) -> List[Any]:
        """
        Perform Depth-First Search from a starting vertex.
        
        Used for:
        - Exploring topic chains deeply before backtracking
        - Finding connected components
        
        Time Complexity: O(V + E)
        
        Args:
            start: The starting vertex
            
        Returns:
            List of vertices in DFS order
        """
        if start not in self._adjacency_list:
            return []
        
        visited: Set[Any] = set()
        result: List[Any] = []
        
        def dfs_recursive(vertex: Any) -> None:
            visited.add(vertex)
            result.append(vertex)
            
            for neighbor in self._adjacency_list[vertex]:
                if neighbor not in visited:
                    dfs_recursive(neighbor)
        
        dfs_recursive(start)
        return result
    
    def dfs_iterative(self, start: Any) -> List[Any]:
        """
        Iterative DFS implementation (avoids stack overflow for large graphs).
        
        Args:
            start: The starting vertex
            
        Returns:
            List of vertices in DFS order
        """
        if start not in self._adjacency_list:
            return []
        
        visited: Set[Any] = set()
        stack: List[Any] = [start]
        result: List[Any] = []
        
        while stack:
            vertex = stack.pop()
            
            if vertex not in visited:
                visited.add(vertex)
                result.append(vertex)
                
                # Add neighbors in reverse order for consistent ordering
                for neighbor in reversed(list(self._adjacency_list[vertex].keys())):
                    if neighbor not in visited:
                        stack.append(neighbor)
        
        return result
    
    def find_connected_components(self) -> List[List[Any]]:
        """
        Find all connected components in the graph.
        
        Used for finding topic communities that frequently appear together.
        
        Time Complexity: O(V + E)
        
        Returns:
            List of components, each component is a list of vertices
        """
        visited: Set[Any] = set()
        components: List[List[Any]] = []
        
        for vertex in self._adjacency_list:
            if vertex not in visited:
                # BFS to find all vertices in this component
                component = self.bfs(vertex)
                visited.update(component)
                components.append(component)
        
        return components
    
    def get_most_connected(self, n: int = 10) -> List[Tuple[Any, int]]:
        """
        Get the n most connected vertices (by degree).
        
        Useful for finding the most influential/central topics.
        
        Args:
            n: Number of vertices to return
            
        Returns:
            List of (vertex, degree) tuples sorted by degree
        """
        degrees = [(v, self.get_degree(v)) for v in self._adjacency_list]
        sorted_degrees = sorted(degrees, key=lambda x: x[1], reverse=True)
        return sorted_degrees[:n]
    
    def get_strongest_edges(self, n: int = 10) -> List[Edge]:
        """
        Get the n edges with highest weight.
        
        Useful for finding the strongest topic co-occurrences.
        
        Args:
            n: Number of edges to return
            
        Returns:
            List of Edge objects sorted by weight
        """
        edges = self.get_edges()
        sorted_edges = sorted(edges, key=lambda e: e.weight, reverse=True)
        return sorted_edges[:n]
    
    def to_adjacency_matrix(self) -> Tuple[List[Any], List[List[float]]]:
        """
        Convert the graph to an adjacency matrix.
        
        Returns:
            Tuple of (vertex list, adjacency matrix)
        """
        vertices = self.get_vertices()
        n = len(vertices)
        vertex_index = {v: i for i, v in enumerate(vertices)}
        
        matrix = [[0.0] * n for _ in range(n)]
        
        for source, neighbors in self._adjacency_list.items():
            for target, weight in neighbors.items():
                i = vertex_index[source]
                j = vertex_index[target]
                matrix[i][j] = weight
        
        return vertices, matrix
    
    def __repr__(self) -> str:
        return f"Graph(vertices={self.vertex_count}, edges={self.edge_count}, directed={self.directed})"
    
    def __len__(self) -> int:
        return self.vertex_count
