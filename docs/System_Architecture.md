# System Architecture Report

## Emotion-Based Social Media Trend Analyzer

This document describes the system architecture, module interactions, data flow, and design decisions.

---

## 1. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        FRONTEND DASHBOARD                           │
│                     (Streamlit + Plotly)                            │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐  │
│  │ Emotion  │ │ Trending │ │ Network  │ │  Posts   │ │  Alerts  │  │
│  │  Charts  │ │  Charts  │ │  Graph   │ │  Table   │ │   View   │  │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘  │
└───────┼────────────┼────────────┼────────────┼────────────┼────────┘
        │            │            │            │            │
        └────────────┴────────────┴────────────┴────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                          BACKEND ENGINE                              │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐         │
│  │ Data Collection│  │  Preprocessing │  │ Emotion Engine │         │
│  │   (Mock APIs)  │──│  (NLP Pipeline)│──│  (Ensemble)    │         │
│  └────────────────┘  └────────────────┘  └────────────────┘         │
│           │                   │                   │                  │
│           ▼                   ▼                   ▼                  │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐         │
│  │ Trend Detection│  │ DSA Structures │  │    Database    │         │
│  │(Hashtags/Graph)│◄─│ (Core Library) │──│   (SQLite)     │         │
│  └────────────────┘  └────────────────┘  └────────────────┘         │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 2. Module Descriptions

### 2.1 Data Collection Module

**Location**: `backend/data_collection/`

**Purpose**: Collect social media posts from multiple platforms.

**Components**:
- `twitter_api.py` - Mock Twitter API with realistic tweet generation
- `facebook_api.py` - Mock Facebook API with posts and reactions
- `instagram_api.py` - Mock Instagram API with captions
- `stream_manager.py` - Unified streaming manager using Queue DS

**Data Flow**:
```
Mock APIs → UnifiedPost → Queue → Processing Pipeline
```

### 2.2 Preprocessing Module

**Location**: `backend/preprocessing/`

**Purpose**: Clean and normalize text for analysis.

**Components**:
- `text_processor.py` - Tokenization, stopwords, lemmatization
- `emoji_mapper.py` - Emoji to text conversion
- `pipeline.py` - Complete preprocessing pipeline

**Pipeline Steps**:
```
Raw Text → URL Removal → Lowercase → Tokenize → 
Stopword Removal → Lemmatization → Emoji Mapping → Processed Output
```

### 2.3 Emotion Engine Module

**Location**: `backend/emotion_engine/`

**Purpose**: Classify emotions in text.

**Components**:
- `lexicon_classifier.py` - Dictionary-based using Hash Table
- `transformer_classifier.py` - Simulated transformer model
- `ensemble.py` - Weighted combination of both classifiers

**Architecture**:
```
Input Text ──┬──► Lexicon Classifier ──┬──► Weighted Ensemble ──► Emotion Scores
             │         (40%)           │        Combiner
             └──► Transformer ─────────┘
                     (60%)
```

### 2.4 Trend Detection Module

**Location**: `backend/trend_detection/`

**Purpose**: Identify trending topics and detect emotional spikes.

**Components**:
- `hashtag_tracker.py` - Frequency tracking with Hash Table + Max-Heap
- `topic_graph.py` - Co-occurrence network with Graph + BFS/DFS
- `spike_detector.py` - Anomaly detection with Sliding Window

### 2.5 DSA Structures Module

**Location**: `backend/dsa_structures/`

**Purpose**: Core data structure implementations.

**Components**:
| File | Data Structure | Primary Use |
|------|----------------|-------------|
| `linked_list.py` | Singly/Doubly Linked List | Post streaming |
| `hash_table.py` | Hash Table with chaining | Lexicon lookup |
| `graph.py` | Adjacency List Graph | Topic network |
| `heap.py` | Max-Heap, Min-Heap | Top-k trending |
| `queue_ds.py` | Queue, Circular Buffer | Event buffering |
| `sliding_window.py` | Time-based Window | Spike detection |

### 2.6 Database Module

**Location**: `backend/database/`

**Purpose**: Persist and retrieve data.

**Components**:
- `models.py` - SQLite schema and connection management
- `crud.py` - Repository classes for CRUD operations

**Schema**:
```sql
posts (id, text, platform, created_at, hashtags, ...)
emotions (id, post_id, joy, anger, sadness, fear, disgust, surprise, ...)
trends (id, hashtag, count, velocity, ...)
alerts (id, alert_type, severity, emotion, z_score, ...)
```

### 2.7 Frontend Dashboard

**Location**: `frontend_dashboard/`

**Purpose**: Interactive visualization and user interface.

**Components**:
- `app.py` - Streamlit application with Plotly charts

**Features**:
- Real-time emotion distribution pie chart
- Emotion timeline line chart
- Trending hashtags bar chart
- Topic co-occurrence network graph
- Posts data table
- Spike alert notifications
- **Multi-domain analytics tabs** (fashion, food, meme, lifestyle)
- **User profile viewer**
- **Recommendation panel**

### 2.8 Classification Module (NEW)

**Location**: `backend/classification/`

**Purpose**: Multi-domain content classification using DSA.

**Components**:
| File | Categories | DSA Used |
|------|------------|----------|
| `fashion_classifier.py` | 7 fashion styles | Hash Table, Arrays |
| `food_classifier.py` | 8 cuisine types | Hash Table, Arrays |
| `meme_classifier.py` | 7 meme formats | Hash Table, Arrays |
| `lifestyle_classifier.py` | 8 lifestyle topics | Hash Table, Arrays |
| `extended_emotion_classifier.py` | 4 extended emotions | Hash Table, Arrays |

### 2.9 User Profiling Module (NEW)

**Location**: `backend/user_profiling/`

**Purpose**: Aggregate user preferences across domains.

**Components**:
- `profile_builder.py` - Builds long-term preference vectors

**DSA**: Hash Table (profiles), MaxHeap (top-K preferences), Arrays (vectors)

**Scoring**: `score = α × recency + (1-α) × frequency`

### 2.10 Recommendation Engine (NEW)

**Location**: `backend/recommender/`

**Purpose**: DSA-driven recommendations (no ML).

**Components**:
- `recommendation_engine.py` - Pure DSA recommendation system

**DSA Used**:
| DSA | Purpose |
|-----|---------|
| Hash Table | User history, frequency counting |
| MaxHeap | Top-K recommendations |
| Graph | Category similarity (co-occurrence) |
| BFS/DFS | Related item discovery |
| Sliding Window | Recency weighting |

---

## 3. Data Flow Diagram

```
┌──────────────┐
│  Mock APIs   │
│ Twitter/FB/IG│
└──────┬───────┘
       │ Raw Posts
       ▼
┌──────────────┐
│Stream Manager│
│   (Queue)    │
└──────┬───────┘
       │ UnifiedPost
       ▼
┌──────────────┐
│ Preprocessor │
│ (NLP Pipeline)│
└──────┬───────┘
       │ PreprocessedPost
       ├─────────────────────┬─────────────────────┐
       ▼                     ▼                     ▼
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Emotion    │     │   Hashtag    │     │    Topic     │
│  Classifier  │     │   Tracker    │     │    Graph     │
│  (Ensemble)  │     │(Hash+Heap)   │     │(Adjacency)   │
└──────┬───────┘     └──────┬───────┘     └──────┬───────┘
       │                    │                    │
       ▼                    ▼                    ▼
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│    Spike     │     │   Trending   │     │  Community   │
│   Detector   │     │   Topics     │     │  Detection   │
│(Sliding Win) │     │              │     │  (BFS/DFS)   │
└──────┬───────┘     └──────────────┘     └──────────────┘
       │
       ▼
┌──────────────┐
│    Alerts    │
└──────────────┘
       │
       ▼
┌──────────────┐
│   Database   │
│   (SQLite)   │
└──────────────┘
       │
       ▼
┌──────────────┐
│  Dashboard   │
│ (Streamlit)  │
└──────────────┘
```

---

## 4. Design Decisions

### 4.1 Full Python Implementation
**Decision**: Use Python for entire stack instead of C++ backend.

**Rationale**:
- Easier NLP library integration (NLTK, spaCy patterns)
- Faster development and debugging
- Simpler deployment without compilation
- Sufficient performance for demonstration scale

### 4.2 SQLite Database
**Decision**: Use SQLite instead of MongoDB/PostgreSQL.

**Rationale**:
- Zero configuration required
- File-based, easy to distribute
- Sufficient for project scale
- ACID compliant

### 4.3 Simulated Transformer
**Decision**: Use simulated transformer instead of real HuggingFace model.

**Rationale**:
- No large model downloads required
- Works without GPU
- Demonstrates architecture concepts
- Can be easily replaced with real model

### 4.4 Streamlit Dashboard
**Decision**: Use Streamlit instead of Flask/Django + React.

**Rationale**:
- Python-native, consistent stack
- Rapid prototyping
- Built-in interactivity
- Easy Plotly integration

---

## 5. Scalability Considerations

### Current Limitations
- In-memory data structures (not persistent between sessions)
- Single-threaded processing
- Local SQLite database

### Potential Improvements
- Redis for caching and real-time data
- PostgreSQL for production database
- Celery for async task processing
- Docker containerization
- Kubernetes for scaling

---

## 6. Security Considerations

### Current Implementation
- Mock APIs (no real credentials)
- Local database
- No authentication

### Production Recommendations
- OAuth for social media APIs
- Environment variables for secrets
- User authentication
- Rate limiting
- Input sanitization
