# User Manual

## Emotion-Based Social Media Trend Analyzer

This guide explains how to use the dashboard and interpret results.

---

## Table of Contents

1. [Getting Started](#1-getting-started)
2. [Dashboard Overview](#2-dashboard-overview)
3. [Features Guide](#3-features-guide)
4. [Interpreting Results](#4-interpreting-results)
5. [Troubleshooting](#5-troubleshooting)

---

## 1. Getting Started

### Prerequisites
- Python 3.9 or higher installed
- pip package manager

### Installation

1. **Open terminal/command prompt**

2. **Navigate to project folder**:
   ```bash
   cd "c:\Users\workh\DSA Project"
   ```

3. **Install dependencies**:
### Main Interface

```
┌──────────────────────────────────────────────────────────┐
│  🎭 Emotion-Based Social Media Trend Analyzer            │
├────────────┬─────────────────────────────────────────────┤
│            │                                              │
│  SIDEBAR   │            MAIN CONTENT AREA                │
│            │                                              │
│ [Controls] │  ┌─────────────────────────────────────┐    │
│            │  │  Tab 1 | Tab 2 | Tab 3 | Tab 4 | Tab 5│   │
│ [Stats]    │  └─────────────────────────────────────┘    │
│            │                                              │
│            │         [Charts and Data]                   │
│            │                                              │
└────────────┴─────────────────────────────────────────────┘
```

### Sidebar Controls

| Button | Description |
|--------|-------------|
| 🔄 Fetch & Analyze Posts | Load new posts from mock APIs |
| 📊 Generate Sample Data | Create larger dataset for testing |

### Statistics Panel
- **Posts**: Total posts analyzed
- **Alerts**: Number of spike alerts
- **Trending Topics**: Unique hashtags tracked
- **Network Nodes**: Topics in co-occurrence graph

---

## 3. Features Guide

### Tab 1: Dashboard 📊

**Emotion Distribution Chart**
- Pie chart showing percentage of each emotion
- Colors: Joy (green), Anger (red), Sadness (blue), Fear (purple), Disgust (orange), Surprise (pink)

**Emotion Timeline**
- Line chart showing emotion scores over time
- Each line represents one emotion
- Hover to see exact values

**Recent Posts**
- Latest 5 analyzed posts
- Shows platform, text preview, and dominant emotion

### Tab 2: Trends 📈

**Trending Hashtags**
- Horizontal bar chart of top hashtags
- Sorted by occurrence count
- Color intensity indicates popularity

**Platform Distribution**
- Pie chart showing posts by platform
- Twitter, Facebook, Instagram breakdown

### Tab 3: Network 🔗

**Topic Co-occurrence Graph**
- Interactive network visualization
- Nodes: Hashtags/topics
- Edges: Topics that appear together
- Node size: Number of connections
- Hover for topic details

**Network Statistics**
- Total topics (nodes)
- Total connections (edges)

### Tab 4: Posts 📝

**Posts Table**
- Sortable table of all analyzed posts
- Columns: Platform, Text, Emotion, Confidence, Hashtags
- Scroll to view more posts

### Tab 5: Alerts 🚨

**Spike Alerts**
- Real-time notifications of emotional spikes
- Severity levels: Low, Medium, High, Critical
- Color-coded: Yellow (low) → Red (critical)
- Shows z-score and description

---

## 4. Interpreting Results

### Emotion Scores

| Score Range | Interpretation |
|-------------|----------------|
| 0.0 - 0.2 | Very low presence |
| 0.2 - 0.4 | Low presence |
| 0.4 - 0.6 | Moderate presence |
| 0.6 - 0.8 | High presence |
| 0.8 - 1.0 | Very high presence |

### Confidence Scores

| Confidence | Meaning |
|------------|---------|
| > 0.8 | High confidence, clear emotion |
| 0.5 - 0.8 | Moderate confidence |
| < 0.5 | Low confidence, mixed emotions |

### Alert Severity

| Severity | Z-Score | Action |
|----------|---------|--------|
| Low | 2.0 - 2.5 | Monitor |
| Medium | 2.5 - 3.0 | Review |
| High | 3.0 - 3.5 | Investigate |
| Critical | > 3.5 | Immediate attention |

### Understanding Z-Scores

The z-score indicates how many standard deviations a value is from the mean:
- **z = 2**: Value is in top 2.5% (unusual)
- **z = 3**: Value is in top 0.15% (rare)
- **z = 4**: Extremely rare event

---

## 5. Troubleshooting

### Dashboard won't load

**Solution**: Check if Streamlit is installed:
```bash
pip install streamlit
```

### Charts are empty

**Solution**: Click "Fetch & Analyze Posts" or "Generate Sample Data"

### Import errors

**Solution**: Install all dependencies:
```bash
pip install -r requirements.txt
```

### Slow performance

**Solutions**:
- Reduce data size (fewer posts per fetch)
- Close other browser tabs
- Restart the Streamlit server

### Port already in use

**Solution**: Use a different port:
```bash
streamlit run frontend_dashboard/app.py --server.port 8502
```

---

## 6. Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| R | Rerun the app |
| C | Clear cache |
| ? | Show shortcuts help |

---

## 7. Tips for Best Results

1. **Generate data first**: Always click "Generate Sample Data" before exploring features

2. **Allow time for trends**: Run multiple data fetches to see trending patterns emerge

3. **Watch for alerts**: The Alerts tab shows real-time spike detection

4. **Explore the network**: Click and drag nodes in the network graph to rearrange

5. **Use filters**: Sort the posts table by clicking column headers

---

## 8. Contact and Support

For issues or questions, refer to:
- `docs/DSA_Usage_Report.md` - Technical details
- `docs/System_Architecture.md` - System design
- `README.md` - Quick start guide
