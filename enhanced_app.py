"""
PhishAware AI - Enhanced Streamlit Interface with Google Search Citations
Advanced RAG-powered phishing detection assistant with inline citations
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import json
import time

from enhanced_rag_pipeline import EnhancedPhishAwareRAG
from enhanced_citations import CitationFormatter
from metrics_tracker import metrics_tracker
import config
import google_config
import re

# Page configuration
st.set_page_config(
    page_title="PhishAware AI - Enhanced",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for enhanced citations
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .citation-badge {
        background-color: #e3f2fd;
        border: 1px solid #2196f3;
        border-radius: 4px;
        padding: 2px 6px;
        font-size: 0.8rem;
        color: #1976d2;
        margin: 0 2px;
    }
    .authority-badge {
        background-color: #e8f5e8;
        border: 1px solid #4caf50;
        border-radius: 4px;
        padding: 2px 6px;
        font-size: 0.8rem;
        color: #2e7d32;
        margin: 0 2px;
    }
    .web-badge {
        background-color: #fff3e0;
        border: 1px solid #ff9800;
        border-radius: 4px;
        padding: 2px 6px;
        font-size: 0.8rem;
        color: #f57c00;
        margin: 0 2px;
    }
    .source-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
        margin: 0.5rem 0;
    }
    .web-source-card {
        background-color: #fff8e1;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ff9800;
        margin: 0.5rem 0;
    }
    .inline-citation {
        background-color: #e3f2fd;
        color: #1976d2;
        padding: 1px 4px;
        border-radius: 3px;
        font-size: 0.9rem;
        text-decoration: none;
    }
</style>
""", unsafe_allow_html=True)

def convert_citations_to_clickable(text: str, web_citations: list) -> str:
    """Convert plain text citations [1], [2] to clickable links"""
    if not web_citations:
        return text
    
    # Create mapping of citation numbers to URLs
    citation_mapping = {}
    for i, citation in enumerate(web_citations, 1):
        if citation.get('url'):
            citation_mapping[i] = {
                'url': citation['url'],
                'title': citation.get('title', 'Source'),
                'source': citation.get('source', 'Unknown')
            }
    
    # Replace [number] with clickable links
    def replace_citation(match):
        citation_num = int(match.group(1))
        if citation_num in citation_mapping:
            citation_info = citation_mapping[citation_num]
            return f'<a href="{citation_info["url"]}" target="_blank" style="color: #1976d2; text-decoration: none; background-color: #e3f2fd; padding: 2px 6px; border-radius: 4px; font-size: 0.85rem; font-weight: bold; margin: 0 2px; border: 1px solid #bbdefb;" title="{citation_info["title"]}">[{citation_num}]</a>'
        else:
            return match.group(0)  # Keep original if no URL found
    
    # Use regex to find and replace citations
    citation_pattern = r'\[(\d+)\]'
    return re.sub(citation_pattern, replace_citation, text)

@st.cache_resource
def load_enhanced_rag_pipeline():
    """Load and cache the enhanced RAG pipeline"""
    return EnhancedPhishAwareRAG(enable_web_citations=True)

# Performance optimization settings
PERFORMANCE_MODE = {
    "quick": {
        "top_k": 2,
        "web_citations": False,
        "max_tokens": 500
    },
    "balanced": {
        "top_k": 3,
        "web_citations": True,
        "max_tokens": 800
    },
    "comprehensive": {
        "top_k": 5,
        "web_citations": True,
        "max_tokens": 1200
    }
}

def display_header():
    """Display the enhanced header"""
    st.markdown('<div class="main-header">🛡️ PhishAware AI - Enhanced</div>', 
                unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; color: #666; margin-bottom: 2rem;">
        Intelligent RAG-Powered Phishing Detection Assistant with Web Citations<br>
        <small>Powered by Groq LLM + ChromaDB + Google Search API</small>
    </div>
    """, unsafe_allow_html=True)

def display_sidebar(rag):
    """Display sidebar with enhanced options"""
    with st.sidebar:
        # Enhanced query settings
        st.markdown("## ⚙️ Enhanced Settings")
        
        # Performance mode selection
        performance_mode = st.selectbox(
            "🚀 Performance Mode",
            ["quick", "balanced", "comprehensive"],
            index=1,
            format_func=lambda x: {
                "quick": "⚡ Quick (Fast responses)",
                "balanced": "⚖️ Balanced (Good speed + quality)",
                "comprehensive": "🔍 Comprehensive (Best quality)"
            }[x]
        )
        
        # Get settings from performance mode
        mode_settings = PERFORMANCE_MODE[performance_mode]
        
        # Override with manual settings
        override_settings = st.checkbox("Manual Override", value=False)
        
        if override_settings:
            top_k = st.slider("Number of Sources", 1, 10, mode_settings["top_k"])
            
            # Web citations toggle
            enable_web_citations = st.checkbox(
                "Enable Web Citations", 
                value=mode_settings["web_citations"],
                help="Include real-time web search results from authoritative sources"
            )
        else:
            top_k = mode_settings["top_k"]
            enable_web_citations = mode_settings["web_citations"]
        
        st.session_state.enable_web_citations = enable_web_citations
        
        # Performance info
        if performance_mode == "quick":
            st.info("⚡ **Quick Mode**: ~1-2s response time")
        elif performance_mode == "balanced":
            st.info("⚖️ **Balanced Mode**: ~2-4s response time")
        else:
            st.info("🔍 **Comprehensive Mode**: ~4-8s response time")
        
        # Citation display options
        citation_format = st.selectbox(
            "Citation Format",
            ["Numbered", "Inline", "Detailed"],
            help="How to display citations in the response"
        )
        st.session_state.citation_format = citation_format
        
        st.markdown("---")
        
        # Sample questions
        st.markdown("## 💡 Sample Questions")
        sample_questions = [
            "What are the latest phishing techniques in 2024?",
            "How can I protect my organization from spear phishing?",
            "What should I do if I receive a suspicious email?",
            "What are the current NIST recommendations for phishing prevention?",
            "How do I report a phishing attempt to authorities?"
        ]
        
        for question in sample_questions:
            if st.button(question, key=f"sample_{hash(question)}"):
                st.session_state.query_input = question
                st.rerun()

def display_enhanced_query_interface():
    """Display the enhanced query interface"""
    st.markdown('## 🔍 Ask a Question', unsafe_allow_html=True)
    
    # Query input
    query = st.text_area(
        "Enter your phishing-related question:",
        value=st.session_state.get("query_input", ""),
        height=100,
        placeholder="e.g., What are the latest phishing techniques in 2024?"
    )
    
    # Enhanced query options
    col1, col2 = st.columns(2)
    
    with col1:
        include_web_citations = st.checkbox(
            "Include web citations", 
            value=st.session_state.get("enable_web_citations", True)
        )
    
    with col2:
        if st.button("🔍 Search Web Only", help="Search only web sources, skip knowledge base"):
            if query.strip():
                st.session_state.web_only_query = query.strip()
                st.session_state.query_submitted = True
                st.rerun()
    
    # Query button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 Get Enhanced Answer", type="primary", use_container_width=True):
            if query.strip():
                st.session_state.current_query = query.strip()
                st.session_state.include_web_citations = include_web_citations
                st.session_state.query_submitted = True
                st.rerun()
            else:
                st.warning("Please enter a question!")

def display_enhanced_response(rag, query, top_k, include_web_citations):
    """Display the enhanced RAG response with citations"""
    if not st.session_state.get("query_submitted", False):
        return
    
    st.markdown('## 📋 Enhanced Response', unsafe_allow_html=True)
    
    # Show loading with enhanced message
    loading_message = "🔍 Searching knowledge base and generating response..."
    if include_web_citations:
        loading_message += "🌐 Including real-time web citations..."
    
    with st.spinner(loading_message):
        result = rag.query(query, top_k=top_k, include_web_citations=include_web_citations)
    
    # Display enhanced answer with inline citations
    st.markdown("### 🎯 Answer")
    
    # Process answer for inline citations
    answer = result["answer"]
    if include_web_citations and "<a href=" in answer:
        # Display answer with clickable citations (already formatted as HTML)
        st.markdown(answer, unsafe_allow_html=True)
    elif include_web_citations and "[" in answer and "]" in answer:
        # Convert plain text citations to clickable links
        answer_with_clickable_citations = convert_citations_to_clickable(answer, result.get('web_citations', []))
        st.markdown(answer_with_clickable_citations, unsafe_allow_html=True)
    else:
        st.markdown(answer)
    
    # Enhanced metrics display
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Sources", result["num_sources"])
    
    with col2:
        st.metric("Response Time", f"{result.get('response_time', 0):.2f}s")
    
    with col3:
        if include_web_citations:
            st.metric("Web Sources", result.get("web_sources_count", 0))
        else:
            st.metric("KB Sources", result.get("rag_sources_count", 0))
    
    with col4:
        st.metric("Authoritative", result.get("authoritative_sources", 0))
    
    # Enhanced sources display
    if result.get("all_sources") or result.get("sources"):
        sources = result.get("all_sources", result.get("sources", []))
        
        st.markdown("### 📚 Sources & Citations")
        
        # Citation type indicators
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if result.get("rag_sources_count", 0) > 0:
                st.markdown(f'<span class="citation-badge">📚 KB: {result.get("rag_sources_count", 0)}</span>', 
                           unsafe_allow_html=True)
        
        with col2:
            if result.get("web_sources_count", 0) > 0:
                st.markdown(f'<span class="web-badge">🌐 Web: {result.get("web_sources_count", 0)}</span>', 
                           unsafe_allow_html=True)
        
        with col3:
            if result.get("authoritative_sources", 0) > 0:
                st.markdown(f'<span class="authority-badge">🛡️ Auth: {result.get("authoritative_sources", 0)}</span>', 
                           unsafe_allow_html=True)
        
        # Display sources with enhanced formatting
        for i, source in enumerate(sources, 1):
            if source.get('url'):
                # Web source with clickable link
                title = source.get('title', 'Web Source')
                source_name = source.get('source', 'Unknown')
                with st.expander(f"🌐 [{i}] {title} - {source_name}"):
                    st.markdown(f"**Type:** {source.get('type', 'Unknown')}")
                    st.markdown(f"**Relevance:** {source.get('relevance_score', 0):.2f}")
                    st.markdown(f"**Content:** {source.get('content', '')}")
                    # Make the URL clickable with better styling
                    st.markdown(f"🔗 **[Read Full Source]({source['url']})**")
                    # Also show the URL for easy copying
                    st.markdown(f"**URL:** `{source['url']}`")
            else:
                # Knowledge base source
                with st.expander(f"📚 [{i}] {source.get('title', 'Knowledge Base')} - {source.get('source', 'Unknown')}"):
                    st.markdown(f"**Type:** {source.get('type', 'Knowledge Base')}")
                    st.markdown(f"**Relevance:** {source.get('relevance_score', 0):.2f}")
                    st.markdown(f"**Content:** {source.get('content', '')}")
    
    # Enhanced feedback section
    st.markdown("### 💭 Enhanced Feedback")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        satisfaction = st.slider("Rate this response (1-5)", 1, 5, 3, 
                               key=f"satisfaction_{hash(query)}")
    
    with col2:
        citation_quality = st.slider("Citation quality (1-5)", 1, 5, 3,
                                   key=f"citations_{hash(query)}")
    
    with col3:
        if st.button("Submit Feedback", key=f"feedback_{hash(query)}"):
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

def display_enhanced_metrics():
    """Display enhanced metrics dashboard"""
    st.markdown('## 📊 Enhanced Performance Metrics', unsafe_allow_html=True)
    
    try:
        metrics = metrics_tracker.get_performance_metrics(days=30)
        performance = metrics.get("performance", {})
        
        # Enhanced metrics cards
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            answer_rate = (performance.get("total_queries", 0) / max(performance.get("total_queries", 1), 1)) * 100
            st.metric("Answer Rate", f"{answer_rate:.1f}%")
        
        with col2:
            citation_accuracy = (performance.get("avg_citation_accuracy", 0) or 0) * 100
            st.metric("Citation Accuracy", f"{citation_accuracy:.1f}%")
        
        with col3:
            response_time = performance.get("avg_response_time", 0) or 0
            st.metric("Response Time", f"{response_time:.2f}s")
        
        with col4:
            satisfaction = performance.get("avg_satisfaction", 0) or 0
            st.metric("User Satisfaction", f"{satisfaction:.1f}/5")
        
        with col5:
            sources_per_query = performance.get("avg_sources", 0) or 0
            st.metric("Avg Sources", f"{sources_per_query:.1f}")
        
        # Enhanced charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 📈 Response Time Trend")
            trend_data = metrics.get("trend", [])
            if trend_data:
                trend_df = pd.DataFrame(trend_data)
                trend_df['date'] = pd.to_datetime(trend_df['date'])
                
                fig = px.line(
                    trend_df, 
                    x='date', 
                    y='avg_response_time',
                    title="Average Response Time Over Time",
                    labels={'date': 'Date', 'avg_response_time': 'Response Time (s)'}
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No trend data available yet.")
        
        with col2:
            st.markdown("#### 📊 Citation Sources")
            category_data = metrics.get("categories", [])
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
                st.info("No category data available yet.")
        
        # Citation quality metrics
        st.markdown("#### 🎯 Citation Quality Metrics")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Queries", performance.get("total_queries", 0))
        
        with col2:
            answer_length = performance.get('avg_answer_length', 0) or 0
            st.metric("Avg Answer Length", f"{answer_length:.0f} chars")
        
        with col3:
            avg_sources = performance.get('avg_sources', 0) or 0
            st.metric("Citation Coverage", f"{avg_sources:.1f} sources/query")
            
    except Exception as e:
        st.error(f"Error loading metrics: {e}")

def main():
    """Main enhanced Streamlit application"""
    # Initialize session state
    if "query_input" not in st.session_state:
        st.session_state.query_input = ""
    if "query_submitted" not in st.session_state:
        st.session_state.query_submitted = False
    if "enable_web_citations" not in st.session_state:
        st.session_state.enable_web_citations = True
    
    # Load enhanced RAG pipeline
    try:
        rag = load_enhanced_rag_pipeline()
    except Exception as e:
        st.error(f"Failed to load enhanced RAG pipeline: {e}")
        st.stop()
    
    # Display header
    display_header()
    
    # Display sidebar
    display_sidebar(rag)
    
    # Get settings
    top_k = st.session_state.get("top_k", config.TOP_K_RESULTS)
    enable_web_citations = st.session_state.get("enable_web_citations", True)
    
    # Main content tabs
    tab1, tab2, tab3, tab4 = st.tabs(["🔍 Enhanced Query", "📊 Metrics", "📚 Knowledge Base", "ℹ️ About"])
    
    with tab1:
        display_enhanced_query_interface()
        
        if st.session_state.get("query_submitted", False):
            display_enhanced_response(
                rag, 
                st.session_state.get("current_query", ""), 
                top_k, 
                enable_web_citations
            )
    
    with tab2:
        display_enhanced_metrics()
    
    with tab3:
        st.markdown("## 📚 Knowledge Base Viewer")
        try:
            collection = rag.collection
            count = collection.count()
            
            if count > 0:
                results = collection.get(limit=10)
                st.markdown(f"**Total Documents:** {count}")
                
                for i, (doc, metadata) in enumerate(zip(results['documents'], results['metadatas'])):
                    with st.expander(f"Document {i+1}: {metadata.get('source', 'Unknown Source')}"):
                        st.markdown(f"**Content:** {doc}")
                        st.markdown(f"**Metadata:** {metadata}")
            else:
                st.info("Knowledge base is empty. Add some documents to get started!")
                
        except Exception as e:
            st.error(f"Error loading knowledge base: {e}")
    
    with tab4:
        st.markdown("""
        ## About Enhanced PhishAware AI
        
        **Enhanced PhishAware AI** is an advanced RAG-powered assistant that combines:
        
        ### 🔧 Technology Stack
        - **LLM**: Groq (Llama 3.1 8B) for natural language generation
        - **Vector Store**: ChromaDB for semantic document retrieval
        - **Web Search**: Google Custom Search API for real-time citations
        - **Embeddings**: Sentence Transformers for semantic understanding
        - **Interface**: Streamlit with enhanced citation display
        
        ### 🌟 Enhanced Features
        - **Real-time Web Citations**: Current information from authoritative sources
        - **Inline Citations**: Numbered references in responses
        - **Source Verification**: Automatic authority detection
        - **Enhanced Metrics**: Comprehensive performance tracking
        - **User Feedback**: Multi-dimensional rating system
        
        ### 🛡️ Citation Sources
        - **NIST Cybersecurity Framework**
        - **CISA Phishing Guidance**
        - **OWASP Security Guidelines**
        - **Academic Research Papers**
        - **Government Advisories**
        - **Industry Best Practices**
        
        ### 📊 Evaluation Metrics
        - **Answer Quality**: Completeness and accuracy
        - **Citation Accuracy**: Relevance of sources
        - **Response Time**: System performance
        - **User Satisfaction**: Feedback-driven improvement
        - **Source Authority**: Credibility assessment
        
        ### 🔧 Configuration
        To enable web citations, configure your Google API keys in `google_config.py`:
        1. Get Google Custom Search API key
        2. Create a custom search engine
        3. Update the configuration file
        
        ### 👥 Team
        - **Bhuvan Palanikumar** - QA & Evaluation Lead
        - **Nikhil Nagaraja Char** - Head RAG Developer
        - **Shashank Krishnamurthy** - UI/UX Developer
        - **Thrupthi Bhojraj** - Knowledge Engineer
        """)

if __name__ == "__main__":
    main()
