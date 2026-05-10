# Data Structures & Algorithms Usage Report

## Emotion-Based Social Media Trend Analyzer

This document explains every data structure and algorithm used in the project, with implementation details, complexity analysis, and usage examples.

---

## Table of Contents

1. [Linked List](#1-linked-list)
2. [Hash Table](#2-hash-table)
3. [Graph (Adjacency List)](#3-graph-adjacency-list)
4. [Heap / Priority Queue](#4-heap--priority-queue)
5. [Queue](#5-queue)
6. [Sliding Window Algorithm](#6-sliding-window-algorithm)
7. [BFS and DFS](#7-bfs-and-dfs)
8. [Complexity Summary](#8-complexity-summary)

---

## 1. Linked List

### Implementation
**File**: `backend/dsa_structures/linked_list.py`

### Description
A singly linked list where each node contains data and a reference to the next node.

### Structure
```
┌──────────┐    ┌──────────┐    ┌──────────┐
│  Data    │───►│  Data    │───►│  Data    │───► NULL
│  Next ───│    │  Next ───│    │  Next ───│
└──────────┘    └──────────┘    └──────────┘
    HEAD                            TAIL
```

### Usage in Project
- **Post Streaming**: Dynamically stores incoming social media posts
- **Sequential Processing**: Maintains order for batch processing
- **Memory Efficiency**: No pre-allocation needed

### Operations
| Operation | Time Complexity | Description |
|-----------|-----------------|-------------|
| Insert at head | O(1) | Add new post to front |
| Insert at tail | O(1) | Add new post to queue |
| Delete at head | O(1) | Remove processed post |
| Search | O(n) | Find specific post |
| Traverse | O(n) | Process all posts |

### Example Usage
```python
from dsa_structures.linked_list import LinkedList

posts = LinkedList()
posts.append({"text": "Hello world!", "emotion": "joy"})
posts.append({"text": "Feeling sad", "emotion": "sadness"})

for post in posts:
    process(post)
```

---

## 2. Hash Table

### Implementation
**File**: `backend/dsa_structures/hash_table.py`

### Description
A hash table with separate chaining for collision resolution. Uses MD5 hashing for strings.

### Structure
```
Index   Buckets (Chains)
  0  ──► [key1:val1] ──► [key2:val2] ──► NULL
  1  ──► NULL
  2  ──► [key3:val3] ──► NULL
  3  ──► [key4:val4] ──► [key5:val5] ──► NULL
  ...
```

### Usage in Project
1. **Emotion Lexicon Storage**: Maps words to emotions with O(1) lookup
2. **Hashtag Frequency Counting**: Tracks occurrence counts
3. **Emoji Mapping**: Converts emojis to text descriptions

### Operations
| Operation | Average | Worst Case | Description |
|-----------|---------|------------|-------------|
| Put | O(1) | O(n) | Insert/update key-value |
| Get | O(1) | O(n) | Retrieve value by key |
| Remove | O(1) | O(n) | Delete key-value pair |
| Contains | O(1) | O(n) | Check if key exists |

### Example Usage
```python
from dsa_structures.hash_table import HashTable

lexicon = HashTable()
lexicon.put("happy", ("joy", 1.0))
lexicon.put("angry", ("anger", 1.0))

emotion, weight = lexicon.get("happy")  # O(1) lookup
```

---

## 3. Graph (Adjacency List)

### Implementation
**File**: `backend/dsa_structures/graph.py`

### Description
An undirected weighted graph using adjacency lists. Vertices are topic/hashtags, edges represent co-occurrence.

### Structure
```
Adjacency List:
  #AI ────► {#ML: 5, #DeepLearning: 3}
  #ML ────► {#AI: 5, #Python: 2}
  #Python ► {#ML: 2, #Coding: 4}
```

### Visual Representation
```
        #AI ─────5───── #ML
         │               │
         3               2
         │               │
   #DeepLearning      #Python ───4─── #Coding
```

### Usage in Project
- **Topic Co-occurrence Network**: Maps which hashtags appear together
- **Community Detection**: Finds clusters of related topics
- **Influence Analysis**: Identifies central/important topics

### Operations
| Operation | Time Complexity | Description |
|-----------|-----------------|-------------|
| Add vertex | O(1) | Add new topic |
| Add edge | O(1) | Record co-occurrence |
| Get neighbors | O(degree) | Find related topics |
| BFS/DFS | O(V + E) | Traverse network |

---

## 4. Heap / Priority Queue

### Implementation
**File**: `backend/dsa_structures/heap.py`

### Description
A max-heap (and min-heap) implementation for priority-based extraction.

### Structure (Max-Heap)
```
                    [100]
                   /     \
               [80]      [90]
              /    \    /    \
           [50]  [60] [70]  [40]
```
**Property**: Parent ≥ Children (Max-Heap)

### Usage in Project
- **Top-K Trending**: Extract top trending hashtags efficiently
- **Priority Processing**: Process high-emotion posts first
- **Leaderboards**: Real-time ranking updates

### Operations
| Operation | Time Complexity | Description |
|-----------|-----------------|-------------|
| Push | O(log n) | Insert with priority |
| Pop | O(log n) | Extract max/min |
| Peek | O(1) | View top element |
| Get top-k | O(k log n) | Extract k highest |

### Example Usage
```python
from dsa_structures.heap import MaxHeap

trending = MaxHeap()
trending.push(100, "#AI")
trending.push(50, "#Coding")
trending.push(200, "#Viral")

top = trending.get_top_k(2)  # [(200, "#Viral"), (100, "#AI")]
```

---

## 5. Queue

### Implementation
**File**: `backend/dsa_structures/queue_ds.py`

### Description
FIFO (First-In-First-Out) queue with optional size limit. Includes circular buffer variant.

### Structure
```
ENQUEUE                              DEQUEUE
   ↓                                    ↓
┌──────┬──────┬──────┬──────┬──────┐
│ Post │ Post │ Post │ Post │ Post │
│  1   │  2   │  3   │  4   │  5   │
└──────┴──────┴──────┴──────┴──────┘
 FRONT                          BACK
```

### Usage in Project
- **Stream Buffering**: Buffer incoming posts from social media
- **Event Processing**: Process posts in arrival order
- **Rate Limiting**: Control processing speed

### Operations
| Operation | Time Complexity | Description |
|-----------|-----------------|-------------|
| Enqueue | O(1) | Add to back |
| Dequeue | O(1)* | Remove from front |
| Peek | O(1) | View front element |
| Size | O(1) | Get queue length |

*Note: O(n) for list-based implementation, O(1) for circular buffer

---

## 6. Sliding Window Algorithm

### Implementation
**File**: `backend/dsa_structures/sliding_window.py`

### Description
Time-based or count-based window for computing statistics over recent data.

### Visualization
```
Time ──────────────────────────────────────────►
      │◄──────── Window (60 min) ────────►│
      ┌─────────────────────────────────────┐
Posts │ P1 │ P2 │ P3 │ P4 │ P5 │ P6 │ P7 │ P8 │
      └─────────────────────────────────────┘
                                    ▲
                              New posts enter,
                              old posts exit
```

### Usage in Project
- **Spike Detection**: Monitor emotion levels for sudden changes
- **Running Statistics**: Calculate mean, std dev of emotion scores
- **Anomaly Detection**: Z-score based alerting

### Algorithm (Spike Detection)
```
1. Maintain sliding window of recent emotion scores
2. Calculate running mean (μ) and standard deviation (σ)
3. For each new score x:
   - Calculate z-score: z = (x - μ) / σ
   - If |z| > threshold: ALERT!
```

### Complexity
| Operation | Time Complexity | Description |
|-----------|-----------------|-------------|
| Add | O(1) amortized | Add new value |
| Get stats | O(n) | Calculate mean/std |
| Cleanup | O(k) | Remove old values |

---

## 7. BFS and DFS

### Implementation
**File**: `backend/dsa_structures/graph.py` (methods of Graph class)

### Breadth-First Search (BFS)
Explores all neighbors at current depth before going deeper.

```
Start: #AI
Level 0: #AI
Level 1: #ML, #DeepLearning
Level 2: #Python, #TensorFlow
```

**Use Case**: Finding all connected topics (communities)

### Depth-First Search (DFS)
Explores as far as possible along each branch before backtracking.

```
Path: #AI → #ML → #Python → #Coding → (backtrack) → ...
```

**Use Case**: Exploring topic chains, finding paths

### Comparison
| Aspect | BFS | DFS |
|--------|-----|-----|
| Data Structure | Queue | Stack |
| Memory | O(V) | O(V) |
| Time | O(V+E) | O(V+E) |
| Best for | Shortest path, Level exploration | Path finding, Connectivity |

### Example Usage
```python
from dsa_structures.graph import Graph

g = Graph()
g.add_edge("#AI", "#ML")
g.add_edge("#ML", "#Python")

# Find all connected topics
connected = g.bfs("#AI")  # ['#AI', '#ML', '#Python']

# Find topic chain
chain = g.dfs("#AI")  # ['#AI', '#ML', '#Python']

# Find communities
communities = g.find_connected_components()
```

---

## 8. Complexity Summary

### Time Complexity
| Data Structure | Insert | Search | Delete | Special |
|----------------|--------|--------|--------|---------|
| Linked List | O(1) | O(n) | O(1)* | - |
| Hash Table | O(1) avg | O(1) avg | O(1) avg | - |
| Graph | O(1) | O(V) | O(V+E) | BFS/DFS: O(V+E) |
| Heap | O(log n) | O(n) | O(log n) | Top-k: O(k log n) |
| Queue | O(1) | O(n) | O(1) | - |
| Sliding Window | O(1) | - | O(1) | Stats: O(n) |

### Space Complexity
| Data Structure | Space |
|----------------|-------|
| Linked List | O(n) |
| Hash Table | O(n) |
| Graph | O(V + E) |
| Heap | O(n) |
| Queue | O(n) or O(capacity) |
| Sliding Window | O(window size) |

---

## 9. Multi-Domain Analytics Extension (NEW)

This section documents the DSA usage in the extended multi-domain analytics modules.

### 9.1 Classification Modules

**Files**: `backend/classification/*.py`

Each classifier uses:
- **Hash Table**: O(1) keyword-to-category lookup for classification rules
- **Arrays**: Category score vectors for normalized probability distribution

| Module | Hash Table Usage | Array Usage |
|--------|------------------|-------------|
| FashionClassifier | 50+ fashion keywords→categories | 7-element score vector |
| FoodClassifier | 60+ food keywords→cuisines | 8-element score vector |
| MemeClassifier | 40+ meme keywords→formats | 7-element score vector |
| LifestyleClassifier | 70+ lifestyle keywords→topics | 8-element score vector |
| ExtendedEmotionClassifier | 50+ emotion keywords + patterns | 4-element score vector |

### 9.2 User Profiling

**File**: `backend/user_profiling/profile_builder.py`

| DSA | Purpose | Complexity |
|-----|---------|------------|
| Hash Table | User profile storage and retrieval | O(1) get/put |
| MaxHeap | Top-K preference extraction | O(n log k) |
| Arrays | Preference vectors per domain | O(n) normalization |

**Scoring Formula**:
```
score = α × recency_score + (1-α) × frequency_score
```

### 9.3 Recommendation Engine

**File**: `backend/recommender/recommendation_engine.py`

This is a **pure DSA-driven** recommendation system (no ML):

| DSA | Purpose | Complexity |
|-----|---------|------------|
| Hash Table | User interaction history, frequency counting | O(1) |
| MaxHeap | Top-K recommendations per domain | O(n log k) |
| Graph | Category similarity via co-occurrence | O(1) edge updates |
| BFS | Finding related items in similarity graph | O(V+E) |
| DFS | Deep similarity exploration | O(V+E) |
| Sliding Window | Recency-weighted scoring | O(1) add, O(n) stats |

**Graph Structure**:
```
Category Similarity Graph:
  fashion:streetwear ──0.6── fashion:casual
         │                        │
        0.5                      0.5
         │                        │
  fashion:sportswear        lifestyle:fitness
```

### 9.4 Multi-Domain Trend Tracker

**File**: `backend/trend_detection/multi_domain_tracker.py`

| DSA | Purpose | Complexity |
|-----|---------|------------|
| Hash Table (FrequencyCounter) | Per-domain category counts | O(1) increment |
| MaxHeap | Top trending categories per domain | O(n log k) |
| Graph | Cross-domain co-occurrence network | O(1) edge add |
| Sliding Window | Spike detection via z-score | O(n) stats |

**Spike Detection Algorithm**:
```
1. Add new observation to sliding window
2. Calculate μ (mean) and σ (std dev) of window
3. Compute z-score: z = (recent_mean - μ) / σ
4. If z > threshold (default 2.0): SPIKE DETECTED
```

---

## Conclusion

This project demonstrates the practical application of fundamental data structures and algorithms in a real-world NLP and social media analysis context. Each DSA was chosen for its specific performance characteristics matching the use case requirements.

The multi-domain analytics extension further showcases how DSA can power complex recommendation systems without relying on machine learning, using graphs for similarity, heaps for ranking, and hash tables for efficient lookups.
