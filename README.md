# PhishAware AI - RAG Project

A Retrieval-Augmented Generation (RAG) system for phishing awareness and detection.

## Features

- Enhanced RAG pipeline with citation tracking
- Metrics tracking and evaluation
- Streamlit web interface
- ChromaDB vector storage
- Groq LLM integration

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Configuration

Create a `.env` file in the project root with your API keys:

```bash
GROQ_API_KEY=your_actual_groq_api_key_here
GOOGLE_API_KEY=your_actual_google_api_key_here
GOOGLE_SEARCH_ENGINE_ID=your_search_engine_id_here
```

**Note**: See `GOOGLE_API_SETUP.md` for detailed instructions on setting up Google Custom Search API.

### 3. Run the Application

For the basic app:
```bash
streamlit run app.py
```

For the enhanced app with metrics:
```bash
streamlit run enhanced_app.py
```

## Project Structure

- `app.py` - Basic Streamlit application
- `enhanced_app.py` - Enhanced app with metrics tracking
- `rag_pipeline.py` - Basic RAG pipeline
- `enhanced_rag_pipeline.py` - Enhanced RAG pipeline with citations
- `metrics_tracker.py` - Metrics tracking and evaluation
- `config.py` - Configuration settings
- `requirements.txt` - Python dependencies

## Documentation

- `QUICK_START.md` - Quick start guide
- `GOOGLE_API_SETUP.md` - Google API setup instructions
- `METRICS_EXPLANATION.md` - Metrics explanation
- `data_collection_plan.md` - Data collection strategy

## Security Note

Never commit API keys or sensitive information to version control. Use environment variables for all sensitive configuration.
