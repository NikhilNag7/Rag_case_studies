"""
PhishAware AI - Configuration Settings
"""

import os

# API Keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "your_groq_api_key_here")

# Vector Store Settings
CHROMA_DB_PATH = "./chroma_db"
COLLECTION_NAME = "phishing_knowledge"

# RAG Settings
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
TOP_K_RESULTS = 5

# Model Settings
GROQ_MODEL = "llama-3.1-8b-instant"  # Fast and efficient
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Data Settings
DATA_DIR = "./data"
PROCESSED_DATA_DIR = "./processed_data"

# Streamlit Settings
PAGE_TITLE = "PhishAware AI"
PAGE_ICON = "🛡️"

# Evaluation Settings
EVALUATION_METRICS = [
    "answerability",
    "reliability", 
    "citation_accuracy",
    "safety_compliance"
]

