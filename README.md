# Emotion-Based Social Media Trend Analyzer

A comprehensive semester-long project that analyzes social media posts for emotional content, identifies trending topics, and provides real-time visualization through an interactive dashboard.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## 🎯 Features

- **Multi-Platform Data Collection**: Mock APIs for Twitter, Facebook, and Instagram
- **NLP Preprocessing**: Tokenization, lemmatization, emoji-to-text conversion
- **Dual Emotion Detection**: Lexicon-based + Transformer ensemble classifier
- **Trend Detection**: Hashtag tracking with heaps, topic graphs with BFS/DFS
- **Real-Time Spike Detection**: Sliding window algorithm with z-score alerts
- **Interactive Dashboard**: Streamlit-powered visualization with Plotly charts

## 📊 Emotions Detected

| Emotion | Description |
|---------|-------------|
| 😊 Joy | Happiness, excitement, gratitude |
| 😠 Anger | Frustration, outrage, annoyance |
| 😢 Sadness | Grief, disappointment, loneliness |
| 😨 Fear | Anxiety, worry, nervousness |
| 🤢 Disgust | Revulsion, contempt, disapproval |
| 😲 Surprise | Shock, amazement, astonishment |

## 🏗️ Project Architecture

```
/project-root
├── backend/
│   ├── data_collection/     # Mock social media APIs
│   ├── preprocessing/       # NLP pipeline
│   ├── emotion_engine/      # Emotion classifiers
│   ├── trend_detection/     # Hashtag & topic analysis
│   ├── dsa_structures/      # Custom data structures
│   ├── database/            # SQLite persistence
│   ├── utils/               # Helper functions
│   └── main.py              # Backend orchestrator
├── frontend_dashboard/
│   └── app.py               # Streamlit dashboard
├── tests/                   # Unit tests
├── docs/                    # Documentation
├── requirements.txt
└── README.md
```

## 🔧 Data Structures & Algorithms

| DSA | Location | Purpose |
|-----|----------|---------|
| **Linked List** | `dsa_structures/linked_list.py` | Dynamic post streaming |
| **Hash Table** | `dsa_structures/hash_table.py` | Emotion lexicon, hashtag frequencies |
| **Graph** | `dsa_structures/graph.py` | Topic co-occurrence networks |
| **Max-Heap** | `dsa_structures/heap.py` | Top-k trending extraction |
| **Queue** | `dsa_structures/queue_ds.py` | Real-time event buffering |
| **Sliding Window** | `dsa_structures/sliding_window.py` | Spike detection |
| **BFS/DFS** | `dsa_structures/graph.py` | Community detection |

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- pip package manager

### Installation

1. **Clone/Download the project**

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Run the backend (optional)**:
```bash
cd backend
python main.py
```

4. **Launch the dashboard**:
```bash
streamlit run frontend_dashboard/app.py
```

5. **Open in browser**: Navigate to `http://localhost:8501`

## 📖 Usage Guide

### Dashboard Navigation

1. **Dashboard Tab**: Overview with emotion distribution and timeline
2. **Trends Tab**: Trending hashtags and platform distribution
3. **Network Tab**: Topic co-occurrence graph visualization
4. **Posts Tab**: Table of all analyzed posts
5. **Alerts Tab**: Spike notifications and alerts

### Controls

- **Fetch & Analyze**: Load new posts from mock APIs
- **Generate Sample Data**: Create sample data for testing

## 🧪 Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test file
python -m pytest tests/test_dsa.py -v
python -m pytest tests/test_emotion.py -v
```

## 📈 Algorithm Complexity

| Operation | Time Complexity | Space Complexity |
|-----------|-----------------|------------------|
| Hashtag lookup | O(1) average | O(n) |
| Top-k trending | O(n log k) | O(k) |
| BFS/DFS traversal | O(V + E) | O(V) |
| Spike detection | O(1) per update | O(window size) |
| Emotion classification | O(tokens) | O(1) |

## 🛠️ Technology Stack

- **Backend**: Python 3.9+
- **Database**: SQLite
- **Dashboard**: Streamlit
- **Visualization**: Plotly, NetworkX
- **Data Processing**: Pandas, NumPy

## 📚 Documentation

- [DSA Usage Report](docs/DSA_Usage_Report.md) - Detailed DSA explanations
- [System Architecture](docs/System_Architecture.md) - Module diagrams
- [API Documentation](docs/API_Documentation.md) - Mock API reference
- [User Manual](docs/User_Manual.md) - Complete usage guide

## 🎓 Academic Information

This project demonstrates:
- Custom data structure implementations
- Algorithm design and analysis
- NLP and machine learning concepts
- Full-stack development
- Software engineering best practices

## 📄 License

MIT License - Feel free to use for educational purposes.

## 🙏 Acknowledgments

- NRC Emotion Lexicon for emotion word lists
- HuggingFace for transformer architecture inspiration
- Streamlit community for dashboard components

## 🌍 Real-World Applications

This project isn't just a theoretical exercise; it has practical applications across multiple industries:

### 1. 🏥 Mental Health & Crisis Monitoring
- **Early Warning System**: Detect spikes in 'Sadness' or 'Fear' to identify potential mental health crises or public panic during events.
- **Support Intervention**: Organizations can use the data to deploy support resources where negative sentiment is trending.

### 2. 🛍️ Business & Marketing Intelligence
- **Trend Prediction**: Retailers can track the velocity of 'Fashion' or 'Food' topics to stock trending items before they sell out.
- **Empathetic Marketing**: Brands can tailor ad campaigns to the current emotional mood of their audience (e.g., offering comfort food during sad trends).

### 3. 📱 Content Personalization
- **Solving "Cold Start"**: Use emotion as a signal to recommend content to new users before they have a long interaction history.
- **Vibe-Matching**: Suggest content that matches a user's current emotional state rather than just their past clicks.

### 4. 🔬 Social Science Research
- **Sentiment Analysis**: Researchers can study how public sentiment shifts during elections, global pandemics, or major cultural moments.
- **Community Clustering**: Identify "tribes" of users with shared emotional reactions to specific topics.
