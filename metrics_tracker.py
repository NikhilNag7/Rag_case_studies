"""
PhishAware AI - Metrics Tracking System
Tracks real performance metrics for the RAG system
"""

import json
import time
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Any
import pandas as pd
import logging

logger = logging.getLogger(__name__)

class MetricsTracker:
    def __init__(self, db_path: str = "metrics.db"):
        """Initialize metrics tracker with SQLite database"""
        self.db_path = db_path
        self._setup_database()
    
    def _setup_database(self):
        """Create database tables for metrics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Query metrics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS query_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                query_text TEXT,
                response_time REAL,
                num_sources INTEGER,
                answer_length INTEGER,
                query_category TEXT,
                user_satisfaction INTEGER,
                citation_accuracy REAL,
                answer_quality_score REAL
            )
        """)
        
        # System metrics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS system_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                metric_name TEXT,
                metric_value REAL,
                metric_type TEXT
            )
        """)
        
        # Knowledge base metrics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS kb_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                total_chunks INTEGER,
                total_sources INTEGER,
                avg_chunk_size REAL,
                last_updated DATETIME
            )
        """)
        
        conn.commit()
        conn.close()
        logger.info("✅ Metrics database initialized")
    
    def track_query(self, query: str, response_time: float, num_sources: int, 
                   answer: str, query_category: str = "general") -> int:
        """Track a single query and its metrics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Calculate additional metrics
        answer_length = len(answer) if answer else 0
        
        # Insert query metrics
        cursor.execute("""
            INSERT INTO query_metrics 
            (query_text, response_time, num_sources, answer_length, query_category)
            VALUES (?, ?, ?, ?, ?)
        """, (query, response_time, num_sources, answer_length, query_category))
        
        query_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        logger.info(f"✅ Tracked query {query_id}: {response_time:.2f}s, {num_sources} sources")
        return query_id
    
    def update_query_feedback(self, query_id: int, user_satisfaction: int = None,
                            citation_accuracy: float = None, answer_quality: float = None):
        """Update query with user feedback"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        updates = []
        values = []
        
        if user_satisfaction is not None:
            updates.append("user_satisfaction = ?")
            values.append(user_satisfaction)
        
        if citation_accuracy is not None:
            updates.append("citation_accuracy = ?")
            values.append(citation_accuracy)
        
        if answer_quality is not None:
            updates.append("answer_quality_score = ?")
            values.append(answer_quality)
        
        if updates:
            values.append(query_id)
            query = f"UPDATE query_metrics SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(query, values)
            conn.commit()
        
        conn.close()
    
    def track_system_metric(self, metric_name: str, metric_value: float, metric_type: str = "counter"):
        """Track system-level metrics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO system_metrics (metric_name, metric_value, metric_type)
            VALUES (?, ?, ?)
        """, (metric_name, metric_value, metric_type))
        
        conn.commit()
        conn.close()
    
    def track_kb_metrics(self, total_chunks: int, total_sources: int, avg_chunk_size: float):
        """Track knowledge base metrics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO kb_metrics (total_chunks, total_sources, avg_chunk_size, last_updated)
            VALUES (?, ?, ?, ?)
        """, (total_chunks, total_sources, avg_chunk_size, datetime.now()))
        
        conn.commit()
        conn.close()
    
    def get_performance_metrics(self, days: int = 30) -> Dict[str, Any]:
        """Get aggregated performance metrics"""
        conn = sqlite3.connect(self.db_path)
        
        # Date range
        start_date = datetime.now() - timedelta(days=days)
        
        # Query metrics
        query_df = pd.read_sql_query("""
            SELECT 
                AVG(response_time) as avg_response_time,
                AVG(num_sources) as avg_sources,
                AVG(answer_length) as avg_answer_length,
                COUNT(*) as total_queries,
                AVG(user_satisfaction) as avg_satisfaction,
                AVG(citation_accuracy) as avg_citation_accuracy,
                AVG(answer_quality_score) as avg_answer_quality
            FROM query_metrics 
            WHERE timestamp >= ?
        """, conn, params=(start_date,))
        
        # Response time trend
        trend_df = pd.read_sql_query("""
            SELECT 
                DATE(timestamp) as date,
                AVG(response_time) as avg_response_time,
                COUNT(*) as query_count
            FROM query_metrics 
            WHERE timestamp >= ?
            GROUP BY DATE(timestamp)
            ORDER BY date
        """, conn, params=(start_date,))
        
        # Query categories
        category_df = pd.read_sql_query("""
            SELECT 
                query_category,
                COUNT(*) as count,
                AVG(response_time) as avg_response_time
            FROM query_metrics 
            WHERE timestamp >= ?
            GROUP BY query_category
        """, conn, params=(start_date,))
        
        # System metrics
        system_df = pd.read_sql_query("""
            SELECT 
                metric_name,
                AVG(metric_value) as avg_value,
                MAX(metric_value) as max_value,
                MIN(metric_value) as min_value
            FROM system_metrics 
            WHERE timestamp >= ?
            GROUP BY metric_name
        """, conn, params=(start_date,))
        
        conn.close()
        
        return {
            "performance": query_df.to_dict('records')[0] if not query_df.empty else {},
            "trend": trend_df.to_dict('records'),
            "categories": category_df.to_dict('records'),
            "system": system_df.to_dict('records')
        }
    
    def get_kb_stats(self) -> Dict[str, Any]:
        """Get knowledge base statistics"""
        conn = sqlite3.connect(self.db_path)
        
        kb_df = pd.read_sql_query("""
            SELECT 
                total_chunks,
                total_sources,
                avg_chunk_size,
                last_updated
            FROM kb_metrics 
            ORDER BY timestamp DESC 
            LIMIT 1
        """, conn)
        
        conn.close()
        
        return kb_df.to_dict('records')[0] if not kb_df.empty else {}

class MetricsCalculator:
    """Calculate various evaluation metrics"""
    
    @staticmethod
    def calculate_citation_accuracy(sources: List[Dict], query: str) -> float:
        """Calculate citation accuracy based on relevance scores"""
        if not sources:
            return 0.0
        
        # Simple heuristic: average relevance score
        relevance_scores = [source.get('relevance_score', 0) for source in sources]
        return sum(relevance_scores) / len(relevance_scores)
    
    @staticmethod
    def calculate_answer_quality(answer: str, query: str) -> float:
        """Calculate answer quality based on length, completeness, etc."""
        if not answer:
            return 0.0
        
        # Simple heuristics for answer quality
        length_score = min(len(answer) / 500, 1.0)  # Prefer answers around 500 chars
        completeness_score = 1.0 if len(answer) > 100 else len(answer) / 100
        structure_score = 1.0 if any(char in answer for char in ['1.', '2.', '•', '-']) else 0.5
        
        return (length_score + completeness_score + structure_score) / 3
    
    @staticmethod
    def categorize_query(query: str) -> str:
        """Categorize query into predefined categories"""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ['indicator', 'sign', 'detect', 'identify']):
            return 'Detection'
        elif any(word in query_lower for word in ['prevent', 'protect', 'secure', 'defend']):
            return 'Prevention'
        elif any(word in query_lower for word in ['respond', 'handle', 'do if', 'what to do']):
            return 'Response'
        elif any(word in query_lower for word in ['train', 'educate', 'awareness', 'learn']):
            return 'Training'
        elif any(word in query_lower for word in ['report', 'contact', 'notify']):
            return 'Reporting'
        else:
            return 'General'

# Global metrics tracker instance
metrics_tracker = MetricsTracker()

def track_query_metrics(query: str, response_time: float, num_sources: int, 
                       answer: str, sources: List[Dict] = None):
    """Convenience function to track query metrics"""
    category = MetricsCalculator.categorize_query(query)
    
    # Calculate additional metrics
    citation_accuracy = 0.0
    if sources:
        citation_accuracy = MetricsCalculator.calculate_citation_accuracy(sources, query)
    
    answer_quality = MetricsCalculator.calculate_answer_quality(answer, query)
    
    # Track the query
    query_id = metrics_tracker.track_query(query, response_time, num_sources, answer, category)
    
    # Update with calculated metrics
    metrics_tracker.update_query_feedback(
        query_id, 
        citation_accuracy=citation_accuracy,
        answer_quality=answer_quality
    )
    
    return query_id

if __name__ == "__main__":
    # Test the metrics tracker
    tracker = MetricsTracker()
    
    # Track some sample metrics
    tracker.track_query("What are phishing indicators?", 1.2, 3, "Phishing indicators include...", "Detection")
    tracker.track_system_metric("memory_usage", 85.5, "gauge")
    tracker.track_kb_metrics(100, 5, 850.5)
    
    # Get performance metrics
    metrics = tracker.get_performance_metrics()
    print("Performance Metrics:", json.dumps(metrics, indent=2, default=str))


