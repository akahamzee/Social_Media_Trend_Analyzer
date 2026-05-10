"""
Database Models and Schema for SQLite.

Defines tables for posts, emotions, trends, and alerts.
"""

import sqlite3
import json
from typing import Optional
from datetime import datetime
import os


class Database:
    """
    SQLite database manager.
    
    Creates and manages the database schema for the emotion analyzer.
    """
    
    def __init__(self, db_path: str = "emotion_analyzer.db"):
        """
        Initialize database connection.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.connection: Optional[sqlite3.Connection] = None
        self._init_database()
    
    def _init_database(self) -> None:
        """Initialize database and create tables."""
        self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        self._create_tables()
    
    def _create_tables(self) -> None:
        """Create all required tables."""
        cursor = self.connection.cursor()
        
        # Posts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id TEXT PRIMARY KEY,
                text TEXT NOT NULL,
                cleaned_text TEXT,
                platform TEXT NOT NULL,
                username TEXT,
                user_id TEXT,
                created_at TIMESTAMP,
                collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                hashtags TEXT,
                mentions TEXT,
                engagement TEXT,
                metadata TEXT
            )
        ''')
        
        # Emotions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS emotions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id TEXT NOT NULL,
                joy REAL DEFAULT 0,
                anger REAL DEFAULT 0,
                sadness REAL DEFAULT 0,
                fear REAL DEFAULT 0,
                disgust REAL DEFAULT 0,
                surprise REAL DEFAULT 0,
                dominant_emotion TEXT,
                confidence REAL,
                classifier_type TEXT,
                analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (post_id) REFERENCES posts(id)
            )
        ''')
        
        # Trends table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trends (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hashtag TEXT NOT NULL,
                count INTEGER DEFAULT 1,
                velocity REAL DEFAULT 0,
                first_seen TIMESTAMP,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                platforms TEXT,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Alerts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id TEXT PRIMARY KEY,
                alert_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                emotion TEXT,
                value REAL,
                baseline REAL,
                z_score REAL,
                description TEXT,
                context TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                acknowledged INTEGER DEFAULT 0
            )
        ''')
        
        # Topic co-occurrences table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS topic_cooccurrences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic1 TEXT NOT NULL,
                topic2 TEXT NOT NULL,
                weight REAL DEFAULT 1,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(topic1, topic2)
            )
        ''')
        
        # ========== NEW TABLES FOR MULTI-DOMAIN ANALYTICS ==========
        
        # Fashion trends table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fashion_trends (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                count INTEGER DEFAULT 1,
                velocity REAL DEFAULT 0,
                spike_detected INTEGER DEFAULT 0,
                first_seen TIMESTAMP,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Food trends table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS food_trends (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                count INTEGER DEFAULT 1,
                velocity REAL DEFAULT 0,
                spike_detected INTEGER DEFAULT 0,
                first_seen TIMESTAMP,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Meme trends table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS meme_trends (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                count INTEGER DEFAULT 1,
                velocity REAL DEFAULT 0,
                spike_detected INTEGER DEFAULT 0,
                first_seen TIMESTAMP,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Lifestyle trends table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS lifestyle_trends (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                count INTEGER DEFAULT 1,
                velocity REAL DEFAULT 0,
                spike_detected INTEGER DEFAULT 0,
                first_seen TIMESTAMP,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # User profiles table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL UNIQUE,
                fashion_scores TEXT,
                food_scores TEXT,
                meme_scores TEXT,
                lifestyle_scores TEXT,
                emotion_scores TEXT,
                interaction_count INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Recommendations table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS recommendations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                domain TEXT NOT NULL,
                category TEXT NOT NULL,
                score REAL,
                reason TEXT,
                related_items TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES user_profiles(user_id)
            )
        ''')
        
        # Create indexes for faster queries
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_posts_platform ON posts(platform)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_posts_created ON posts(created_at)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_emotions_post ON emotions(post_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_emotions_dominant ON emotions(dominant_emotion)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_trends_hashtag ON trends(hashtag)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_alerts_type ON alerts(alert_type)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_alerts_severity ON alerts(severity)')
        
        # New indexes for multi-domain tables
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_fashion_category ON fashion_trends(category)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_food_category ON food_trends(category)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_meme_category ON meme_trends(category)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_lifestyle_category ON lifestyle_trends(category)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_profiles_user ON user_profiles(user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_recommendations_user ON recommendations(user_id)')
        
        self.connection.commit()
    
    def get_connection(self) -> sqlite3.Connection:
        """Get database connection."""
        if self.connection is None:
            self._init_database()
        return self.connection
    
    def execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """Execute a query and return cursor."""
        return self.connection.execute(query, params)
    
    def execute_many(self, query: str, params_list: list) -> None:
        """Execute query with multiple parameter sets."""
        self.connection.executemany(query, params_list)
        self.connection.commit()
    
    def commit(self) -> None:
        """Commit current transaction."""
        self.connection.commit()
    
    def close(self) -> None:
        """Close database connection."""
        if self.connection:
            self.connection.close()
            self.connection = None
    
    def get_table_counts(self) -> dict:
        """Get row counts for all tables."""
        tables = ['posts', 'emotions', 'trends', 'alerts', 'topic_cooccurrences']
        counts = {}
        
        for table in tables:
            cursor = self.execute(f'SELECT COUNT(*) FROM {table}')
            counts[table] = cursor.fetchone()[0]
        
        return counts
    
    def clear_all(self) -> None:
        """Clear all data from tables (for testing)."""
        tables = ['emotions', 'alerts', 'trends', 'topic_cooccurrences', 'posts']
        for table in tables:
            self.execute(f'DELETE FROM {table}')
        self.commit()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
