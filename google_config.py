"""
PhishAware AI - Google Search API Configuration
Configuration for enhanced citation system with Google Custom Search
"""

# Google Custom Search API Configuration
# To get these keys:
# 1. Go to https://console.developers.google.com/
# 2. Create a new project or select existing one
# 3. Enable "Custom Search API"
# 4. Create credentials (API Key)
# 5. Go to https://cse.google.com/cse/
# 6. Create a custom search engine
# 7. Get the Search Engine ID

# Your actual API credentials
import os
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "your_google_api_key_here")
GOOGLE_SEARCH_ENGINE_ID = os.getenv("GOOGLE_SEARCH_ENGINE_ID", "your_search_engine_id_here")

# Search Configuration
SEARCH_SETTINGS = {
    'num_results': 5,  # Number of web results to fetch
    'safe_search': 'medium',  # Safe search level
    'language': 'en',  # Search language
    'country': 'US',  # Country bias
    'file_types': ['pdf'],  # Prefer PDF documents
    'sort_by': 'date'  # Sort by recency
}

# Authoritative Sources Configuration
AUTHORITATIVE_DOMAINS = [
    # Government Agencies
    'nist.gov', 'cisa.gov', 'fbi.gov', 'us-cert.gov', 'ncsc.gov',
    
    # Cybersecurity Organizations
    'owasp.org', 'sans.org', 'cert.org', 'cisecurity.org',
    
    # Academic Institutions
    'mit.edu', 'stanford.edu', 'cmu.edu', 'berkeley.edu',
    
    # Technology Companies
    'microsoft.com', 'google.com', 'cisco.com', 'symantec.com',
    'crowdstrike.com', 'paloaltonetworks.com',
    
    # Standards Organizations
    'iso.org', 'ieee.org', 'acm.org', 'ietf.org',
    
    # Security Vendors
    'fireeye.com', 'mandiant.com', 'proofpoint.com', 'mimecast.com'
]

# Citation Types Configuration
CITATION_TYPES = {
    'NIST Framework': {
        'domains': ['nist.gov'],
        'priority': 1,
        'icon': '🛡️',
        'description': 'NIST Cybersecurity Framework'
    },
    'CISA Guidance': {
        'domains': ['cisa.gov'],
        'priority': 1,
        'icon': '🇺🇸',
        'description': 'CISA Cybersecurity Guidance'
    },
    'OWASP Guidelines': {
        'domains': ['owasp.org'],
        'priority': 1,
        'icon': '🔒',
        'description': 'OWASP Security Guidelines'
    },
    'FBI Advisory': {
        'domains': ['fbi.gov'],
        'priority': 1,
        'icon': '🚨',
        'description': 'FBI Cybersecurity Advisory'
    },
    'Academic Research': {
        'domains': ['.edu'],
        'priority': 2,
        'icon': '🎓',
        'description': 'Academic Research'
    },
    'Government Source': {
        'domains': ['.gov'],
        'priority': 2,
        'icon': '🏛️',
        'description': 'Government Source'
    },
    'Technical Document': {
        'domains': [],
        'priority': 3,
        'icon': '📄',
        'description': 'Technical Document'
    },
    'Web Article': {
        'domains': [],
        'priority': 4,
        'icon': '🌐',
        'description': 'Web Article'
    }
}

# Enhanced Citation Settings
CITATION_SETTINGS = {
    'max_inline_citations': 5,  # Maximum number of inline citations
    'min_relevance_score': 0.3,  # Minimum relevance score for citations
    'prefer_authoritative': True,  # Prefer authoritative sources
    'include_web_sources': True,  # Include web search results
    'include_rag_sources': True,  # Include RAG knowledge base sources
    'citation_format': 'numbered',  # Citation format: 'numbered', 'linked', 'inline'
    'show_relevance_scores': True,  # Show relevance scores in citations
    'show_source_types': True,  # Show source type badges
    'max_snippet_length': 200,  # Maximum length of citation snippets
}

# Search Query Enhancement
QUERY_ENHANCEMENT = {
    'add_phishing_keywords': True,  # Add phishing-related keywords
    'add_authority_keywords': True,  # Add authority source keywords
    'add_year_filter': True,  # Add recent year filter
    'add_file_type_filter': True,  # Prefer PDF documents
    'remove_common_words': True,  # Remove common stop words
}

# Phishing-specific keywords for query enhancement
PHISHING_KEYWORDS = [
    'phishing', 'cybersecurity', 'security', 'email security',
    'social engineering', 'fraud', 'malware', 'ransomware',
    'threat intelligence', 'incident response', 'security awareness'
]

# Authority keywords for query enhancement
AUTHORITY_KEYWORDS = [
    'NIST', 'CISA', 'OWASP', 'FBI', 'government', 'official',
    'framework', 'guidelines', 'standards', 'best practices',
    'advisory', 'alert', 'bulletin', 'report'
]
