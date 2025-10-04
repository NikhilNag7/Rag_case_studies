"""
PhishAware AI - Streamlit Interface
RAG-powered phishing detection assistant
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import json
import time

from rag_pipeline import PhishAwareRAG
from metrics_tracker import metrics_tracker
import config

# Page configuration
st.set_page_config(
    page_title=config.PAGE_TITLE,
    page_icon=config.PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2e8b57;
        margin-top: 1rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .source-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
        margin: 0.5rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_rag_pipeline():
    """Load and cache the RAG pipeline"""
    return PhishAwareRAG()

def display_header():
    """Display the main header"""
    st.markdown(f'<div class="main-header">{config.PAGE_ICON} {config.PAGE_TITLE}</div>', 
                unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; color: #666; margin-bottom: 2rem;">
        Intelligent RAG-Powered Phishing Detection Assistant<br>
        <small>Powered by Groq LLM + ChromaDB Vector Store</small>
    </div>
    """, unsafe_allow_html=True)

def display_sidebar(rag):
    """Display sidebar with knowledge base info and controls"""
    with st.sidebar:
        st.markdown("## 🛡️ Knowledge Base")
        
        # Knowledge base stats
        try:
            stats = rag.get_knowledge_base_stats()
            st.metric("Total Chunks", stats.get("total_chunks", 0))
            st.metric("LLM Model", config.GROQ_MODEL)
            st.metric("Embedding Model", config.EMBEDDING_MODEL.split("/")[-1])
        except Exception as e:
            st.error(f"Error loading stats: {e}")
        
        st.markdown("---")
        
        # Query settings
        st.markdown("## ⚙️ Query Settings")
        top_k = st.slider("Number of Sources", 1, 10, config.TOP_K_RESULTS)
        
        # Sample questions
        st.markdown("## 💡 Sample Questions")
        sample_questions = [
            "What are the common indicators of phishing attacks?",
            "How can I protect my organization from phishing?",
            "What should I do if I receive a suspicious email?",
            "What are the latest phishing techniques?",
            "How do I report a phishing attempt?"
        ]
        
        for question in sample_questions:
            if st.button(question, key=f"sample_{hash(question)}"):
                st.session_state.query_input = question
                st.rerun()
        
        st.markdown("---")
        
        # Knowledge base management
        st.markdown("## 📚 Knowledge Base")
        if st.button("🔄 Refresh Knowledge Base"):
            st.cache_resource.clear()
            st.rerun()

def display_query_interface():
    """Display the main query interface"""
    st.markdown('<div class="sub-header">🔍 Ask a Question</div>', unsafe_allow_html=True)
    
    # Query input
    query = st.text_area(
        "Enter your phishing-related question:",
        value=st.session_state.get("query_input", ""),
        height=100,
        placeholder="e.g., What are the common indicators of phishing attacks?"
    )
    
    # Query button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 Get Answer", type="primary", use_container_width=True):
            if query.strip():
                st.session_state.current_query = query.strip()
                st.session_state.query_submitted = True
                st.rerun()
            else:
                st.warning("Please enter a question!")

def display_response(rag, query, top_k):
    """Display the RAG response"""
    if not st.session_state.get("query_submitted", False):
        return
    
    st.markdown('<div class="sub-header">📋 Response</div>', unsafe_allow_html=True)
    
    # Show loading
    with st.spinner("🔍 Searching knowledge base and generating response..."):
        result = rag.query(query, top_k=top_k)
    
    # Display answer
    st.markdown("### 🎯 Answer")
    st.markdown(result["answer"])
    
    # Display sources
    if result["sources"]:
        st.markdown("### 📚 Sources")
        for i, source in enumerate(result["sources"], 1):
            with st.expander(f"Source {i} (Relevance: {source['relevance_score']:.2f})"):
                st.markdown(f"**Content:** {source['content']}")
                st.markdown(f"**Metadata:** {source['metadata']}")
    
    # Response metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Sources Found", result["num_sources"])
    with col2:
        st.metric("Response Time", f"{result.get('response_time', 0):.2f}s")
    with col3:
        st.metric("Answer Length", f"{len(result['answer'])} chars")
    
    # User feedback section
    st.markdown("### 💭 Feedback")
    col1, col2 = st.columns(2)
    
    with col1:
        satisfaction = st.slider("Rate this response (1-5)", 1, 5, 3, key=f"satisfaction_{hash(query)}")
    
    with col2:
        if st.button("Submit Feedback", key=f"feedback_{hash(query)}"):
            # Track user feedback
            try:
                metrics_tracker.update_query_feedback(
                    st.session_state.get("last_query_id", 0),
                    user_satisfaction=satisfaction
                )
                st.success("Thank you for your feedback!")
            except Exception as e:
                st.error(f"Error saving feedback: {e}")
    
    # Store query ID for feedback tracking
    st.session_state.last_query_id = result.get("query_id", 0)

def display_metrics_dashboard():
    """Display performance metrics dashboard"""
    st.markdown('<div class="sub-header">📊 Performance Metrics</div>', unsafe_allow_html=True)
    
    # Get real metrics from database
    try:
        metrics = metrics_tracker.get_performance_metrics(days=30)
        performance = metrics.get("performance", {})
        trend_data = metrics.get("trend", [])
        category_data = metrics.get("categories", [])
        
        # Display key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            answer_rate = (performance.get("total_queries", 0) / max(performance.get("total_queries", 1), 1)) * 100
            st.metric("Answer Rate", f"{answer_rate:.1f}%", "Real-time")
        
        with col2:
            citation_accuracy = performance.get("avg_citation_accuracy", 0) * 100
            st.metric("Citation Accuracy", f"{citation_accuracy:.1f}%", "Real-time")
        
        with col3:
            response_time = performance.get("avg_response_time", 0)
            st.metric("Response Time", f"{response_time:.2f}s", "Real-time")
        
        with col4:
            satisfaction = performance.get("avg_satisfaction", 0)
            st.metric("User Satisfaction", f"{satisfaction:.1f}/5", "Real-time")
        
        # Performance charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Response Time Trend")
            if trend_data:
                trend_df = pd.DataFrame(trend_data)
                trend_df['date'] = pd.to_datetime(trend_df['date'])
                
                fig = px.line(
                    trend_df, 
                    x='date', 
                    y='avg_response_time',
                    title="Average Response Time (seconds)",
                    labels={'date': 'Date', 'avg_response_time': 'Response Time (s)'}
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No trend data available yet. Start asking questions to see metrics!")
        
        with col2:
            st.markdown("#### Query Categories")
            if category_data:
                category_df = pd.DataFrame(category_data)
                
                fig = px.pie(
                    category_df,
                    values='count', 
                    names='query_category',
                    title="Query Distribution by Category"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No category data available yet. Start asking questions to see metrics!")
        
        # Additional metrics
        st.markdown("#### Detailed Performance")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Queries", performance.get("total_queries", 0))
        with col2:
            st.metric("Avg Sources per Query", f"{performance.get('avg_sources', 0):.1f}")
        with col3:
            st.metric("Avg Answer Length", f"{performance.get('avg_answer_length', 0):.0f} chars")
            
    except Exception as e:
        st.error(f"Error loading metrics: {e}")
        st.info("This is normal for first-time setup. Metrics will appear after you start asking questions.")

def display_knowledge_base_viewer(rag):
    """Display knowledge base contents"""
    st.markdown('<div class="sub-header">📚 Knowledge Base Viewer</div>', unsafe_allow_html=True)
    
    try:
        # Get collection info
        collection = rag.collection
        count = collection.count()
        
        if count > 0:
            # Get sample documents
            results = collection.get(limit=10)
            
            st.markdown(f"**Total Documents:** {count}")
            st.markdown("**Sample Documents:**")
            
            for i, (doc, metadata) in enumerate(zip(results['documents'], results['metadatas'])):
                with st.expander(f"Document {i+1}: {metadata.get('source', 'Unknown Source')}"):
                    st.markdown(f"**Content:** {doc}")
                    st.markdown(f"**Metadata:** {metadata}")
        else:
            st.info("Knowledge base is empty. Add some documents to get started!")
            
    except Exception as e:
        st.error(f"Error loading knowledge base: {e}")

def main():
    """Main Streamlit application"""
    # Initialize session state
    if "query_input" not in st.session_state:
        st.session_state.query_input = ""
    if "query_submitted" not in st.session_state:
        st.session_state.query_submitted = False
    
    # Load RAG pipeline
    try:
        rag = load_rag_pipeline()
    except Exception as e:
        st.error(f"Failed to load RAG pipeline: {e}")
        st.stop()
    
    # Display header
    display_header()
    
    # Display sidebar
    display_sidebar(rag)
    
    # Get sidebar settings
    top_k = st.session_state.get("top_k", config.TOP_K_RESULTS)
    
    # Main content tabs
    tab1, tab2, tab3, tab4 = st.tabs(["🔍 Query", "📊 Metrics", "📚 Knowledge Base", "ℹ️ About"])
    
    with tab1:
        display_query_interface()
        
        if st.session_state.get("query_submitted", False):
            display_response(rag, st.session_state.get("current_query", ""), top_k)
    
    with tab2:
        display_metrics_dashboard()
    
    with tab3:
        display_knowledge_base_viewer(rag)
    
    with tab4:
        st.markdown("""
        ## About PhishAware AI
        
        **PhishAware AI** is an intelligent RAG-powered assistant designed to help individuals and organizations 
        identify, evaluate, and respond to phishing threats.
        
        ### Features
        - 🤖 **AI-Powered Responses**: Uses Groq LLM for accurate, context-aware answers
        - 🔍 **Intelligent Search**: ChromaDB vector store for semantic document retrieval
        - 📚 **Authoritative Sources**: Curated knowledge from NIST, CISA, and OWASP
        - 📊 **Performance Metrics**: Real-time evaluation of system performance
        - 🛡️ **Security Focus**: Specialized in phishing detection and prevention
        
        ### Technology Stack
        - **LLM**: Groq (Llama 3.1 8B)
        - **Vector Store**: ChromaDB
        - **Embeddings**: Sentence Transformers
        - **Framework**: LangChain
        - **Interface**: Streamlit
        
        ### Team
        - **Bhuvan Palanikumar** - QA & Evaluation Lead
        - **Nikhil Nagaraja Char** - Head RAG Developer
        - **Shashank Krishnamurthy** - UI/UX Developer
        - **Thrupthi Bhojraj** - Knowledge Engineer
        
        ### Contact
        For questions or support, please contact the development team.
        """)

if __name__ == "__main__":
    main()
