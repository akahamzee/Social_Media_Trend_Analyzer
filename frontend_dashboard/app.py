"""
Social Media Trend Analyzer Dashboard.

A professional, minimalistic dashboard for emotion and trend analysis.
Features:
- Real-time emotion analysis
- Multi-domain classification (fashion, food, meme, lifestyle)
- User profiling and recommendations
- Trend detection with spike alerts
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from data_collection import StreamManager
from preprocessing import PreprocessingPipeline
from emotion_engine import EmotionEnsemble
from trend_detection import HashtagTracker, TopicGraph, SpikeDetector, MultiDomainTracker
from database import Database, PostRepository, EmotionRepository, TrendRepository, AlertRepository
from classification import (
    FashionClassifier, FoodClassifier, MemeClassifier, 
    LifestyleClassifier, ExtendedEmotionClassifier,
    EntertainmentClassifier, SportsClassifier, PoliticsClassifier
)
from recommender import RecommendationEngine
from user_profiling import ProfileBuilder

# Professional Color Palette
COLORS = {
    'primary': '#6366F1',      # Indigo
    'secondary': '#8B5CF6',    # Purple
    'accent': '#EC4899',       # Pink
    'success': '#10B981',      # Emerald
    'warning': '#F59E0B',      # Amber
    'danger': '#EF4444',       # Red
    'dark': '#1F2937',         # Gray 800
    'light': '#F9FAFB',        # Gray 50
    'muted': '#6B7280',        # Gray 500
}

# Page config
st.set_page_config(
    page_title="Trend Analyzer",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional CSS
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global Styles */
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        caret-color: transparent; /* Hide text cursor by default */
    }
    
    /* Restore cursor for inputs */
    input, textarea, [contenteditable] {
        caret-color: auto;
    }
    
    /* Hide Streamlit branding but keep header for sidebar toggle */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Main Background */
    .stApp {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 50%, #0F172A 100%);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1E293B 0%, #0F172A 100%);
        border-right: 1px solid rgba(99, 102, 241, 0.2);
    }
    
    [data-testid="stSidebar"] .stMarkdown h1,
    [data-testid="stSidebar"] .stMarkdown h2,
    [data-testid="stSidebar"] .stMarkdown h3 {
        color: #F1F5F9;
    }
    
    /* Cards */
    .metric-card {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(139, 92, 246, 0.1) 100%);
        border: 1px solid rgba(99, 102, 241, 0.3);
        border-radius: 12px;
        padding: 20px;
        margin: 8px 0;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #F1F5F9;
        margin: 0;
    }
    
    .metric-label {
        font-size: 0.875rem;
        color: #94A3B8;
        margin: 4px 0 0 0;
        font-weight: 500;
    }
    
    /* Section Headers */
    .section-header {
        font-size: 1.25rem;
        font-weight: 600;
        color: #F1F5F9;
        margin: 24px 0 16px 0;
        padding-bottom: 8px;
        border-bottom: 2px solid rgba(99, 102, 241, 0.3);
    }
    
    /* Data Cards */
    .data-card {
        background: rgba(30, 41, 59, 0.8);
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 8px;
        padding: 16px;
        margin: 8px 0;
    }
    
    .data-card-title {
        font-weight: 600;
        color: #E2E8F0;
        margin-bottom: 8px;
    }
    
    .data-card-content {
        color: #94A3B8;
        font-size: 0.875rem;
    }
    
    /* Recommendation Cards */
    .rec-card {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.15) 0%, rgba(139, 92, 246, 0.15) 100%);
        border: 1px solid rgba(99, 102, 241, 0.4);
        border-radius: 10px;
        padding: 14px;
        margin: 6px 0;
        transition: all 0.2s ease;
    }
    
    .rec-card:hover {
        border-color: rgba(99, 102, 241, 0.7);
        transform: translateY(-2px);
    }
    
    .rec-title {
        font-weight: 600;
        color: #E2E8F0;
        font-size: 0.95rem;
    }
    
    .rec-score {
        color: #6366F1;
        font-weight: 600;
        font-size: 0.875rem;
    }
    
    .rec-reason {
        color: #94A3B8;
        font-size: 0.8rem;
        margin-top: 4px;
    }
    
    /* Alert Styles */
    .alert-low {
        background: rgba(16, 185, 129, 0.15);
        border-left: 3px solid #10B981;
        padding: 12px 16px;
        border-radius: 4px;
        margin: 8px 0;
    }
    
    .alert-medium {
        background: rgba(245, 158, 11, 0.15);
        border-left: 3px solid #F59E0B;
        padding: 12px 16px;
        border-radius: 4px;
        margin: 8px 0;
    }
    
    .alert-high {
        background: rgba(239, 68, 68, 0.15);
        border-left: 3px solid #EF4444;
        padding: 12px 16px;
        border-radius: 4px;
        margin: 8px 0;
    }
    
    .alert-critical {
        background: rgba(239, 68, 68, 0.25);
        border-left: 3px solid #DC2626;
        padding: 12px 16px;
        border-radius: 4px;
        margin: 8px 0;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 12px 24px;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: transparent;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: rgba(30, 41, 59, 0.6);
        border-radius: 8px;
        padding: 12px 24px;
        color: #94A3B8;
        border: 1px solid transparent;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        color: #E2E8F0;
        background: rgba(99, 102, 241, 0.1);
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.2) 0%, rgba(139, 92, 246, 0.2) 100%);
        color: #F1F5F9;
        border: 1px solid rgba(99, 102, 241, 0.5);
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        color: #F1F5F9;
    }
    
    [data-testid="stMetricLabel"] {
        color: #94A3B8;
    }
    
    /* Tables */
    .stDataFrame {
        background: rgba(30, 41, 59, 0.5);
        border-radius: 8px;
    }
    
    /* Progress bars */
    .stProgress > div > div {
        background: linear-gradient(90deg, #6366F1 0%, #8B5CF6 100%);
    }
</style>
""", unsafe_allow_html=True)


# Initialize session state
if 'analyzer_initialized' not in st.session_state:
    st.session_state.analyzer_initialized = False
    st.session_state.posts_data = []
    st.session_state.emotions_history = []
    st.session_state.alerts = []
    st.session_state.trending = []
    st.session_state.network_data = {'nodes': [], 'edges': []}
    st.session_state.domain_trends = {
        'fashion': [], 'food': [], 'meme': [], 'lifestyle': [],
        'entertainment': [], 'sports': [], 'politics': []
    }
    st.session_state.recommendations = {}
    st.session_state.user_profile = None
    st.session_state.all_user_recommendations = {}
    st.session_state.all_user_profiles = {}



def reload_backend_modules():
    """Force reload of backend modules to pick up code changes."""
    st.warning("⚠️ CRITICAL UPDATE: Forcing backend module reload...")
    
    import importlib
    import sys
    
    # Reload modules
    # ... (implementation skipped for brevity in this snippet)

def reset_analysis():
    """Reset all analysis data."""
    st.session_state.posts_data = []
    st.session_state.emotions_history = []
    st.session_state.alerts = []
    st.session_state.trending = []
    st.session_state.network_data = {'nodes': [], 'edges': []}
    st.session_state.domain_trends = {
        'fashion': [], 'food': [], 'meme': [], 'lifestyle': [],
        'entertainment': [], 'sports': [], 'politics': []
    }
    st.session_state.recommendations = {}
    st.session_state.hashtag_tracker.clear() # Clear specific tracker
    st.toast("Analysis cache cleared!", icon="🧹")


# ... existing main() ...

    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Add Reset Button
        if st.button("🧹 Clear Analysis Cache", use_container_width=True):
            reset_analysis()
            st.rerun()

        st.markdown("---")
        # ... existing sidebar code ...
    
    # Helper to reload by partial name if exact name varies
    def safe_reload(partial_name):
        for name, module in list(sys.modules.items()):
            if partial_name in name and module:
                try:
                    importlib.reload(module)
                except Exception as e:
                    print(f"Failed to reload {name}: {e}")

    # Reload critical modules
    safe_reload('multi_domain_tracker')
    safe_reload('twitter_api')
    safe_reload('entertainment_classifier')
    safe_reload('sports_classifier')
    safe_reload('politics_classifier')
    
    # Re-import classes from the reloaded modules to get new definitions
    # These imports are local to this function scope so they don't break global scope
    from trend_detection import MultiDomainTracker
    from data_collection import StreamManager
    from classification import (
        FashionClassifier, FoodClassifier, MemeClassifier, 
        LifestyleClassifier, EntertainmentClassifier, 
        SportsClassifier, PoliticsClassifier
    )

    # Force full re-initialization of all components to pick up code changes
    st.session_state.stream_manager = StreamManager()
    st.session_state.domain_tracker = MultiDomainTracker()
    st.session_state.fashion_classifier = FashionClassifier()
    st.session_state.food_classifier = FoodClassifier()
    st.session_state.meme_classifier = MemeClassifier()
    st.session_state.lifestyle_classifier = LifestyleClassifier()
    st.session_state.entertainment_classifier = EntertainmentClassifier()
    st.session_state.sports_classifier = SportsClassifier()
    st.session_state.politics_classifier = PoliticsClassifier()
    
    st.success("Backend modules reloaded. Please click 'Analyze Posts' now.")


def init_components():
    """Initialize analysis components."""
    if not st.session_state.analyzer_initialized:
        st.session_state.stream_manager = StreamManager()
        st.session_state.preprocessor = PreprocessingPipeline()
        st.session_state.classifier = EmotionEnsemble()
        st.session_state.hashtag_tracker = HashtagTracker()
        st.session_state.topic_graph = TopicGraph()
        st.session_state.spike_detector = SpikeDetector(window_minutes=30, z_threshold=1.8)
        st.session_state.domain_tracker = MultiDomainTracker()
        st.session_state.fashion_classifier = FashionClassifier()
        st.session_state.food_classifier = FoodClassifier()
        st.session_state.meme_classifier = MemeClassifier()
        st.session_state.lifestyle_classifier = LifestyleClassifier()
        st.session_state.entertainment_classifier = EntertainmentClassifier()
        st.session_state.sports_classifier = SportsClassifier()
        st.session_state.politics_classifier = PoliticsClassifier()
        st.session_state.extended_emotion_classifier = ExtendedEmotionClassifier()
        st.session_state.profile_builder = ProfileBuilder()
        st.session_state.recommendation_engine = RecommendationEngine()
        st.session_state.analyzer_initialized = True
    
    # Self-healing: Ensure domain tracker has new domains (fix for hot-reload state issues)
    if st.session_state.analyzer_initialized and hasattr(st.session_state, 'domain_tracker'):
        tracker = st.session_state.domain_tracker
        if 'sports' not in tracker.domain_counters:
            reload_backend_modules()
        st.session_state.extended_emotion_classifier = ExtendedEmotionClassifier()
        st.session_state.profile_builder = ProfileBuilder()
        st.session_state.recommendation_engine = RecommendationEngine()
        st.session_state.analyzer_initialized = True


def fetch_and_analyze(count: int = 15):
    """Fetch new posts and analyze them."""
    init_components()
    
    posts = st.session_state.stream_manager.fetch_batch(count_per_platform=count // 4)
    results = []
    
    for post in posts:
        preprocessed = st.session_state.preprocessor.process_post(post)
        prediction = st.session_state.classifier.predict(
            preprocessed.original_text,
            preprocessed.tokens
        )
        
        for hashtag in preprocessed.hashtags:
            st.session_state.hashtag_tracker.track(hashtag, preprocessed.platform)
        
        if len(preprocessed.hashtags) > 1:
            st.session_state.topic_graph.add_hashtag_co_occurrence(preprocessed.hashtags)
        
        alerts = st.session_state.spike_detector.add_post_emotions(prediction.emotions)
        st.session_state.alerts.extend([a.to_dict() for a in alerts])
        
        text = preprocessed.original_text
        # Use actual username for per-user recommendations
        username = preprocessed.username or 'anonymous'
        
        fashion_result = st.session_state.fashion_classifier.classify(text)
        food_result = st.session_state.food_classifier.classify(text)
        meme_result = st.session_state.meme_classifier.classify(text)
        lifestyle_result = st.session_state.lifestyle_classifier.classify(text)
        entertainment_result = st.session_state.entertainment_classifier.classify(text)
        sports_result = st.session_state.sports_classifier.classify(text)
        politics_result = st.session_state.politics_classifier.classify(text)
        extended_emotion = st.session_state.extended_emotion_classifier.classify(text)
        
        if fashion_result['dominant_category']:
            st.session_state.domain_tracker.track('fashion', fashion_result['dominant_category'])
            st.session_state.recommendation_engine.record_interaction(
                username, 'fashion', fashion_result['dominant_category'])
        if food_result['dominant_category']:
            st.session_state.domain_tracker.track('food', food_result['dominant_category'])
            st.session_state.recommendation_engine.record_interaction(
                username, 'food', food_result['dominant_category'])
        if meme_result['dominant_category']:
            st.session_state.domain_tracker.track('meme', meme_result['dominant_category'])
            st.session_state.recommendation_engine.record_interaction(
                username, 'meme', meme_result['dominant_category'])
        if lifestyle_result['dominant_category']:
            st.session_state.domain_tracker.track('lifestyle', lifestyle_result['dominant_category'])
            st.session_state.recommendation_engine.record_interaction(
                username, 'lifestyle', lifestyle_result['dominant_category'])
        if entertainment_result['dominant_category']:
            st.session_state.domain_tracker.track('entertainment', entertainment_result['dominant_category'])
            st.session_state.recommendation_engine.record_interaction(
                username, 'entertainment', entertainment_result['dominant_category'])
        if sports_result['dominant_category']:
            st.session_state.domain_tracker.track('sports', sports_result['dominant_category'])
            st.session_state.recommendation_engine.record_interaction(
                username, 'sports', sports_result['dominant_category'])
        if politics_result['dominant_category']:
            st.session_state.domain_tracker.track('politics', politics_result['dominant_category'])
            st.session_state.recommendation_engine.record_interaction(
                username, 'politics', politics_result['dominant_category'])
        
        if extended_emotion.get('dominant_emotion'):
            st.session_state.recommendation_engine.record_interaction(
                username, 'emotion', extended_emotion['dominant_emotion'])
        
        st.session_state.recommendation_engine.record_interaction(
            username, 'emotion', prediction.dominant_emotion.lower() if prediction.dominant_emotion else 'neutral')
        
        st.session_state.profile_builder.update_profile(username, text)
        
        result = {
            'post_id': preprocessed.post_id,
            'text': preprocessed.original_text,
            'platform': preprocessed.platform,
            'username': preprocessed.username, 
            'created_at': preprocessed.created_at,
            'emotions': prediction.emotions,
            'dominant_emotion': prediction.dominant_emotion,
            'confidence': prediction.confidence,
            'hashtags': preprocessed.hashtags,
            'engagement': getattr(post, 'engagement', {}),
            'fashion': fashion_result.get('dominant_category'),
            'food': food_result.get('dominant_category'),
            'meme': meme_result.get('dominant_category'),
            'lifestyle': lifestyle_result.get('dominant_category'),
            'entertainment': entertainment_result.get('dominant_category'),
            'sports': sports_result.get('dominant_category'),
            'politics': politics_result.get('dominant_category'),
            'extended_emotion': extended_emotion.get('dominant_emotion')
        }
        results.append(result)
        
        st.session_state.emotions_history.append({
            'timestamp': datetime.now(),
            **prediction.emotions
        })
    
    st.session_state.posts_data.extend(results)
    st.session_state.trending = [
        t.to_dict() for t in st.session_state.hashtag_tracker.get_trending(10)
    ]
    st.session_state.network_data = st.session_state.topic_graph.get_network_data()
    st.session_state.domain_trends = st.session_state.domain_tracker.get_all_trending(5)
    
    # Build recommendations for all unique users
    all_users = set(p['username'] for p in st.session_state.posts_data if p.get('username'))
    st.session_state.all_user_recommendations = {
        user: st.session_state.recommendation_engine.export_recommendations(user, 5)
        for user in all_users
    }
    st.session_state.all_user_profiles = {
        user: st.session_state.profile_builder.get_profile_summary(user)
        for user in all_users
    }
    # Keep legacy for backward compat
    st.session_state.recommendations = {}
    st.session_state.user_profile = None
    
    return results


def create_emotion_chart():
    """Create emotion distribution chart."""
    if not st.session_state.posts_data:
        return None
    
    emotion_totals = {'joy': 0, 'anger': 0, 'sadness': 0, 'fear': 0, 'disgust': 0, 'surprise': 0}
    for post in st.session_state.posts_data:
        for emotion, score in post['emotions'].items():
            if emotion in emotion_totals:
                emotion_totals[emotion] += score
    
    fig = go.Figure(data=[go.Pie(
        labels=list(emotion_totals.keys()),
        values=list(emotion_totals.values()),
        hole=0.5,
        marker_colors=['#10B981', '#EF4444', '#6366F1', '#F59E0B', '#8B5CF6', '#EC4899']
    )])
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#E2E8F0'),
        showlegend=True,
        legend=dict(orientation='h', yanchor='bottom', y=-0.2),
        margin=dict(t=20, b=20, l=20, r=20),
        height=300
    )
    
    return fig


def create_domain_chart():
    """Create domain distribution chart."""
    if not st.session_state.posts_data:
        return None
        
    domain_counts = {
        'fashion': 0, 'food': 0, 'meme': 0, 'lifestyle': 0,
        'entertainment': 0, 'sports': 0, 'politics': 0
    }
    for post in st.session_state.posts_data:
        if post.get('fashion'): domain_counts['fashion'] += 1
        if post.get('food'): domain_counts['food'] += 1
        if post.get('meme'): domain_counts['meme'] += 1
        if post.get('lifestyle'): domain_counts['lifestyle'] += 1
        if post.get('entertainment'): domain_counts['entertainment'] += 1
        if post.get('sports'): domain_counts['sports'] += 1
        if post.get('politics'): domain_counts['politics'] += 1
        if post.get('lifestyle'): domain_counts['lifestyle'] += 1
        if post.get('entertainment'): domain_counts['entertainment'] += 1
        if post.get('sports'): domain_counts['sports'] += 1
        if post.get('politics'): domain_counts['politics'] += 1
    
    # Filter out zero counts
    labels = [k.title() for k, v in domain_counts.items() if v > 0]
    values = [v for v in domain_counts.values() if v > 0]
    
    if not labels:
        return None

    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.5,
        marker_colors=[
            '#F472B6', '#FBBF24', '#A78BFA', '#34D399', 
            '#F87171', '#60A5FA', '#9CA3AF'
        ] # Pink, Amber, Purple, Emerald, Red, Blue, Gray
    )])
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#E2E8F0'),
        showlegend=True,
        legend=dict(orientation='h', yanchor='bottom', y=-0.2),
        margin=dict(t=20, b=20, l=20, r=20),
        height=300
    )
    
    return fig


def create_trending_chart():
    """Create trending topics chart."""
    if not st.session_state.trending:
        return None
    
    trending = st.session_state.trending[:10]
    
    fig = go.Figure(data=[go.Bar(
        x=[t['count'] for t in trending],
        y=[t['hashtag'] for t in trending],
        orientation='h',
        marker_color='#6366F1',
        marker=dict(
            line=dict(color='#8B5CF6', width=1)
        )
    )])
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#E2E8F0'),
        xaxis=dict(showgrid=True, gridcolor='rgba(148, 163, 184, 0.1)'),
        yaxis=dict(showgrid=False),
        margin=dict(t=20, b=40, l=20, r=20),
        height=350,
        bargap=0.3
    )
    
    return fig


def create_network_graph():
    """
    Create an enhanced force-directed topic network graph.
    
    Features:
    - Color-coded nodes by hashtag category/domain
    - Node sizes proportional to connection degree (importance)
    - Curved edges with weight-based styling
    - Force-directed layout with community clustering
    - Professional aesthetics with smooth visuals
    """
    if not st.session_state.network_data['nodes']:
        return None
    
    nodes_data = st.session_state.network_data['nodes']
    edges_data = st.session_state.network_data['edges']
    
    if len(nodes_data) == 0:
        return None
    
    import math
    import random
    
    # ═══════════════════════════════════════════════════════════════════════════
    # 1. COLOR PALETTE - Distinct colors for different hashtag categories
    # ═══════════════════════════════════════════════════════════════════════════
    CATEGORY_COLORS = {
        # Fashion/Style related
        'fashion': '#F472B6',     # Pink
        'style': '#F472B6',
        'ootd': '#F472B6',
        'clothing': '#F472B6',
        
        # Food related
        'food': '#FBBF24',        # Amber
        'foodie': '#FBBF24',
        'cooking': '#FBBF24',
        'recipe': '#FBBF24',
        
        # Entertainment
        'entertainment': '#60A5FA',  # Blue
        'movie': '#60A5FA',
        'music': '#60A5FA',
        'netflix': '#60A5FA',
        'gaming': '#60A5FA',
        
        # Sports
        'sports': '#34D399',      # Emerald
        'fitness': '#34D399',
        'gym': '#34D399',
        'football': '#34D399',
        'basketball': '#34D399',
        
        # Lifestyle
        'lifestyle': '#A78BFA',   # Purple
        'travel': '#A78BFA',
        'health': '#A78BFA',
        'wellness': '#A78BFA',
        
        # Politics/News
        'politics': '#9CA3AF',    # Gray
        'news': '#9CA3AF',
        'vote': '#9CA3AF',
        
        # Meme/Humor
        'meme': '#FB923C',        # Orange
        'funny': '#FB923C',
        'humor': '#FB923C',
        'lol': '#FB923C',
        
        # Emotions
        'happy': '#10B981',       # Green
        'blessed': '#10B981',
        'love': '#EC4899',        # Pink accent
        'sad': '#6366F1',         # Indigo
        'angry': '#EF4444',       # Red
    }
    
    DEFAULT_COLOR = '#6366F1'  # Indigo default
    
    # Cluster color palettes for visual grouping
    CLUSTER_PALETTES = [
        ['#6366F1', '#818CF8', '#A5B4FC', '#C7D2FE'],  # Indigo shades
        ['#8B5CF6', '#A78BFA', '#C4B5FD', '#DDD6FE'],  # Purple shades  
        ['#EC4899', '#F472B6', '#F9A8D4', '#FBCFE8'],  # Pink shades
        ['#10B981', '#34D399', '#6EE7B7', '#A7F3D0'],  # Emerald shades
        ['#F59E0B', '#FBBF24', '#FCD34D', '#FDE68A'],  # Amber shades
        ['#3B82F6', '#60A5FA', '#93C5FD', '#BFDBFE'],  # Blue shades
        ['#EF4444', '#F87171', '#FCA5A5', '#FECACA'],  # Red shades
    ]
    
    def get_node_color(node_id: str) -> str:
        """Determine node color based on hashtag content."""
        node_lower = node_id.lower().replace('#', '')
        
        # Check for exact or partial matches
        for keyword, color in CATEGORY_COLORS.items():
            if keyword in node_lower:
                return color
        
        return DEFAULT_COLOR
    
    # ═══════════════════════════════════════════════════════════════════════════
    # 2. EXTRACT NODE DATA - Build node info with degrees
    # ═══════════════════════════════════════════════════════════════════════════
    node_info = {}
    for n in nodes_data:
        if isinstance(n, dict):
            node_id = n['id']
            degree = n.get('degree', 1)
        else:
            node_id = n
            degree = 1
        node_info[node_id] = {'degree': degree, 'color': get_node_color(node_id)}
    
    nodes = list(node_info.keys())
    
    # Build adjacency for force calculation
    adjacency = {n: [] for n in nodes}
    edge_weights = {}
    max_weight = 1
    
    for edge in edges_data:
        if isinstance(edge, dict):
            source, target = edge['source'], edge['target']
            weight = edge.get('weight', 1)
        else:
            source, target, weight = edge[0], edge[1], edge[2] if len(edge) > 2 else 1
        
        if source in adjacency and target in adjacency:
            adjacency[source].append(target)
            adjacency[target].append(source)
            edge_weights[(source, target)] = weight
            edge_weights[(target, source)] = weight
            max_weight = max(max_weight, weight)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # 3. FORCE-DIRECTED LAYOUT - Physics-based positioning
    # ═══════════════════════════════════════════════════════════════════════════
    random.seed(42)
    
    # Initialize positions randomly
    positions = {}
    for node in nodes:
        angle = random.uniform(0, 2 * math.pi)
        radius = random.uniform(0.3, 1.0)
        positions[node] = [radius * math.cos(angle), radius * math.sin(angle)]
    
    # Force-directed simulation parameters
    ITERATIONS = 100
    REPULSION = 0.5       # Node repulsion strength
    ATTRACTION = 0.05     # Edge attraction strength
    DAMPING = 0.85        # Velocity dampening
    MIN_DIST = 0.15       # Minimum distance between nodes
    
    velocities = {node: [0.0, 0.0] for node in nodes}
    
    for iteration in range(ITERATIONS):
        forces = {node: [0.0, 0.0] for node in nodes}
        
        # Repulsion between all nodes (Coulomb's law)
        for i, n1 in enumerate(nodes):
            for n2 in nodes[i+1:]:
                dx = positions[n1][0] - positions[n2][0]
                dy = positions[n1][1] - positions[n2][1]
                dist = math.sqrt(dx*dx + dy*dy) + 0.01
                
                if dist < MIN_DIST:
                    dist = MIN_DIST
                
                # Repulsion force (inverse square)
                force = REPULSION / (dist * dist)
                fx = (dx / dist) * force
                fy = (dy / dist) * force
                
                forces[n1][0] += fx
                forces[n1][1] += fy
                forces[n2][0] -= fx
                forces[n2][1] -= fy
        
        # Attraction along edges (Hooke's law)
        for edge in edges_data:
            if isinstance(edge, dict):
                source, target = edge['source'], edge['target']
                weight = edge.get('weight', 1)
            else:
                source, target = edge[0], edge[1]
                weight = edge[2] if len(edge) > 2 else 1
            
            if source in positions and target in positions:
                dx = positions[target][0] - positions[source][0]
                dy = positions[target][1] - positions[source][1]
                dist = math.sqrt(dx*dx + dy*dy) + 0.01
                
                # Attraction force (linear spring) - stronger for heavier edges
                force = ATTRACTION * dist * (1 + weight / max_weight)
                fx = (dx / dist) * force
                fy = (dy / dist) * force
                
                forces[source][0] += fx
                forces[source][1] += fy
                forces[target][0] -= fx
                forces[target][1] -= fy
        
        # Center gravity (keep graph centered)
        for node in nodes:
            forces[node][0] -= positions[node][0] * 0.01
            forces[node][1] -= positions[node][1] * 0.01
        
        # Update velocities and positions
        max_displacement = 0
        for node in nodes:
            velocities[node][0] = (velocities[node][0] + forces[node][0]) * DAMPING
            velocities[node][1] = (velocities[node][1] + forces[node][1]) * DAMPING
            
            # Limit max velocity
            vel_mag = math.sqrt(velocities[node][0]**2 + velocities[node][1]**2)
            if vel_mag > 0.1:
                velocities[node][0] *= 0.1 / vel_mag
                velocities[node][1] *= 0.1 / vel_mag
            
            positions[node][0] += velocities[node][0]
            positions[node][1] += velocities[node][1]
            
            max_displacement = max(max_displacement, vel_mag)
        
        # Early convergence check
        if max_displacement < 0.001:
            break
    
    # ═══════════════════════════════════════════════════════════════════════════
    # 4. CALCULATE NODE SIZES - Proportional to degree/importance
    # ═══════════════════════════════════════════════════════════════════════════
    max_degree = max(node_info[n]['degree'] for n in nodes) if nodes else 1
    min_size = 15
    max_size = 50
    
    node_sizes = []
    for node in nodes:
        degree = node_info[node]['degree']
        # Scale size logarithmically for better visual distribution
        normalized = math.log(degree + 1) / math.log(max_degree + 1) if max_degree > 0 else 0.5
        size = min_size + normalized * (max_size - min_size)
        node_sizes.append(size)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # 5. CREATE PLOTLY FIGURE
    # ═══════════════════════════════════════════════════════════════════════════
    fig = go.Figure()
    
    # --- Draw Edges (curved bezier lines) ---
    for edge in edges_data:
        if isinstance(edge, dict):
            source, target = edge['source'], edge['target']
            weight = edge.get('weight', 1)
        else:
            source, target = edge[0], edge[1]
            weight = edge[2] if len(edge) > 2 else 1
        
        if source not in positions or target not in positions:
            continue
        
        x0, y0 = positions[source]
        x1, y1 = positions[target]
        
        # Calculate bezier control point for curved edge
        mid_x = (x0 + x1) / 2
        mid_y = (y0 + y1) / 2
        
        # Perpendicular offset for curve
        dx, dy = x1 - x0, y1 - y0
        length = math.sqrt(dx*dx + dy*dy) + 0.01
        curve_offset = min(0.1, length * 0.2)
        
        # Control point perpendicular to line
        ctrl_x = mid_x - (dy / length) * curve_offset
        ctrl_y = mid_y + (dx / length) * curve_offset
        
        # Generate bezier curve points
        curve_x, curve_y = [], []
        for t in [i/20 for i in range(21)]:
            # Quadratic bezier
            bx = (1-t)**2 * x0 + 2*(1-t)*t * ctrl_x + t**2 * x1
            by = (1-t)**2 * y0 + 2*(1-t)*t * ctrl_y + t**2 * y1
            curve_x.append(bx)
            curve_y.append(by)
        
        # Edge opacity based on weight
        opacity = 0.2 + 0.6 * (weight / max_weight)
        
        # Edge color - blend source and target colors
        source_color = node_info[source]['color']
        edge_color = source_color.replace('#', '')
        
        fig.add_trace(go.Scatter(
            x=curve_x, y=curve_y, 
            mode='lines',
            line=dict(
                width=1 + weight / max_weight * 2,
                color=f'rgba({int(edge_color[0:2], 16)}, {int(edge_color[2:4], 16)}, {int(edge_color[4:6], 16)}, {opacity})'
            ),
            hoverinfo='skip',
            showlegend=False
        ))
    
    # --- Draw Nodes ---
    node_x = [positions[n][0] for n in nodes]
    node_y = [positions[n][1] for n in nodes]
    node_colors = [node_info[n]['color'] for n in nodes]
    
    # Create hover text
    hover_texts = []
    for node in nodes:
        degree = node_info[node]['degree']
        connections = len(adjacency[node])
        hover_texts.append(f"<b>{node}</b><br>Connections: {connections}<br>Degree: {degree}")
    
    fig.add_trace(go.Scatter(
        x=node_x, y=node_y,
        mode='markers',
        marker=dict(
            size=node_sizes,
            color=node_colors,
            line=dict(
                width=2,
                color='rgba(255, 255, 255, 0.3)'
            ),
            opacity=0.9
        ),
        text=hover_texts,
        hoverinfo='text',
        showlegend=False
    ))
    
    # --- Draw Labels (positioned to avoid overlap) ---
    label_x, label_y, label_texts = [], [], []
    for i, node in enumerate(nodes):
        # Offset label based on node size
        offset = node_sizes[i] / 100 + 0.05
        
        # Find best label position (away from most neighbors)
        best_angle = 0
        if adjacency[node]:
            # Calculate average neighbor direction
            avg_x, avg_y = 0, 0
            for neighbor in adjacency[node]:
                if neighbor in positions:
                    avg_x += positions[neighbor][0] - positions[node][0]
                    avg_y += positions[neighbor][1] - positions[node][1]
            
            # Place label opposite to average neighbor direction
            if avg_x != 0 or avg_y != 0:
                best_angle = math.atan2(-avg_y, -avg_x)
        
        label_x.append(positions[node][0] + offset * math.cos(best_angle))
        label_y.append(positions[node][1] + offset * math.sin(best_angle))
        
        # Clean label (remove # and truncate long labels)
        clean_label = node.replace('#', '')
        if len(clean_label) > 15:
            clean_label = clean_label[:12] + '...'
        label_texts.append(clean_label)
    
    fig.add_trace(go.Scatter(
        x=label_x, y=label_y,
        mode='text',
        text=label_texts,
        textfont=dict(
            size=10,
            color='#E2E8F0',
            family='Inter, sans-serif'
        ),
        hoverinfo='skip',
        showlegend=False
    ))
    
    # ═══════════════════════════════════════════════════════════════════════════
    # 6. LAYOUT STYLING
    # ═══════════════════════════════════════════════════════════════════════════
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(15, 23, 42, 0.3)',  # Subtle dark background
        showlegend=False,
        xaxis=dict(
            showgrid=False, 
            zeroline=False, 
            visible=False,
            range=[min(node_x) - 0.3, max(node_x) + 0.3] if node_x else [-1, 1]
        ),
        yaxis=dict(
            showgrid=False, 
            zeroline=False, 
            visible=False,
            scaleanchor='x',
            scaleratio=1,
            range=[min(node_y) - 0.3, max(node_y) + 0.3] if node_y else [-1, 1]
        ),
        margin=dict(t=20, b=20, l=20, r=20),
        height=550,
        hovermode='closest'
    )
    
    return fig


def render_alert_card(alert):
    """Render a single alert card with styling."""
    severity = alert.get('severity', 'low')
    emotion = alert.get('emotion', 'Unknown').capitalize()
    value = alert.get('value', 0.0)
    causes = alert.get('possible_causes', [])
    explanation = alert.get('explanation', alert.get('description', ''))
    
    icon = {
        'critical': "🚨",
        'high': "⚠️",
        'medium': "📢",
        'low': "ℹ️"
    }.get(severity, "ℹ️")

    # Define styles based on severity (Border, Background)
    styles = {
        'critical': {'border': '#EF4444', 'bg': 'rgba(239, 68, 68, 0.15)'},   # Red
        'high':     {'border': '#F59E0B', 'bg': 'rgba(245, 158, 11, 0.15)'},  # Amber/Yellow
        'medium':   {'border': '#FACC15', 'bg': 'rgba(250, 204, 21, 0.15)'},  # Yellow
        'low':      {'border': '#10B981', 'bg': 'rgba(16, 185, 129, 0.12)'}   # Green
    }
    
    style = styles.get(severity, styles['low'])

    # Prepare causes HTML (Flattened to avoid Markdown code block interpretation)
    causes_html = ""
    if causes:
        causes_str = "".join([f"<li style='margin-bottom: 4px;'>{c}</li>" for c in causes])
        causes_html = (
            f"<div style='margin-top: 12px; font-size: 0.95rem; color: #E2E8F0;'>"
            f"<strong style='color: #F8FAFC;'>Possible Causes:</strong>"
            f"<ul style='margin-top: 6px; padding-left: 20px; color: #CBD5E1;'>"
            f"{causes_str}"
            f"</ul>"
            f"</div>"
        )
    else:
        causes_html = "<div style='margin-top: 10px; color: #94A3B8; font-style: italic;'>No specific causes identified.</div>"

    # Render Card (Flattened to avoid Markdown code block interpretation)
    st.markdown(
        f"<div style='padding: 16px; border-left: 4px solid {style['border']}; background: {style['bg']}; border-radius: 8px; margin-bottom: 8px;'>"
        f"<h3 style='margin: 0; color: #F1F5F9; font-size: 1.25rem; display: flex; align-items: center; gap: 8px;'>"
        f"<span>{icon}</span> Surge in {emotion}"
        f"<span style='font-size: 0.9rem; color: #CBD5E1; font-weight: normal; margin-left: auto;'>"
        f"Intensity: {value:.2f}"
        f"</span>"
        f"</h3>"
        f"{causes_html}"
        f"</div>",
        unsafe_allow_html=True
    )
    
    # Context Expander
    with st.expander("Mathematical Context & Details"):
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Z-Score", f"{alert.get('z_score', 0):.2f}")
            st.metric("Current Value", f"{alert.get('value', 0):.3f}")
        with col2:
            st.metric("Baseline (Mean)", f"{alert.get('baseline', 0):.3f}")
            st.metric("Severity", severity.upper())
        
        st.markdown("---")
        st.markdown("**Full Explanation:**")
        st.info(explanation)
        
        st.markdown(f"*Detected at: {alert.get('timestamp')}*")
    
    st.divider()


def main():
    """Main dashboard application."""
    
    # Sidebar
    with st.sidebar:
        # Title moved to main area
        
        st.markdown("#### Controls")
        
        fetch_count = st.slider("Posts to Analyze", 10, 500, 125, 5)
        
        if st.button("Analyze Posts", use_container_width=True):
            with st.spinner("Analyzing..."):
                results = fetch_and_analyze(fetch_count)
                st.success(f"Analyzed {len(results)} posts")
        
        st.markdown("---")
        
        st.markdown("#### Statistics")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Posts", len(st.session_state.posts_data))
        with col2:
            st.metric("Alerts", len(st.session_state.alerts))
        
        
        st.metric("Trends", len(st.session_state.trending))
        st.metric("Network Nodes", len(st.session_state.network_data.get('nodes', [])))

        with st.expander("Debug Stats"):
            if hasattr(st.session_state, 'domain_tracker'):
                tracker = st.session_state.domain_tracker
                for domain in tracker.DOMAINS:
                    count = 0
                    if domain in tracker.domain_counters:
                        count = sum(tracker.domain_counters[domain].get_count(cat) for cat in tracker.domain_counters[domain])
                    st.write(f"**{domain.title()}**: {count}")
                st.write(f"Has 'sports' key: {'sports' in tracker.domain_counters}")
    
    # Main content
    st.markdown("""
    <div>
        <h1 style="color: #6366F1; margin-bottom: 0;">Trend Analyzer</h1>
        <p style="color: #94A3B8; font-size: 1.1rem; margin-top: 0; margin-bottom: 24px;">Social Media Intelligence Platform</p>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
        "Overview", "Trends", "Network", "Posts", "Alerts", "Analytics", "Recommendations", "Users"
    ])
    
    with tab1:
        st.markdown('<h2 class="section-header">Dashboard Overview</h2>', unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(f'''
            <div class="metric-card">
                <p class="metric-value">{len(st.session_state.posts_data)}</p>
                <p class="metric-label">Total Posts</p>
            </div>
            ''', unsafe_allow_html=True)
        with col2:
            st.markdown(f'''
            <div class="metric-card">
                <p class="metric-value">{len(st.session_state.trending)}</p>
                <p class="metric-label">Trending Topics</p>
            </div>
            ''', unsafe_allow_html=True)
        with col3:
            st.markdown(f'''
            <div class="metric-card">
                <p class="metric-value">{len(st.session_state.alerts)}</p>
                <p class="metric-label">Active Alerts</p>
            </div>
            ''', unsafe_allow_html=True)
        with col4:
            platforms = len(set(p['platform'] for p in st.session_state.posts_data)) if st.session_state.posts_data else 0
            st.markdown(f'''
            <div class="metric-card">
                <p class="metric-value">{platforms}</p>
                <p class="metric-label">Platforms</p>
            </div>
            ''', unsafe_allow_html=True)
        
        # Charts Row
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<h3 class="section-header">Emotion Distribution</h3>', unsafe_allow_html=True)
            emotion_chart = create_emotion_chart()
            if emotion_chart:
                st.plotly_chart(emotion_chart, use_container_width=True)
            else:
                st.info("Click 'Analyze Posts' to load data")
        
        with col2:
            st.markdown('<h3 class="section-header">Topic Distribution</h3>', unsafe_allow_html=True)
            domain_chart = create_domain_chart()
            if domain_chart:
                st.plotly_chart(domain_chart, use_container_width=True)
            else:
                st.info("No topic data available")
        
        # Recent Alerts Section
        st.markdown('<h3 class="section-header">Recent Alerts</h3>', unsafe_allow_html=True)
        
        # Slider for time filtering
        time_window = st.slider("Alert History (Minutes)", min_value=15, max_value=240, value=60, step=15)
        
        if st.session_state.alerts:
            # Filter by time
            now = datetime.now()
            filtered_alerts = []
            for alert in st.session_state.alerts:
                # Parse timestamp if string
                ts = alert['timestamp']
                if isinstance(ts, str):
                    ts = datetime.fromisoformat(ts)
                
                # Check timeframe
                if (now - ts).total_seconds() / 60 <= time_window:
                    filtered_alerts.append(alert)
            
            if filtered_alerts:
                # Sort: Criticality (High->Low) then Time (New->Old)
                severity_map = {'critical': 3, 'high': 2, 'medium': 1, 'low': 0}
                
                filtered_alerts.sort(
                    key=lambda x: (severity_map.get(x['severity'], 0), x['timestamp']), 
                    reverse=True
                )
                
                # Show top 3
                for alert in filtered_alerts[:3]:
                    render_alert_card(alert)
            else:
                st.info(f"No alerts in the last {time_window} minutes.")
        else:
            st.info("No alerts generated yet.")
    
    with tab2:
        st.markdown('<h2 class="section-header">Trending Topics</h2>', unsafe_allow_html=True)
        
        chart = create_trending_chart()
        if chart:
            st.plotly_chart(chart, use_container_width=True)
        else:
            st.info("No trending data available")
        
        # Domain Trends
        domain_trends = st.session_state.domain_trends
        all_domains = ['fashion', 'food', 'meme', 'lifestyle', 'entertainment', 'sports', 'politics']
        if domain_trends and any(domain_trends.get(d) for d in all_domains):
            st.markdown('<h3 class="section-header">Domain Trends</h3>', unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            
            with col1:
                for domain in ['fashion', 'food', 'sports']:
                    trends = domain_trends.get(domain, [])
                    if trends:
                        data = [{'category': t.category.replace('_', ' ').title(), 'count': t.count} for t in trends[:5]]
                        if data:
                            fig = px.bar(data, x='count', y='category', orientation='h',
                                        title=f'{domain.title()} Trends')
                            fig.update_layout(
                                paper_bgcolor='rgba(0,0,0,0)',
                                plot_bgcolor='rgba(0,0,0,0)',
                                font=dict(color='#E2E8F0'),
                                height=200, showlegend=False, margin=dict(t=30, b=20, l=20, r=20)
                            )
                            fig.update_traces(marker_color='#6366F1')
                            st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                for domain in ['meme', 'lifestyle', 'entertainment', 'politics']:
                    trends = domain_trends.get(domain, [])
                    if trends:
                        data = [{'category': t.category.replace('_', ' ').title(), 'count': t.count} for t in trends[:5]]
                        if data:
                            fig = px.bar(data, x='count', y='category', orientation='h',
                                        title=f'{domain.title()} Trends')
                            fig.update_layout(
                                paper_bgcolor='rgba(0,0,0,0)',
                                plot_bgcolor='rgba(0,0,0,0)',
                                font=dict(color='#E2E8F0'),
                                height=200, showlegend=False, margin=dict(t=30, b=20, l=20, r=20)
                            )
                            fig.update_traces(marker_color='#8B5CF6')
                            st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        st.markdown('<h2 class="section-header">Topic Network</h2>', unsafe_allow_html=True)
        
        # Description of the network visualization
        st.markdown("""
        <div style="background: rgba(99, 102, 241, 0.1); border-radius: 8px; padding: 12px 16px; margin-bottom: 16px; border-left: 3px solid #6366F1;">
            <p style="margin: 0; color: #CBD5E1; font-size: 0.9rem;">
                <strong style="color: #E2E8F0;">Force-Directed Network Graph</strong><br>
                Visualizes topic co-occurrence from hashtags. Node size = importance (connections). 
                Node color = category. Edge weight = co-occurrence frequency.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        chart = create_network_graph()
        if chart:
            st.plotly_chart(chart, use_container_width=True)
            
            # Color Legend
            st.markdown('<h3 class="section-header" style="font-size: 1rem; margin-top: 16px;">Category Legend</h3>', unsafe_allow_html=True)
            
            legend_html = """
            <div style="display: flex; flex-wrap: wrap; gap: 12px; margin-bottom: 16px;">
                <div style="display: flex; align-items: center; gap: 6px;">
                    <span style="width: 14px; height: 14px; border-radius: 50%; background: #F472B6; display: inline-block;"></span>
                    <span style="color: #CBD5E1; font-size: 0.85rem;">Fashion</span>
                </div>
                <div style="display: flex; align-items: center; gap: 6px;">
                    <span style="width: 14px; height: 14px; border-radius: 50%; background: #FBBF24; display: inline-block;"></span>
                    <span style="color: #CBD5E1; font-size: 0.85rem;">Food</span>
                </div>
                <div style="display: flex; align-items: center; gap: 6px;">
                    <span style="width: 14px; height: 14px; border-radius: 50%; background: #60A5FA; display: inline-block;"></span>
                    <span style="color: #CBD5E1; font-size: 0.85rem;">Entertainment</span>
                </div>
                <div style="display: flex; align-items: center; gap: 6px;">
                    <span style="width: 14px; height: 14px; border-radius: 50%; background: #34D399; display: inline-block;"></span>
                    <span style="color: #CBD5E1; font-size: 0.85rem;">Sports</span>
                </div>
                <div style="display: flex; align-items: center; gap: 6px;">
                    <span style="width: 14px; height: 14px; border-radius: 50%; background: #A78BFA; display: inline-block;"></span>
                    <span style="color: #CBD5E1; font-size: 0.85rem;">Lifestyle</span>
                </div>
                <div style="display: flex; align-items: center; gap: 6px;">
                    <span style="width: 14px; height: 14px; border-radius: 50%; background: #FB923C; display: inline-block;"></span>
                    <span style="color: #CBD5E1; font-size: 0.85rem;">Meme</span>
                </div>
                <div style="display: flex; align-items: center; gap: 6px;">
                    <span style="width: 14px; height: 14px; border-radius: 50%; background: #9CA3AF; display: inline-block;"></span>
                    <span style="color: #CBD5E1; font-size: 0.85rem;">Politics</span>
                </div>
                <div style="display: flex; align-items: center; gap: 6px;">
                    <span style="width: 14px; height: 14px; border-radius: 50%; background: #6366F1; display: inline-block;"></span>
                    <span style="color: #CBD5E1; font-size: 0.85rem;">Other</span>
                </div>
            </div>
            """
            st.markdown(legend_html, unsafe_allow_html=True)
            
            # Network Statistics
            col1, col2, col3, col4 = st.columns(4)
            
            nodes_data = st.session_state.network_data['nodes']
            edges_data = st.session_state.network_data['edges']
            
            with col1:
                st.metric("Topics", len(nodes_data))
            with col2:
                st.metric("Connections", len(edges_data))
            with col3:
                # Calculate avg degree
                if nodes_data:
                    total_degree = sum(n.get('degree', 1) if isinstance(n, dict) else 1 for n in nodes_data)
                    avg_degree = total_degree / len(nodes_data)
                    st.metric("Avg Connections", f"{avg_degree:.1f}")
                else:
                    st.metric("Avg Connections", "0")
            with col4:
                # Calculate density
                n = len(nodes_data)
                if n > 1:
                    max_edges = n * (n - 1) / 2
                    density = len(edges_data) / max_edges if max_edges > 0 else 0
                    st.metric("Network Density", f"{density:.2%}")
                else:
                    st.metric("Network Density", "0%")
                    
        else:
            st.info("Network will appear after analyzing posts with hashtags")
    
    with tab4:
        st.markdown('<h2 class="section-header">Analyzed Posts</h2>', unsafe_allow_html=True)
        
        if st.session_state.posts_data:
            df = pd.DataFrame([
                {
                    'Platform': p['platform'].title(),
                    'Text': p['text'][:60] + '...' if len(p['text']) > 60 else p['text'],
                    'Emotion': p['dominant_emotion'].title(),
                    'Fashion': (p.get('fashion') or '-').replace('_', ' ').title(),
                    'Food': (p.get('food') or '-').replace('_', ' ').title(),
                    'Lifestyle': (p.get('lifestyle') or '-').replace('_', ' ').title(),
                    'Ent': (p.get('entertainment') or '-').replace('_', ' ').title(),
                    'Sports': (p.get('sports') or '-').replace('_', ' ').title(),
                    'Politics': (p.get('politics') or '-').replace('_', ' ').title()
                }
                for p in st.session_state.posts_data[::-1]
            ])
            df.index = range(1, len(df) + 1)
            st.dataframe(df, use_container_width=True, height=500)
        else:
            st.info("No posts analyzed yet")
    
    with tab5:
        st.markdown('<h2 class="section-header">Spike Alerts</h2>', unsafe_allow_html=True)
        
        if st.session_state.alerts:
            # Sort by timestamp desc
            alerts_to_show = sorted(st.session_state.alerts, key=lambda x: x['timestamp'], reverse=True)
            
            for alert in alerts_to_show[:20]:
                render_alert_card(alert)

    
    with tab6:
        st.markdown('<h2 class="section-header">Time-Based Trend Analytics</h2>', unsafe_allow_html=True)
        
        if not st.session_state.posts_data:
            st.info("Analyze posts to see time-based trend analytics")
        else:
            # Sort posts by timestamp
            posts_with_time = sorted(
                [p for p in st.session_state.posts_data if p.get('created_at')],
                key=lambda x: x['created_at']
            )
            
            if not posts_with_time:
                st.warning("No timestamped posts available for time analysis")
            else:
                # Summary metrics
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Posts Analyzed", len(st.session_state.posts_data))
                with col2:
                    st.metric("Active Alerts", len(st.session_state.alerts))
                with col3:
                    unique_emotions = set(p.get('dominant_emotion', 'neutral') for p in posts_with_time)
                    st.metric("Emotions Detected", len(unique_emotions))
                with col4:
                    unique_platforms = set(p.get('platform', 'unknown') for p in posts_with_time)
                    st.metric("Platforms", len(unique_platforms))
                
                st.markdown("---")
                
                # ═══════════════════════════════════════════════════════════════
                # 1. EMOTION SURGE DETECTION (SLIDING WINDOW)
                # ═══════════════════════════════════════════════════════════════
                st.markdown("### 📈 Emotion Surge Detection")
                st.caption("Tracks emotion spikes using a sliding window algorithm with z-score analysis")
                
                # Sliding window controls
                col_w1, col_w2, col_w3 = st.columns(3)
                with col_w1:
                    window_size = st.slider("Window Size (posts)", min_value=5, max_value=50, value=15, step=5)
                with col_w2:
                    spike_threshold = st.slider("Spike Threshold (z-score)", min_value=1.0, max_value=3.0, value=2.0, step=0.5)
                with col_w3:
                    st.info(f"Analyzing {len(posts_with_time)} posts")
                
                # Calculate sliding window statistics for each emotion
                emotions_list = ['joy', 'anger', 'sadness', 'fear', 'disgust', 'surprise']
                sliding_data = []
                spike_markers = []
                
                for emotion in emotions_list:
                    # Extract all scores for this emotion
                    scores = [p.get('emotions', {}).get(emotion, 0) for p in posts_with_time]
                    
                    # Calculate sliding window averages and detect spikes
                    for i in range(len(scores)):
                        # Define window boundaries
                        start_idx = max(0, i - window_size + 1)
                        window = scores[start_idx:i+1]
                        
                        if len(window) >= 3:  # Need at least 3 points for meaningful stats
                            window_mean = sum(window) / len(window)
                            
                            # Calculate standard deviation
                            variance = sum((x - window_mean) ** 2 for x in window) / len(window)
                            window_std = variance ** 0.5 if variance > 0 else 0.001
                            
                            # Current z-score (how unusual is the current value?)
                            current_score = scores[i]
                            z_score = (current_score - window_mean) / window_std if window_std > 0 else 0
                            
                            sliding_data.append({
                                'index': i,
                                'emotion': emotion.title(),
                                'rolling_avg': window_mean,
                                'z_score': z_score,
                                'is_spike': abs(z_score) >= spike_threshold
                            })
                            
                            # Mark spikes
                            if abs(z_score) >= spike_threshold:
                                spike_markers.append({
                                    'index': i,
                                    'emotion': emotion.title(),
                                    'z_score': z_score,
                                    'intensity': current_score
                                })
                
                if sliding_data:
                    df_sliding = pd.DataFrame(sliding_data)
                    
                    # Create dual-axis chart: Rolling average + Z-scores
                    fig_surge = make_subplots(
                        rows=2, cols=1,
                        shared_xaxes=True,
                        vertical_spacing=0.1,
                        subplot_titles=('Rolling Emotion Average', 'Z-Score (Spike Indicator)'),
                        row_heights=[0.6, 0.4]
                    )
                    
                    color_map = {
                        'Joy': '#10B981', 'Anger': '#EF4444', 'Sadness': '#6366F1',
                        'Fear': '#F59E0B', 'Disgust': '#8B5CF6', 'Surprise': '#EC4899'
                    }
                    
                    # Plot rolling averages (top chart)
                    for emotion in emotions_list:
                        emotion_title = emotion.title()
                        df_e = df_sliding[df_sliding['emotion'] == emotion_title]
                        if not df_e.empty:
                            fig_surge.add_trace(
                                go.Scatter(
                                    x=df_e['index'],
                                    y=df_e['rolling_avg'],
                                    mode='lines',
                                    name=emotion_title,
                                    line=dict(color=color_map.get(emotion_title, '#6366F1'), width=2),
                                    hovertemplate=f'{emotion_title}<br>Window Avg: %{{y:.3f}}<extra></extra>'
                                ),
                                row=1, col=1
                            )
                    
                    # Plot z-scores (bottom chart)
                    for emotion in emotions_list:
                        emotion_title = emotion.title()
                        df_e = df_sliding[df_sliding['emotion'] == emotion_title]
                        if not df_e.empty:
                            fig_surge.add_trace(
                                go.Scatter(
                                    x=df_e['index'],
                                    y=df_e['z_score'],
                                    mode='lines',
                                    name=emotion_title,
                                    line=dict(color=color_map.get(emotion_title, '#6366F1'), width=1.5),
                                    showlegend=False,
                                    hovertemplate=f'{emotion_title}<br>Z-Score: %{{y:.2f}}<extra></extra>'
                                ),
                                row=2, col=1
                            )
                    
                    # Add threshold lines
                    fig_surge.add_hline(y=spike_threshold, line_dash="dash", line_color="#EF4444", 
                                       annotation_text="Spike Threshold", row=2, col=1)
                    fig_surge.add_hline(y=-spike_threshold, line_dash="dash", line_color="#EF4444", row=2, col=1)
                    
                    fig_surge.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font=dict(color='#E2E8F0'),
                        height=500,
                        legend=dict(orientation='h', yanchor='bottom', y=-0.15),
                        margin=dict(t=40, b=60, l=40, r=20)
                    )
                    fig_surge.update_xaxes(showgrid=True, gridcolor='rgba(255,255,255,0.1)', title_text="Post Sequence", row=2)
                    fig_surge.update_yaxes(showgrid=True, gridcolor='rgba(255,255,255,0.1)', title_text="Avg Intensity", row=1)
                    fig_surge.update_yaxes(showgrid=True, gridcolor='rgba(255,255,255,0.1)', title_text="Z-Score", row=2)
                    
                    st.plotly_chart(fig_surge, use_container_width=True)
                    
                    # Show detected spikes summary
                    if spike_markers:
                        st.markdown("#### ⚡ Detected Spikes")
                        spike_df = pd.DataFrame(spike_markers)
                        spike_summary = spike_df.groupby('emotion').agg({
                            'z_score': ['count', 'max'],
                            'intensity': 'max'
                        }).round(2)
                        spike_summary.columns = ['Spike Count', 'Max Z-Score', 'Peak Intensity']
                        st.dataframe(spike_summary, use_container_width=True)
                    else:
                        st.success(f"✓ No significant spikes detected (threshold: z-score > {spike_threshold})")
                
                # ═══════════════════════════════════════════════════════════════
                # 2. TOPIC POPULARITY OVER TIME
                # ═══════════════════════════════════════════════════════════════
                st.markdown("### 📊 Topic Popularity Progression")
                st.caption("How different topics trend across the analysis sequence")
                
                # Build topic progression (cumulative count per domain)
                domains = ['fashion', 'food', 'lifestyle', 'entertainment', 'sports', 'meme', 'politics']
                topic_cumulative = {d: [] for d in domains}
                counts = {d: 0 for d in domains}
                
                for i, post in enumerate(posts_with_time):
                    for domain in domains:
                        if post.get(domain):
                            counts[domain] += 1
                        topic_cumulative[domain].append({'index': i, 'count': counts[domain], 'domain': domain.title()})
                
                # Flatten for plotting
                topic_data = []
                for domain, data_list in topic_cumulative.items():
                    topic_data.extend(data_list)
                
                if topic_data:
                    df_topics = pd.DataFrame(topic_data)
                    
                    fig_topics = px.area(
                        df_topics,
                        x='index',
                        y='count',
                        color='domain',
                        title='Cumulative Topic Detection',
                        labels={'index': 'Post Sequence', 'count': 'Cumulative Count', 'domain': 'Topic'}
                    )
                    fig_topics.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font=dict(color='#E2E8F0'),
                        height=350,
                        legend=dict(orientation='h', yanchor='bottom', y=-0.3),
                        margin=dict(t=40, b=80, l=40, r=20)
                    )
                    fig_topics.update_xaxes(showgrid=True, gridcolor='rgba(255,255,255,0.1)')
                    fig_topics.update_yaxes(showgrid=True, gridcolor='rgba(255,255,255,0.1)')
                    st.plotly_chart(fig_topics, use_container_width=True)
                
                # ═══════════════════════════════════════════════════════════════
                # 3. EMOTION DISTRIBUTION SHIFT
                # ═══════════════════════════════════════════════════════════════
                st.markdown("### 🔄 Emotion Shift: First Half vs Second Half")
                st.caption("Compare how emotional patterns changed during analysis")
                
                mid_point = len(posts_with_time) // 2
                first_half = posts_with_time[:mid_point]
                second_half = posts_with_time[mid_point:]
                
                def calc_emotion_avg(posts):
                    totals = {'joy': 0, 'anger': 0, 'sadness': 0, 'fear': 0, 'disgust': 0, 'surprise': 0}
                    for p in posts:
                        for e, s in p.get('emotions', {}).items():
                            if e in totals:
                                totals[e] += s
                    n = len(posts) or 1
                    return {k: v/n for k, v in totals.items()}
                
                first_avg = calc_emotion_avg(first_half)
                second_avg = calc_emotion_avg(second_half)
                
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("**First Half of Posts**")
                    fig1 = go.Figure(data=[go.Pie(
                        labels=list(first_avg.keys()),
                        values=list(first_avg.values()),
                        hole=0.5,
                        marker_colors=['#10B981', '#EF4444', '#6366F1', '#F59E0B', '#8B5CF6', '#EC4899']
                    )])
                    fig1.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        font=dict(color='#E2E8F0'),
                        showlegend=False,
                        height=250,
                        margin=dict(t=20, b=20, l=20, r=20)
                    )
                    st.plotly_chart(fig1, use_container_width=True)
                
                with col2:
                    st.markdown("**Second Half of Posts**")
                    fig2 = go.Figure(data=[go.Pie(
                        labels=list(second_avg.keys()),
                        values=list(second_avg.values()),
                        hole=0.5,
                        marker_colors=['#10B981', '#EF4444', '#6366F1', '#F59E0B', '#8B5CF6', '#EC4899']
                    )])
                    fig2.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        font=dict(color='#E2E8F0'),
                        showlegend=False,
                        height=250,
                        margin=dict(t=20, b=20, l=20, r=20)
                    )
                    st.plotly_chart(fig2, use_container_width=True)
                
                # Show change indicators
                st.markdown("**Emotion Change Summary**")
                change_cols = st.columns(6)
                emotions_list = ['joy', 'anger', 'sadness', 'fear', 'disgust', 'surprise']
                for i, emotion in enumerate(emotions_list):
                    with change_cols[i]:
                        change = second_avg[emotion] - first_avg[emotion]
                        arrow = "↑" if change > 0.01 else ("↓" if change < -0.01 else "→")
                        color = "#10B981" if change > 0.01 else ("#EF4444" if change < -0.01 else "#94A3B8")
                        st.markdown(f"<div style='text-align:center'><span style='font-size:1.5rem;color:{color}'>{arrow}</span><br><span style='color:#CBD5E1'>{emotion.title()}</span><br><span style='color:{color};font-size:0.8rem'>{change:+.2f}</span></div>", unsafe_allow_html=True)
                
                # ═══════════════════════════════════════════════════════════════
                # 4. SPIKE TIMELINE
                # ═══════════════════════════════════════════════════════════════
                if st.session_state.alerts:
                    st.markdown("---")
                    st.markdown("### ⚡ Spike Detection Timeline")
                    st.caption("Emotion spikes detected during analysis")
                    
                    for alert in st.session_state.alerts[-5:]:  # Last 5 alerts
                        severity = alert.get('severity', 'low')
                        icon = {'critical': "🚨", 'high': "⚠️", 'medium': "📢", 'low': "ℹ️"}.get(severity, "ℹ️")
                        emotion = alert.get('emotion', 'Unknown').title()
                        value = alert.get('value', 0)
                        st.markdown(f"{icon} **{emotion}** spike detected (intensity: {value:.2f})")
    
    with tab7:
        st.markdown('<h2 class="section-header">Personalized Recommendations</h2>', unsafe_allow_html=True)
        
        # Get all users from analyzed posts
        all_users = sorted(set(p['username'] for p in st.session_state.posts_data if p.get('username')))
        
        if not all_users:
            st.info("Analyze posts to generate personalized recommendations for each user")
        else:
            # User selector dropdown
            st.markdown("""
            <div style="background: rgba(99, 102, 241, 0.1); border-radius: 8px; padding: 12px 16px; margin-bottom: 16px; border-left: 3px solid #6366F1;">
                <p style="margin: 0; color: #CBD5E1; font-size: 0.9rem;">
                    <strong style="color: #E2E8F0;">Select a User</strong><br>
                    Recommendations are personalized based on each user's posts and interaction patterns.
                </p>
            </div>
            """, unsafe_allow_html=True)
            
            selected_user = st.selectbox(
                "Choose user to view recommendations:",
                options=all_users,
                key="recommendation_user_selector"
            )
            
            # Get user's posts and stats
            user_posts = [p for p in st.session_state.posts_data if p.get('username') == selected_user]
            
            # User statistics
            st.markdown(f"### 📊 {selected_user}'s Profile")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Posts", len(user_posts))
            with col2:
                emotions = [p.get('dominant_emotion', 'neutral') for p in user_posts]
                if emotions:
                    from collections import Counter
                    top_emotion = Counter(emotions).most_common(1)[0][0]
                    st.metric("Top Emotion", top_emotion.title())
            with col3:
                domains = []
                for p in user_posts:
                    for d in ['fashion', 'food', 'lifestyle', 'entertainment', 'sports', 'meme', 'politics']:
                        if p.get(d):
                            domains.append(d)
                if domains:
                    from collections import Counter
                    top_domain = Counter(domains).most_common(1)[0][0]
                    st.metric("Top Interest", top_domain.title())
            with col4:
                platforms = [p.get('platform', 'unknown') for p in user_posts]
                if platforms:
                    from collections import Counter
                    top_platform = Counter(platforms).most_common(1)[0][0]
                    st.metric("Main Platform", top_platform.title())
            
            st.markdown("---")
            
            # Get recommendations for this user
            recs = st.session_state.all_user_recommendations.get(selected_user, {})
            
            if recs:
                # Emotional Pattern Insights
                emotion_recs = recs.get('emotion', [])
                if emotion_recs:
                    st.markdown("**🎭 Emotional Pattern Insights**")
                    cols = st.columns(min(len(emotion_recs), 4))
                    for i, rec in enumerate(emotion_recs[:4]):
                        with cols[i]:
                            st.markdown(f'''
                            <div class="rec-card">
                                <div class="rec-title">{rec['item'].replace('_', ' ').title()}</div>
                                <div class="rec-score">Score: {rec.get('score', 0):.2f}</div>
                            </div>
                            ''', unsafe_allow_html=True)
                    st.markdown("")
                
                st.markdown("**📌 Content Recommendations**")
                st.caption(f"Based on {selected_user}'s {len(user_posts)} analyzed posts")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    for domain in ['fashion', 'food', 'sports', 'politics']:
                        domain_recs = recs.get(domain, [])
                        if domain_recs:
                            st.markdown(f"**{domain.title()}**")
                            for rec in domain_recs[:3]:
                                st.markdown(f'''
                                <div class="rec-card">
                                    <div class="rec-title">{rec['item'].replace('_', ' ').title()}</div>
                                    <div class="rec-score">Score: {rec.get('score', 0):.2f}</div>
                                    <div class="rec-reason">{rec.get('reason', '')}</div>
                                </div>
                                ''', unsafe_allow_html=True)
                
                with col2:
                    for domain in ['lifestyle', 'meme', 'entertainment']:
                        domain_recs = recs.get(domain, [])
                        if domain_recs:
                            st.markdown(f"**{domain.title()}**")
                            for rec in domain_recs[:3]:
                                st.markdown(f'''
                                <div class="rec-card">
                                    <div class="rec-title">{rec['item'].replace('_', ' ').title()}</div>
                                    <div class="rec-score">Score: {rec.get('score', 0):.2f}</div>
                                    <div class="rec-reason">{rec.get('reason', '')}</div>
                                </div>
                                ''', unsafe_allow_html=True)
            else:
                st.warning(f"No recommendation data available for {selected_user}. This user may not have enough categorized posts.")



    with tab8:
        st.markdown('<h2 class="section-header">User Analysis</h2>', unsafe_allow_html=True)
        
        if st.session_state.posts_data:
            # Aggregate data by user
            user_stats = {}
            for post in st.session_state.posts_data:
                u = post.get('username', 'Unknown User')
                if u not in user_stats:
                    user_stats[u] = {'count': 0, 'likes': 0, 'domains': {}}
                
                user_stats[u]['count'] += 1
                
                # Estimate likes/engagement from what we have (normalize field names)
                eng = post.get('engagement', {})
                if isinstance(eng, dict):
                    likes = eng.get('likes') or eng.get('reactions') or eng.get('score') or 0
                else:
                    likes = 0
                user_stats[u]['likes'] += int(likes)
                
                # Track domains identified in post
                # We can infer domain from the non-empty domain fields in the post dict
                for d in ['fashion', 'food', 'lifestyle', 'entertainment', 'sports', 'politics', 'meme']:
                   if post.get(d): # if classifier found something
                        user_stats[u]['domains'][d] = user_stats[u]['domains'].get(d, 0) + 1
            
            # Convert to DataFrame
            user_list = []
            for u, stats in user_stats.items():
                doms = stats['domains']
                top_domain = max(doms, key=doms.get) if doms else "General"
                user_list.append({
                    'Username': u,
                    'Posts': stats['count'],
                    'Total Engagement': stats['likes'],
                    'Dominant Interest': top_domain.title()
                })
            
            df_users = pd.DataFrame(user_list)
            
            if not df_users.empty:
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.subheader("Top Influencers")
                    st.dataframe(
                        df_users.sort_values(by='Total Engagement', ascending=False).reset_index(drop=True),
                        use_container_width=True,
                        height=400
                    )
                
                with col2:
                    st.subheader("Interest Distribution")
                    fig = px.pie(df_users, names='Dominant Interest', title='User Base Interests')
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No sufficient user metrics available.")
                
        else:
            st.info("No user data available. Analyze posts first.")


if __name__ == "__main__":
    main()
