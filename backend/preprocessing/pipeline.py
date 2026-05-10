"""
Preprocessing Pipeline for Social Media Text.

Combines all preprocessing steps into a configurable pipeline.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime

from .text_processor import TextProcessor, ProcessedText
from .emoji_mapper import EmojiMapper


@dataclass
class PreprocessedPost:
    """Complete preprocessed post with all extracted features."""
    post_id: str
    original_text: str
    cleaned_text: str
    tokens: List[str]
    lemmas: List[str]
    hashtags: List[str]
    mentions: List[str]
    urls: List[str]
    emoji_text: str
    emoji_emotions: Dict[str, float]
    platform: str
    username: str
    created_at: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'post_id': self.post_id,
            'original_text': self.original_text,
            'cleaned_text': self.cleaned_text,
            'tokens': self.tokens,
            'lemmas': self.lemmas,
            'hashtags': self.hashtags,
            'mentions': self.mentions,
            'urls': self.urls,
            'emoji_text': self.emoji_text,
            'emoji_emotions': self.emoji_emotions,
            'platform': self.platform,
            'username': self.username,
            'created_at': self.created_at.isoformat(),
            'metadata': self.metadata
        }


class PreprocessingPipeline:
    """
    Complete preprocessing pipeline for social media posts.
    
    Combines:
    - Text cleaning and normalization
    - Tokenization and lemmatization
    - Hashtag/mention/URL extraction
    - Emoji to text conversion
    - Emoji emotion analysis
    """
    
    def __init__(self, 
                 remove_stopwords: bool = True,
                 lowercase: bool = True,
                 lemmatize: bool = True,
                 convert_emojis: bool = True):
        """
        Initialize preprocessing pipeline.
        
        Args:
            remove_stopwords: Whether to remove stopwords
            lowercase: Whether to lowercase text
            lemmatize: Whether to apply lemmatization
            convert_emojis: Whether to convert emojis to text
        """
        self.text_processor = TextProcessor(
            remove_stopwords=remove_stopwords,
            lowercase=lowercase,
            lemmatize=lemmatize
        )
        self.emoji_mapper = EmojiMapper()
        self.convert_emojis = convert_emojis
        
        self.stats = {
            'posts_processed': 0,
            'total_tokens': 0,
            'total_hashtags': 0,
            'total_emojis': 0
        }
    
    def process_post(self, post: Any) -> PreprocessedPost:
        """
        Process a single post through the full pipeline.
        
        Args:
            post: A post object with text, id, platform, created_at attributes
            
        Returns:
            PreprocessedPost with all extracted features
        """
        # Get text from post
        text = getattr(post, 'text', '') or getattr(post, 'caption', '')
        post_id = getattr(post, 'id', str(hash(text)))
        platform = getattr(post, 'platform', 'unknown')
        username = getattr(post, 'username', 'anonymous')
        created_at = getattr(post, 'created_at', datetime.now())
        
        # Convert emojis to text if enabled
        emoji_text = ''
        emoji_emotions = {}
        if self.convert_emojis:
            emoji_emotions = self.emoji_mapper.get_emoji_emotions(text)
            emoji_text = self.emoji_mapper.replace_emojis(text)
        
        # Process text
        processed = self.text_processor.process(text)
        
        # Update stats
        self.stats['posts_processed'] += 1
        self.stats['total_tokens'] += len(processed.tokens)
        self.stats['total_hashtags'] += len(processed.hashtags)
        self.stats['total_emojis'] += len(self.emoji_mapper.extract_emojis(text))
        
        return PreprocessedPost(
            post_id=post_id,
            original_text=text,
            cleaned_text=processed.cleaned,
            tokens=processed.tokens,
            lemmas=processed.lemmas,
            hashtags=processed.hashtags,
            mentions=processed.mentions,
            urls=processed.urls,
            emoji_text=emoji_text,
            emoji_emotions=emoji_emotions,
            platform=platform,
            username=username,
            created_at=created_at,
            metadata={
                'token_count': len(processed.tokens),
                'hashtag_count': len(processed.hashtags)
            }
        )
    
    def process_batch(self, posts: List[Any]) -> List[PreprocessedPost]:
        """
        Process multiple posts.
        
        Args:
            posts: List of post objects
            
        Returns:
            List of PreprocessedPost objects
        """
        return [self.process_post(post) for post in posts]
    
    def process_text(self, text: str, 
                     post_id: Optional[str] = None,
                     platform: str = 'unknown') -> PreprocessedPost:
        """
        Process raw text (without post object).
        
        Args:
            text: Raw text to process
            post_id: Optional post ID
            platform: Platform name
            
        Returns:
            PreprocessedPost with all extracted features
        """
        # Create a simple object with required attributes
        class SimplePost:
            pass
        
        post = SimplePost()
        post.text = text
        post.id = post_id or str(hash(text))
        post.platform = platform
        post.created_at = datetime.now()
        
        return self.process_post(post)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get pipeline statistics."""
        stats = self.stats.copy()
        if stats['posts_processed'] > 0:
            stats['avg_tokens_per_post'] = stats['total_tokens'] / stats['posts_processed']
            stats['avg_hashtags_per_post'] = stats['total_hashtags'] / stats['posts_processed']
        return stats
    
    def reset_stats(self) -> None:
        """Reset pipeline statistics."""
        self.stats = {
            'posts_processed': 0,
            'total_tokens': 0,
            'total_hashtags': 0,
            'total_emojis': 0
        }
