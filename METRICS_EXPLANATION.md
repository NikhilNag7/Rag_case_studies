# 📊 PhishAware AI - Metrics Dashboard System

## **How the Dashboard Metrics Work**

### **🔍 Overview**
The metrics dashboard in your PhishAware AI system tracks **real-time performance data** from every user interaction. Unlike the initial mock data, it now captures and analyzes actual system performance.

---

## **📈 What Metrics Are Tracked**

### **1. Query-Level Metrics**
Every time a user asks a question, we track:

```python
# Per-query tracking:
- Query text and timestamp
- Response time (seconds)
- Number of sources found
- Answer length
- Query category (Detection, Prevention, Response, etc.)
- User satisfaction rating (1-5)
- Citation accuracy score
- Answer quality score
```

### **2. System-Level Metrics**
Overall system performance:

```python
# System metrics:
- Memory usage
- CPU usage
- Active connections
- API response times
- Error rates
```

### **3. Knowledge Base Metrics**
Data about your knowledge base:

```python
# KB metrics:
- Total document chunks
- Number of sources
- Average chunk size
- Last update timestamp
```

---

## **🗄️ Data Storage System**

### **SQLite Database Structure**
All metrics are stored in a local SQLite database (`metrics.db`):

```sql
-- Query metrics table
CREATE TABLE query_metrics (
    id INTEGER PRIMARY KEY,
    timestamp DATETIME,
    query_text TEXT,
    response_time REAL,
    num_sources INTEGER,
    answer_length INTEGER,
    query_category TEXT,
    user_satisfaction INTEGER,
    citation_accuracy REAL,
    answer_quality_score REAL
);

-- System metrics table
CREATE TABLE system_metrics (
    id INTEGER PRIMARY KEY,
    timestamp DATETIME,
    metric_name TEXT,
    metric_value REAL,
    metric_type TEXT
);

-- Knowledge base metrics table
CREATE TABLE kb_metrics (
    id INTEGER PRIMARY KEY,
    timestamp DATETIME,
    total_chunks INTEGER,
    total_sources INTEGER,
    avg_chunk_size REAL,
    last_updated DATETIME
);
```

---

## **🧮 How Metrics Are Calculated**

### **1. Citation Accuracy**
```python
def calculate_citation_accuracy(sources, query):
    # Average relevance score of retrieved sources
    relevance_scores = [source['relevance_score'] for source in sources]
    return sum(relevance_scores) / len(relevance_scores)
```

### **2. Answer Quality**
```python
def calculate_answer_quality(answer, query):
    # Combines multiple factors:
    length_score = min(len(answer) / 500, 1.0)  # Prefer ~500 chars
    completeness_score = 1.0 if len(answer) > 100 else len(answer) / 100
    structure_score = 1.0 if has_structure(answer) else 0.5  # Lists, bullets
    
    return (length_score + completeness_score + structure_score) / 3
```

### **3. Query Categorization**
```python
def categorize_query(query):
    # Automatic categorization based on keywords:
    if 'indicator' in query.lower(): return 'Detection'
    elif 'prevent' in query.lower(): return 'Prevention'
    elif 'respond' in query.lower(): return 'Response'
    elif 'report' in query.lower(): return 'Reporting'
    elif 'train' in query.lower(): return 'Training'
    else: return 'General'
```

---

## **📊 Dashboard Features**

### **1. Real-Time Metrics Cards**
```
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│   Answer Rate   │ │Citation Accuracy│ │ Response Time   │ │User Satisfaction│
│     100.0%      │ │     84.0%       │ │     1.81s       │ │     4.0/5       │
│   Real-time     │ │   Real-time     │ │   Real-time     │ │   Real-time     │
└─────────────────┘ └─────────────────┘ └─────────────────┘ └─────────────────┘
```

### **2. Performance Charts**

**Response Time Trend:**
- Line chart showing average response time over time
- Helps identify performance improvements or degradation
- Shows daily query volume

**Query Categories:**
- Pie chart showing distribution of query types
- Helps understand user needs and system usage patterns

### **3. Detailed Performance Metrics**
```
Total Queries: 20
Avg Sources per Query: 2.8
Avg Answer Length: 245 chars
```

---

## **🔄 How It Works in Practice**

### **Step 1: User Asks Question**
```python
# User types: "What are phishing indicators?"
```

### **Step 2: System Processes Query**
```python
# RAG pipeline:
1. Generate query embedding
2. Search ChromaDB for similar chunks
3. Retrieve top-k relevant sources
4. Send to Groq LLM for response
5. Calculate response time
```

### **Step 3: Metrics Tracking**
```python
# Automatic tracking:
query_id = tracker.track_query(
    query="What are phishing indicators?",
    response_time=1.81,  # seconds
    num_sources=3,
    answer="Phishing indicators include...",
    query_category="Detection"
)

# Calculate additional metrics:
citation_accuracy = calculate_citation_accuracy(sources, query)
answer_quality = calculate_answer_quality(answer, query)

# Update with calculated metrics:
tracker.update_query_feedback(query_id, 
    citation_accuracy=citation_accuracy,
    answer_quality=answer_quality
)
```

### **Step 4: User Feedback**
```python
# User rates response 1-5 stars
tracker.update_query_feedback(query_id, user_satisfaction=5)
```

### **Step 5: Dashboard Updates**
```python
# Dashboard automatically shows:
- Updated metrics cards
- New data points in charts
- Real-time performance stats
```

---

## **📈 Metrics Dashboard Tabs**

### **1. Query Tab**
- Main interaction interface
- Shows response time for each query
- User feedback collection
- Source citations with relevance scores

### **2. Metrics Tab**
- Real-time performance dashboard
- Historical trends and charts
- Query category distribution
- System health indicators

### **3. Knowledge Base Tab**
- Browse stored documents
- View document metadata
- Collection statistics
- Source management

### **4. About Tab**
- Project information
- Team details
- Technology stack
- Contact information

---

## **🎯 Key Benefits**

### **1. Performance Monitoring**
- Track response times and identify bottlenecks
- Monitor system health and resource usage
- Detect performance degradation early

### **2. User Experience Insights**
- Understand what users are asking
- Track satisfaction and answer quality
- Identify areas for improvement

### **3. System Optimization**
- Identify most common query types
- Optimize knowledge base based on usage
- Improve citation accuracy over time

### **4. Evaluation & Reporting**
- Generate performance reports
- Track improvement over time
- Provide data for project evaluation

---

## **🚀 How to Use the Metrics**

### **1. View Real-Time Metrics**
- Open Streamlit app: http://localhost:8502
- Go to "📊 Metrics" tab
- See live performance data

### **2. Analyze Trends**
- Check response time trends
- Monitor query category distribution
- Track user satisfaction over time

### **3. Provide Feedback**
- Rate responses 1-5 stars
- Help improve the system
- Contribute to quality metrics

### **4. Monitor System Health**
- Check system resource usage
- Monitor knowledge base size
- Track error rates and issues

---

## **📊 Sample Metrics Output**

```
📊 Performance Metrics Summary:
========================================
Total Queries: 20
Average Response Time: 1.81 seconds
Average Sources per Query: 2.8
Average Citation Accuracy: 84.0%
Average User Satisfaction: 4.0/5
Average Answer Quality: 87.2%

📋 Query Categories:
  Detection: 3 queries (avg 1.92s)
  Prevention: 6 queries (avg 1.73s)
  Response: 1 queries (avg 1.83s)
  Reporting: 5 queries (avg 1.04s)
  General: 5 queries (avg 2.61s)

⚙️ System Metrics:
  memory_usage: 89.0%
  cpu_usage: 30.8%
  active_connections: 14

📚 Knowledge Base Stats:
  Total Chunks: 121
  Total Sources: 10
  Average Chunk Size: 858 characters
```

---

## **🔧 Technical Implementation**

### **Files Involved:**
- `metrics_tracker.py` - Core metrics tracking system
- `rag_pipeline.py` - Integration with RAG pipeline
- `app.py` - Streamlit dashboard interface
- `metrics.db` - SQLite database (auto-created)

### **Key Classes:**
- `MetricsTracker` - Main tracking class
- `MetricsCalculator` - Calculation utilities
- `PhishAwareRAG` - Integrated with metrics

### **Database Operations:**
- Automatic metric collection
- Real-time aggregation
- Historical trend analysis
- User feedback processing

---

## **🎯 Next Steps**

### **1. Enhanced Metrics**
- Add more sophisticated evaluation metrics
- Implement A/B testing capabilities
- Add automated performance alerts

### **2. Advanced Analytics**
- Machine learning for query optimization
- Predictive performance modeling
- Advanced visualization features

### **3. Reporting Features**
- Automated performance reports
- Export capabilities
- Integration with external tools

---

**Your metrics dashboard is now fully functional and tracking real performance data! 📊✨**


