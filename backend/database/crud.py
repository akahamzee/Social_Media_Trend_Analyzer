"""
CRUD Operations for Database.

Provides repository classes for each table with complete CRUD operations.
"""

import json
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from .models import Database


class PostRepository:
    """Repository for post operations."""
    
    def __init__(self, db: Database):
        self.db = db
    
    def create(self, post_data: Dict) -> str:
        """Insert a new post."""
        query = '''
            INSERT OR REPLACE INTO posts 
            (id, text, cleaned_text, platform, username, user_id, 
             created_at, hashtags, mentions, engagement, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        params = (
            post_data.get('id'),
            post_data.get('text'),
            post_data.get('cleaned_text'),
            post_data.get('platform'),
            post_data.get('username'),
            post_data.get('user_id'),
            post_data.get('created_at'),
            json.dumps(post_data.get('hashtags', [])),
            json.dumps(post_data.get('mentions', [])),
            json.dumps(post_data.get('engagement', {})),
            json.dumps(post_data.get('metadata', {}))
        )
        self.db.execute(query, params)
        self.db.commit()
        return post_data.get('id')
    
    def create_many(self, posts: List[Dict]) -> int:
        """Insert multiple posts."""
        count = 0
        for post in posts:
            self.create(post)
            count += 1
        return count
    
    def get_by_id(self, post_id: str) -> Optional[Dict]:
        """Get a post by ID."""
        cursor = self.db.execute('SELECT * FROM posts WHERE id = ?', (post_id,))
        row = cursor.fetchone()
        if row:
            return self._row_to_dict(row)
        return None
    
    def get_all(self, limit: int = 100, offset: int = 0) -> List[Dict]:
        """Get all posts with pagination."""
        cursor = self.db.execute(
            'SELECT * FROM posts ORDER BY created_at DESC LIMIT ? OFFSET ?',
            (limit, offset)
        )
        return [self._row_to_dict(row) for row in cursor.fetchall()]
    
    def get_by_platform(self, platform: str, limit: int = 100) -> List[Dict]:
        """Get posts by platform."""
        cursor = self.db.execute(
            'SELECT * FROM posts WHERE platform = ? ORDER BY created_at DESC LIMIT ?',
            (platform, limit)
        )
        return [self._row_to_dict(row) for row in cursor.fetchall()]
    
    def get_recent(self, hours: int = 24) -> List[Dict]:
        """Get recent posts."""
        since = datetime.now() - timedelta(hours=hours)
        cursor = self.db.execute(
            'SELECT * FROM posts WHERE created_at >= ? ORDER BY created_at DESC',
            (since.isoformat(),)
        )
        return [self._row_to_dict(row) for row in cursor.fetchall()]
    
    def delete(self, post_id: str) -> bool:
        """Delete a post."""
        cursor = self.db.execute('DELETE FROM posts WHERE id = ?', (post_id,))
        self.db.commit()
        return cursor.rowcount > 0
    
    def count(self) -> int:
        """Get total post count."""
        cursor = self.db.execute('SELECT COUNT(*) FROM posts')
        return cursor.fetchone()[0]
    
    def _row_to_dict(self, row) -> Dict:
        """Convert database row to dictionary."""
        return {
            'id': row['id'],
            'text': row['text'],
            'cleaned_text': row['cleaned_text'],
            'platform': row['platform'],
            'username': row['username'],
            'user_id': row['user_id'],
            'created_at': row['created_at'],
            'collected_at': row['collected_at'],
            'hashtags': json.loads(row['hashtags'] or '[]'),
            'mentions': json.loads(row['mentions'] or '[]'),
            'engagement': json.loads(row['engagement'] or '{}'),
            'metadata': json.loads(row['metadata'] or '{}')
        }


class EmotionRepository:
    """Repository for emotion analysis results."""
    
    def __init__(self, db: Database):
        self.db = db
    
    def create(self, emotion_data: Dict) -> int:
        """Insert emotion analysis result."""
        query = '''
            INSERT INTO emotions 
            (post_id, joy, anger, sadness, fear, disgust, surprise,
             dominant_emotion, confidence, classifier_type)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        params = (
            emotion_data.get('post_id'),
            emotion_data.get('joy', 0),
            emotion_data.get('anger', 0),
            emotion_data.get('sadness', 0),
            emotion_data.get('fear', 0),
            emotion_data.get('disgust', 0),
            emotion_data.get('surprise', 0),
            emotion_data.get('dominant_emotion'),
            emotion_data.get('confidence'),
            emotion_data.get('classifier_type', 'ensemble')
        )
        cursor = self.db.execute(query, params)
        self.db.commit()
        return cursor.lastrowid
    
    def get_by_post_id(self, post_id: str) -> Optional[Dict]:
        """Get emotions for a specific post."""
        cursor = self.db.execute(
            'SELECT * FROM emotions WHERE post_id = ? ORDER BY analyzed_at DESC LIMIT 1',
            (post_id,)
        )
        row = cursor.fetchone()
        if row:
            return self._row_to_dict(row)
        return None
    
    def get_emotion_distribution(self, hours: int = 24) -> Dict[str, float]:
        """Get emotion distribution over time period."""
        since = datetime.now() - timedelta(hours=hours)
        cursor = self.db.execute('''
            SELECT 
                AVG(joy) as joy, AVG(anger) as anger, AVG(sadness) as sadness,
                AVG(fear) as fear, AVG(disgust) as disgust, AVG(surprise) as surprise
            FROM emotions WHERE analyzed_at >= ?
        ''', (since.isoformat(),))
        row = cursor.fetchone()
        if row:
            return {
                'joy': row['joy'] or 0,
                'anger': row['anger'] or 0,
                'sadness': row['sadness'] or 0,
                'fear': row['fear'] or 0,
                'disgust': row['disgust'] or 0,
                'surprise': row['surprise'] or 0
            }
        return {}
    
    def get_dominant_emotion_counts(self) -> Dict[str, int]:
        """Get count of posts by dominant emotion."""
        cursor = self.db.execute('''
            SELECT dominant_emotion, COUNT(*) as count
            FROM emotions
            GROUP BY dominant_emotion
        ''')
        return {row['dominant_emotion']: row['count'] for row in cursor.fetchall()}
    
    def get_timeline(self, emotion: str, hours: int = 24) -> List[Dict]:
        """Get emotion scores over time."""
        since = datetime.now() - timedelta(hours=hours)
        cursor = self.db.execute(f'''
            SELECT {emotion}, analyzed_at FROM emotions
            WHERE analyzed_at >= ?
            ORDER BY analyzed_at ASC
        ''', (since.isoformat(),))
        return [{'value': row[emotion], 'timestamp': row['analyzed_at']} 
                for row in cursor.fetchall()]
    
    def _row_to_dict(self, row) -> Dict:
        return {
            'id': row['id'],
            'post_id': row['post_id'],
            'joy': row['joy'],
            'anger': row['anger'],
            'sadness': row['sadness'],
            'fear': row['fear'],
            'disgust': row['disgust'],
            'surprise': row['surprise'],
            'dominant_emotion': row['dominant_emotion'],
            'confidence': row['confidence'],
            'classifier_type': row['classifier_type'],
            'analyzed_at': row['analyzed_at']
        }


class TrendRepository:
    """Repository for trending topics."""
    
    def __init__(self, db: Database):
        self.db = db
    
    def upsert(self, hashtag: str, platform: str = None) -> None:
        """Insert or update a trending hashtag."""
        existing = self.db.execute(
            'SELECT * FROM trends WHERE hashtag = ?', (hashtag,)
        ).fetchone()
        
        if existing:
            new_count = existing['count'] + 1
            platforms = json.loads(existing['platforms'] or '{}')
            if platform:
                platforms[platform] = platforms.get(platform, 0) + 1
            
            self.db.execute('''
                UPDATE trends SET count = ?, platforms = ?, last_seen = ?
                WHERE hashtag = ?
            ''', (new_count, json.dumps(platforms), datetime.now().isoformat(), hashtag))
        else:
            platforms = {platform: 1} if platform else {}
            self.db.execute('''
                INSERT INTO trends (hashtag, count, first_seen, platforms)
                VALUES (?, 1, ?, ?)
            ''', (hashtag, datetime.now().isoformat(), json.dumps(platforms)))
        
        self.db.commit()
    
    def get_top(self, limit: int = 10) -> List[Dict]:
        """Get top trending hashtags."""
        cursor = self.db.execute('''
            SELECT * FROM trends ORDER BY count DESC LIMIT ?
        ''', (limit,))
        return [self._row_to_dict(row) for row in cursor.fetchall()]
    
    def get_by_hashtag(self, hashtag: str) -> Optional[Dict]:
        """Get trend data for a specific hashtag."""
        cursor = self.db.execute('SELECT * FROM trends WHERE hashtag = ?', (hashtag,))
        row = cursor.fetchone()
        return self._row_to_dict(row) if row else None
    
    def _row_to_dict(self, row) -> Dict:
        return {
            'id': row['id'],
            'hashtag': row['hashtag'],
            'count': row['count'],
            'velocity': row['velocity'],
            'first_seen': row['first_seen'],
            'last_seen': row['last_seen'],
            'platforms': json.loads(row['platforms'] or '{}')
        }


class AlertRepository:
    """Repository for alerts."""
    
    def __init__(self, db: Database):
        self.db = db
    
    def create(self, alert_data: Dict) -> str:
        """Insert a new alert."""
        query = '''
            INSERT OR REPLACE INTO alerts 
            (id, alert_type, severity, emotion, value, baseline, z_score, description, context)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        params = (
            alert_data.get('alert_id'),
            alert_data.get('alert_type'),
            alert_data.get('severity'),
            alert_data.get('emotion'),
            alert_data.get('value'),
            alert_data.get('baseline'),
            alert_data.get('z_score'),
            alert_data.get('description'),
            alert_data.get('context')
        )
        self.db.execute(query, params)
        self.db.commit()
        return alert_data.get('alert_id')
    
    def get_all(self, limit: int = 100) -> List[Dict]:
        """Get all alerts."""
        cursor = self.db.execute(
            'SELECT * FROM alerts ORDER BY created_at DESC LIMIT ?', (limit,)
        )
        return [self._row_to_dict(row) for row in cursor.fetchall()]
    
    def get_unacknowledged(self) -> List[Dict]:
        """Get unacknowledged alerts."""
        cursor = self.db.execute(
            'SELECT * FROM alerts WHERE acknowledged = 0 ORDER BY created_at DESC'
        )
        return [self._row_to_dict(row) for row in cursor.fetchall()]
    
    def get_by_severity(self, severity: str) -> List[Dict]:
        """Get alerts by severity."""
        cursor = self.db.execute(
            'SELECT * FROM alerts WHERE severity = ? ORDER BY created_at DESC',
            (severity,)
        )
        return [self._row_to_dict(row) for row in cursor.fetchall()]
    
    def acknowledge(self, alert_id: str) -> bool:
        """Mark an alert as acknowledged."""
        cursor = self.db.execute(
            'UPDATE alerts SET acknowledged = 1 WHERE id = ?', (alert_id,)
        )
        self.db.commit()
        return cursor.rowcount > 0
    
    def _row_to_dict(self, row) -> Dict:
        return {
            'id': row['id'],
            'alert_type': row['alert_type'],
            'severity': row['severity'],
            'emotion': row['emotion'],
            'value': row['value'],
            'baseline': row['baseline'],
            'z_score': row['z_score'],
            'description': row['description'],
            'context': row['context'],
            'created_at': row['created_at'],
            'acknowledged': bool(row['acknowledged'])
        }


# ========== NEW REPOSITORIES FOR MULTI-DOMAIN ANALYTICS ==========

class DomainTrendRepository:
    """
    Generic repository for domain-specific trends.
    
    Handles fashion_trends, food_trends, meme_trends, lifestyle_trends tables.
    """
    
    def __init__(self, db: Database, table_name: str):
        self.db = db
        self.table_name = table_name
    
    def upsert(self, category: str, velocity: float = 0, spike: bool = False) -> None:
        """Insert or update a trend category."""
        existing = self.db.execute(
            f'SELECT * FROM {self.table_name} WHERE category = ?', (category,)
        ).fetchone()
        
        if existing:
            new_count = existing['count'] + 1
            self.db.execute(f'''
                UPDATE {self.table_name} 
                SET count = ?, velocity = ?, spike_detected = ?, last_seen = ?
                WHERE category = ?
            ''', (new_count, velocity, int(spike), datetime.now().isoformat(), category))
        else:
            self.db.execute(f'''
                INSERT INTO {self.table_name} (category, count, velocity, spike_detected, first_seen)
                VALUES (?, 1, ?, ?, ?)
            ''', (category, velocity, int(spike), datetime.now().isoformat()))
        
        self.db.commit()
    
    def get_top(self, limit: int = 10) -> List[Dict]:
        """Get top trending categories."""
        cursor = self.db.execute(f'''
            SELECT * FROM {self.table_name} ORDER BY count DESC LIMIT ?
        ''', (limit,))
        return [self._row_to_dict(row) for row in cursor.fetchall()]
    
    def get_spikes(self) -> List[Dict]:
        """Get categories with detected spikes."""
        cursor = self.db.execute(f'''
            SELECT * FROM {self.table_name} WHERE spike_detected = 1 ORDER BY count DESC
        ''')
        return [self._row_to_dict(row) for row in cursor.fetchall()]
    
    def get_by_category(self, category: str) -> Optional[Dict]:
        """Get trend data for a specific category."""
        cursor = self.db.execute(
            f'SELECT * FROM {self.table_name} WHERE category = ?', (category,)
        )
        row = cursor.fetchone()
        return self._row_to_dict(row) if row else None
    
    def clear(self) -> None:
        """Clear all trends."""
        self.db.execute(f'DELETE FROM {self.table_name}')
        self.db.commit()
    
    def _row_to_dict(self, row) -> Dict:
        return {
            'id': row['id'],
            'category': row['category'],
            'count': row['count'],
            'velocity': row['velocity'],
            'spike_detected': bool(row['spike_detected']),
            'first_seen': row['first_seen'],
            'last_seen': row['last_seen'],
            'recorded_at': row['recorded_at']
        }


class FashionTrendRepository(DomainTrendRepository):
    """Repository for fashion trends."""
    def __init__(self, db: Database):
        super().__init__(db, 'fashion_trends')


class FoodTrendRepository(DomainTrendRepository):
    """Repository for food trends."""
    def __init__(self, db: Database):
        super().__init__(db, 'food_trends')


class MemeTrendRepository(DomainTrendRepository):
    """Repository for meme trends."""
    def __init__(self, db: Database):
        super().__init__(db, 'meme_trends')


class LifestyleTrendRepository(DomainTrendRepository):
    """Repository for lifestyle trends."""
    def __init__(self, db: Database):
        super().__init__(db, 'lifestyle_trends')


class UserProfileRepository:
    """Repository for user profiles."""
    
    def __init__(self, db: Database):
        self.db = db
    
    def upsert(self, profile_data: Dict) -> str:
        """Insert or update a user profile."""
        user_id = profile_data.get('user_id')
        existing = self.db.execute(
            'SELECT * FROM user_profiles WHERE user_id = ?', (user_id,)
        ).fetchone()
        
        if existing:
            self.db.execute('''
                UPDATE user_profiles SET
                    fashion_scores = ?, food_scores = ?, meme_scores = ?,
                    lifestyle_scores = ?, emotion_scores = ?,
                    interaction_count = ?, updated_at = ?
                WHERE user_id = ?
            ''', (
                json.dumps(profile_data.get('fashion_scores', {})),
                json.dumps(profile_data.get('food_scores', {})),
                json.dumps(profile_data.get('meme_scores', {})),
                json.dumps(profile_data.get('lifestyle_scores', {})),
                json.dumps(profile_data.get('emotion_scores', {})),
                profile_data.get('interaction_count', 0),
                datetime.now().isoformat(),
                user_id
            ))
        else:
            self.db.execute('''
                INSERT INTO user_profiles 
                (user_id, fashion_scores, food_scores, meme_scores, 
                 lifestyle_scores, emotion_scores, interaction_count)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                user_id,
                json.dumps(profile_data.get('fashion_scores', {})),
                json.dumps(profile_data.get('food_scores', {})),
                json.dumps(profile_data.get('meme_scores', {})),
                json.dumps(profile_data.get('lifestyle_scores', {})),
                json.dumps(profile_data.get('emotion_scores', {})),
                profile_data.get('interaction_count', 0)
            ))
        
        self.db.commit()
        return user_id
    
    def get_by_user_id(self, user_id: str) -> Optional[Dict]:
        """Get profile by user ID."""
        cursor = self.db.execute(
            'SELECT * FROM user_profiles WHERE user_id = ?', (user_id,)
        )
        row = cursor.fetchone()
        return self._row_to_dict(row) if row else None
    
    def get_all(self, limit: int = 100) -> List[Dict]:
        """Get all profiles."""
        cursor = self.db.execute(
            'SELECT * FROM user_profiles ORDER BY updated_at DESC LIMIT ?', (limit,)
        )
        return [self._row_to_dict(row) for row in cursor.fetchall()]
    
    def delete(self, user_id: str) -> bool:
        """Delete a profile."""
        cursor = self.db.execute(
            'DELETE FROM user_profiles WHERE user_id = ?', (user_id,)
        )
        self.db.commit()
        return cursor.rowcount > 0
    
    def count(self) -> int:
        """Get total profile count."""
        cursor = self.db.execute('SELECT COUNT(*) FROM user_profiles')
        return cursor.fetchone()[0]
    
    def _row_to_dict(self, row) -> Dict:
        return {
            'id': row['id'],
            'user_id': row['user_id'],
            'fashion_scores': json.loads(row['fashion_scores'] or '{}'),
            'food_scores': json.loads(row['food_scores'] or '{}'),
            'meme_scores': json.loads(row['meme_scores'] or '{}'),
            'lifestyle_scores': json.loads(row['lifestyle_scores'] or '{}'),
            'emotion_scores': json.loads(row['emotion_scores'] or '{}'),
            'interaction_count': row['interaction_count'],
            'created_at': row['created_at'],
            'updated_at': row['updated_at']
        }


class RecommendationRepository:
    """Repository for recommendations."""
    
    def __init__(self, db: Database):
        self.db = db
    
    def create(self, rec_data: Dict) -> int:
        """Insert a recommendation."""
        query = '''
            INSERT INTO recommendations 
            (user_id, domain, category, score, reason, related_items)
            VALUES (?, ?, ?, ?, ?, ?)
        '''
        cursor = self.db.execute(query, (
            rec_data.get('user_id'),
            rec_data.get('domain'),
            rec_data.get('category'),
            rec_data.get('score'),
            rec_data.get('reason'),
            json.dumps(rec_data.get('related_items', []))
        ))
        self.db.commit()
        return cursor.lastrowid
    
    def create_many(self, user_id: str, recommendations: List[Dict]) -> int:
        """Insert multiple recommendations for a user."""
        # Clear old recommendations first
        self.db.execute('DELETE FROM recommendations WHERE user_id = ?', (user_id,))
        
        count = 0
        for rec in recommendations:
            rec['user_id'] = user_id
            self.create(rec)
            count += 1
        return count
    
    def get_by_user_id(self, user_id: str, limit: int = 20) -> List[Dict]:
        """Get recommendations for a user."""
        cursor = self.db.execute('''
            SELECT * FROM recommendations WHERE user_id = ?
            ORDER BY score DESC LIMIT ?
        ''', (user_id, limit))
        return [self._row_to_dict(row) for row in cursor.fetchall()]
    
    def get_by_domain(self, user_id: str, domain: str, limit: int = 10) -> List[Dict]:
        """Get recommendations for a user in a specific domain."""
        cursor = self.db.execute('''
            SELECT * FROM recommendations 
            WHERE user_id = ? AND domain = ?
            ORDER BY score DESC LIMIT ?
        ''', (user_id, domain, limit))
        return [self._row_to_dict(row) for row in cursor.fetchall()]
    
    def clear_for_user(self, user_id: str) -> None:
        """Clear all recommendations for a user."""
        self.db.execute('DELETE FROM recommendations WHERE user_id = ?', (user_id,))
        self.db.commit()
    
    def _row_to_dict(self, row) -> Dict:
        return {
            'id': row['id'],
            'user_id': row['user_id'],
            'domain': row['domain'],
            'category': row['category'],
            'score': row['score'],
            'reason': row['reason'],
            'related_items': json.loads(row['related_items'] or '[]'),
            'created_at': row['created_at']
        }
