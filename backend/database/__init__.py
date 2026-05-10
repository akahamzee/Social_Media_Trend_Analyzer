# Database Package
"""
Database layer with SQLite for posts, emotions, trends, alerts,
and multi-domain analytics (fashion, food, meme, lifestyle trends, user profiles).
"""

from .models import Database
from .crud import (
    PostRepository, EmotionRepository, TrendRepository, AlertRepository,
    FashionTrendRepository, FoodTrendRepository, MemeTrendRepository,
    LifestyleTrendRepository, UserProfileRepository, RecommendationRepository
)

__all__ = [
    'Database', 'PostRepository', 'EmotionRepository', 'TrendRepository', 'AlertRepository',
    'FashionTrendRepository', 'FoodTrendRepository', 'MemeTrendRepository',
    'LifestyleTrendRepository', 'UserProfileRepository', 'RecommendationRepository'
]
