# API Documentation

## Emotion-Based Social Media Trend Analyzer

This document describes the mock API endpoints, parameters, and response formats.

---

## Table of Contents

1. [Twitter Mock API](#1-twitter-mock-api)
2. [Facebook Mock API](#2-facebook-mock-api)
3. [Instagram Mock API](#3-instagram-mock-api)
4. [Stream Manager API](#4-stream-manager-api)
5. [Data Models](#5-data-models)

---

## 1. Twitter Mock API

**Class**: `TwitterMockAPI`  
**Location**: `backend/data_collection/twitter_api.py`

### Methods

#### `get_tweets(count, emotion_filter)`
Fetch simulated tweets.

**Parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| count | int | 10 | Number of tweets to generate |
| emotion_filter | str | None | Filter by emotion (joy, anger, etc.) |

**Returns**: `List[Tweet]`

**Example**:
```python
api = TwitterMockAPI()
tweets = api.get_tweets(count=20, emotion_filter="joy")
```

#### `stream_tweets(batch_size)`
Simulate streaming tweets.

**Parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| batch_size | int | 5 | Tweets per batch |

**Returns**: `List[Tweet]`

#### `search_tweets(query, count)`
Search for tweets containing query.

**Parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| query | str | required | Search term |
| count | int | 10 | Max results |

**Returns**: `List[Tweet]`

---

## 2. Facebook Mock API

**Class**: `FacebookMockAPI`  
**Location**: `backend/data_collection/facebook_api.py`

### Methods

#### `get_posts(count, emotion_filter)`
Fetch simulated Facebook posts.

**Parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| count | int | 10 | Number of posts |
| emotion_filter | str | None | Filter by emotion |

**Returns**: `List[FacebookPost]`

**Example**:
```python
api = FacebookMockAPI()
posts = api.get_posts(count=15)
```

#### `stream_posts(batch_size)`
Simulate streaming posts.

**Returns**: `List[FacebookPost]`

---

## 3. Instagram Mock API

**Class**: `InstagramMockAPI`  
**Location**: `backend/data_collection/instagram_api.py`

### Methods

#### `get_posts(count, emotion_filter)`
Fetch simulated Instagram posts.

**Parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| count | int | 10 | Number of posts |
| emotion_filter | str | None | Filter by emotion |

**Returns**: `List[InstagramPost]`

**Example**:
```python
api = InstagramMockAPI()
posts = api.get_posts(count=10)
```

---

## 4. Stream Manager API

**Class**: `StreamManager`  
**Location**: `backend/data_collection/stream_manager.py`

### Methods

#### `fetch_batch(count_per_platform)`
Fetch posts from all platforms.

**Parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| count_per_platform | int | 5 | Posts per platform |

**Returns**: `List[UnifiedPost]`

**Example**:
```python
manager = StreamManager()
posts = manager.fetch_batch(count_per_platform=10)
# Returns ~30 posts (10 each from Twitter, Facebook, Instagram)
```

#### `stream(batch_size, interval, max_batches)`
Continuous streaming generator.

**Parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| batch_size | int | 5 | Posts per platform per batch |
| interval | float | 1.0 | Seconds between batches |
| max_batches | int | None | Max batches (None = infinite) |

**Returns**: `Generator[List[UnifiedPost]]`

**Example**:
```python
for batch in manager.stream(batch_size=5, max_batches=10):
    process(batch)
```

#### `get_queued_posts(count)`
Get posts from internal queue.

**Returns**: `List[UnifiedPost]`

#### `get_stats()`
Get collection statistics.

**Returns**: `Dict[str, int]`
```python
{
    'twitter': 100,
    'facebook': 100,
    'instagram': 100,
    'total': 300
}
```

---

## 5. Data Models

### Tweet
```python
@dataclass
class Tweet:
    id: str              # Unique identifier
    text: str            # Tweet content
    user_id: str         # User identifier
    username: str        # Display name
    created_at: datetime # Timestamp
    hashtags: List[str]  # Extracted hashtags
    mentions: List[str]  # @mentions
    retweet_count: int   # Retweet count
    like_count: int      # Like count
    reply_count: int     # Reply count
    platform: str = "twitter"
```

### FacebookPost
```python
@dataclass
class FacebookPost:
    id: str                      # Unique identifier
    text: str                    # Post content
    user_id: str                 # User identifier
    user_name: str               # Display name
    created_at: datetime         # Timestamp
    reactions: Dict[str, int]    # {like: 10, love: 5, ...}
    comments_count: int          # Comment count
    shares_count: int            # Share count
    hashtags: List[str]          # Extracted hashtags
    platform: str = "facebook"
```

### InstagramPost
```python
@dataclass
class InstagramPost:
    id: str              # Unique identifier
    caption: str         # Post caption
    user_id: str         # User identifier
    username: str        # Display name
    created_at: datetime # Timestamp
    likes_count: int     # Like count
    comments_count: int  # Comment count
    hashtags: List[str]  # Extracted hashtags
    media_type: str      # image/video/carousel
    platform: str = "instagram"
```

### UnifiedPost
```python
@dataclass
class UnifiedPost:
    id: str                     # Unique identifier
    text: str                   # Post content
    user_id: str                # User identifier
    username: str               # Display name
    created_at: datetime        # Timestamp
    platform: str               # Source platform
    hashtags: List[str]         # Extracted hashtags
    engagement: Dict[str, int]  # Normalized engagement metrics
    original_data: Dict         # Original post data
```

---

## 6. Error Handling

All APIs return empty lists on errors rather than raising exceptions:

```python
try:
    tweets = api.get_tweets(count=10)
except Exception as e:
    return []  # Graceful degradation
```

---

## 7. Rate Limiting

Mock APIs do not implement rate limiting. For production use with real APIs:

- Twitter: 900 requests / 15 min
- Facebook: 200 requests / hour
- Instagram: 200 requests / hour

Implement exponential backoff and request queuing for production.

---

## 8. Multi-Domain Classification API (NEW)

### FashionClassifier
**Location**: `backend/classification/fashion_classifier.py`

```python
classifier = FashionClassifier()
result = classifier.classify("Love my new Supreme hoodie!")
# Returns: {'dominant_category': 'streetwear', 'confidence': 0.85, 'scores': {...}}
```

### FoodClassifier, MemeClassifier, LifestyleClassifier
Same interface - `classify(text)` returns `{dominant_category, confidence, scores}`

---

## 9. User Profiling API (NEW)

**Class**: `ProfileBuilder`  
**Location**: `backend/user_profiling/profile_builder.py`

```python
builder = ProfileBuilder(alpha=0.3)
profile = builder.update_profile('user123', "Text to analyze")
top_prefs = builder.get_top_preferences('user123', 'fashion', top_k=3)
summary = builder.get_profile_summary('user123')
```

---

## 10. Recommendation Engine API (NEW)

**Class**: `RecommendationEngine`  
**Location**: `backend/recommender/recommendation_engine.py`

```python
engine = RecommendationEngine(alpha=0.4)
engine.record_interaction('user123', 'fashion', 'streetwear')
recs = engine.get_recommendations('user123', top_k=5)
# Returns: {'fashion': [...], 'food': [...], 'lifestyle': [...], ...}
```

