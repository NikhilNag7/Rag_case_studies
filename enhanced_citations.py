"""
PhishAware AI - Enhanced Citation System with Google Search
Provides inline citations with real-time web search capabilities
"""

import requests
import json
import time
from typing import List, Dict, Any, Optional
import logging
from urllib.parse import urlencode, quote
import re

logger = logging.getLogger(__name__)

class GoogleSearchCitations:
    def __init__(self, api_key: str, search_engine_id: str):
        """Initialize Google Search API for enhanced citations"""
        self.api_key = api_key
        self.search_engine_id = search_engine_id
        self.base_url = "https://www.googleapis.com/customsearch/v1"
        
    def search_phishing_info(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        """Search for phishing-related information using Google Custom Search"""
        try:
            # Enhance query for phishing-specific results
            enhanced_query = f"{query} phishing cybersecurity NIST CISA OWASP"
            
            params = {
                'key': self.api_key,
                'cx': self.search_engine_id,
                'q': enhanced_query,
                'num': num_results,
                'safe': 'medium',
                'lr': 'lang_en',
                'cr': 'countryUS',
                'sort': 'date',  # Get recent results
                'fileType': 'pdf,pdf'  # Prefer PDF documents
            }
            
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            citations = []
            if 'items' in data:
                for item in data['items']:
                    citation = {
                        'title': item.get('title', ''),
                        'url': item.get('link', ''),
                        'snippet': item.get('snippet', ''),
                        'source': self._extract_domain(item.get('link', '')),
                        'relevance_score': self._calculate_relevance(item, query),
                        'is_authoritative': self._is_authoritative_source(item.get('link', '')),
                        'last_updated': item.get('formattedUrl', ''),
                        'type': self._classify_source_type(item.get('link', ''))
                    }
                    citations.append(citation)
            
            # Sort by relevance and authority
            citations.sort(key=lambda x: (x['is_authoritative'], x['relevance_score']), reverse=True)
            
            logger.info(f"✅ Found {len(citations)} web citations for query: {query}")
            return citations
            
        except Exception as e:
            logger.error(f"❌ Google Search API error: {e}")
            return []
    
    def _extract_domain(self, url: str) -> str:
        """Extract domain name from URL"""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            return parsed.netloc.replace('www.', '')
        except:
            return url
    
    def _calculate_relevance(self, item: Dict, query: str) -> float:
        """Calculate relevance score for search result"""
        title = item.get('title', '').lower()
        snippet = item.get('snippet', '').lower()
        query_lower = query.lower()
        
        # Keywords that indicate high relevance
        phishing_keywords = ['phishing', 'cybersecurity', 'security', 'email', 'attack', 'fraud']
        authority_keywords = ['nist', 'cisa', 'owasp', 'fbi', 'government', 'official']
        
        score = 0.0
        
        # Title relevance
        for keyword in phishing_keywords:
            if keyword in title:
                score += 0.3
            if keyword in snippet:
                score += 0.2
        
        # Authority relevance
        for keyword in authority_keywords:
            if keyword in title.lower():
                score += 0.4
            if keyword in snippet.lower():
                score += 0.3
        
        # Query match
        query_words = query_lower.split()
        for word in query_words:
            if word in title:
                score += 0.2
            if word in snippet:
                score += 0.1
        
        return min(score, 1.0)  # Cap at 1.0
    
    def _is_authoritative_source(self, url: str) -> bool:
        """Check if source is from authoritative cybersecurity organizations"""
        authoritative_domains = [
            'nist.gov', 'cisa.gov', 'owasp.org', 'fbi.gov',
            'sans.org', 'cert.org', 'us-cert.gov', 'ncsc.gov',
            'iso.org', 'ieee.org', 'acm.org', 'cisco.com',
            'microsoft.com', 'google.com', 'symantec.com'
        ]
        
        url_lower = url.lower()
        return any(domain in url_lower for domain in authoritative_domains)
    
    def _classify_source_type(self, url: str) -> str:
        """Classify the type of source"""
        url_lower = url.lower()
        
        if 'nist.gov' in url_lower:
            return 'NIST Framework'
        elif 'cisa.gov' in url_lower:
            return 'CISA Guidance'
        elif 'owasp.org' in url_lower:
            return 'OWASP Guidelines'
        elif 'fbi.gov' in url_lower:
            return 'FBI Advisory'
        elif 'sans.org' in url_lower:
            return 'SANS Research'
        elif '.edu' in url_lower:
            return 'Academic Research'
        elif '.gov' in url_lower:
            return 'Government Source'
        elif 'pdf' in url_lower:
            return 'Technical Document'
        else:
            return 'Web Article'

class EnhancedCitationGenerator:
    """Generate enhanced responses with inline citations"""
    
    def __init__(self, google_search: GoogleSearchCitations):
        self.google_search = google_search
    
    def generate_enhanced_response(self, query: str, rag_response: str, rag_sources: List[Dict]) -> Dict[str, Any]:
        """Generate response with inline citations from both RAG and web search"""
        
        # Get web citations
        web_citations = self.google_search.search_phishing_info(query, num_results=3)
        
        # Combine RAG and web sources
        all_sources = []
        
        # Add RAG sources
        for i, source in enumerate(rag_sources):
            all_sources.append({
                'id': f"RAG_{i+1}",
                'type': 'Knowledge Base',
                'title': f"Document: {source.get('metadata', {}).get('source', 'Unknown')}",
                'content': source.get('content', ''),
                'relevance_score': source.get('relevance_score', 0),
                'source': 'Internal Knowledge Base',
                'is_authoritative': True,
                'url': None
            })
        
        # Add web sources
        for i, citation in enumerate(web_citations):
            all_sources.append({
                'id': f"WEB_{i+1}",
                'type': citation['type'],
                'title': citation['title'],
                'content': citation['snippet'],
                'relevance_score': citation['relevance_score'],
                'source': citation['source'],
                'is_authoritative': citation['is_authoritative'],
                'url': citation['url']
            })
        
        # Sort all sources by relevance and authority
        all_sources.sort(key=lambda x: (x['is_authoritative'], x['relevance_score']), reverse=True)
        
        # Generate enhanced response with inline citations
        enhanced_response = self._add_inline_citations(rag_response, all_sources)
        
        return {
            'enhanced_answer': enhanced_response,
            'rag_sources': rag_sources,
            'web_citations': web_citations,
            'all_sources': all_sources,
            'total_sources': len(all_sources),
            'authoritative_sources': sum(1 for s in all_sources if s['is_authoritative']),
            'web_sources': len(web_citations),
            'rag_sources_count': len(rag_sources)
        }
    
    def _add_inline_citations(self, response: str, sources: List[Dict]) -> str:
        """Add inline citation markers to the response"""
        enhanced_response = response
        
        # Create citation mapping for clickable links
        citation_mapping = {}
        for i, source in enumerate(sources[:5]):  # Limit to top 5 sources
            if source.get('url'):
                citation_mapping[i+1] = {
                    'url': source['url'],
                    'title': source.get('title', 'Source'),
                    'source': source.get('source', 'Unknown')
                }
        
        # Add citations after key sentences with clickable links
        sentences = enhanced_response.split('. ')
        enhanced_sentences = []
        citation_count = 1
        
        for i, sentence in enumerate(sentences):
            enhanced_sentences.append(sentence)
            
            # Add citation markers for important sentences
            if (citation_count <= len(sources) and 
                self._is_important_sentence(sentence) and 
                citation_count in citation_mapping):
                
                citation_info = citation_mapping[citation_count]
                # Create clickable citation link with better styling
                clickable_citation = f'<a href="{citation_info["url"]}" target="_blank" style="color: #1976d2; text-decoration: none; background-color: #e3f2fd; padding: 2px 6px; border-radius: 4px; font-size: 0.85rem; font-weight: bold; margin: 0 2px; border: 1px solid #bbdefb;" title="{citation_info["title"]}">[{citation_count}]</a>'
                enhanced_sentences.append(f" {clickable_citation}")
                citation_count += 1
        
        enhanced_response = '. '.join(enhanced_sentences)
        
        return enhanced_response
    
    def _is_important_sentence(self, sentence: str) -> bool:
        """Determine if sentence contains important information that needs citation"""
        important_keywords = [
            'phishing', 'attack', 'security', 'prevent', 'detect',
            'indicator', 'threat', 'risk', 'vulnerability', 'protection',
            'authentication', 'training', 'awareness', 'incident'
        ]
        
        sentence_lower = sentence.lower()
        return any(keyword in sentence_lower for keyword in important_keywords)

class CitationFormatter:
    """Format citations for display in Streamlit"""
    
    @staticmethod
    def format_citation_list(sources: List[Dict]) -> str:
        """Format sources as a numbered list with links"""
        formatted = []
        
        for i, source in enumerate(sources, 1):
            if source.get('url'):
                # Web source with clickable link
                formatted.append(
                    f"**[{i}] {source['title']}**  \n"
                    f"*Source: {source['source']}* | "
                    f"*Type: {source['type']}* | "
                    f"*Relevance: {source['relevance_score']:.2f}*  \n"
                    f"🔗 [Read more]({source['url']})  \n"
                    f"{source.get('content', '')[:200]}..."
                )
            else:
                # RAG source
                formatted.append(
                    f"**[{i}] {source['title']}**  \n"
                    f"*Source: {source['source']}* | "
                    f"*Type: {source['type']}* | "
                    f"*Relevance: {source['relevance_score']:.2f}*  \n"
                    f"{source.get('content', '')[:200]}..."
                )
        
        return "\n\n".join(formatted)
    
    @staticmethod
    def format_authority_badge(is_authoritative: bool) -> str:
        """Format authority badge for display"""
        if is_authoritative:
            return "🛡️ **Authoritative Source**"
        else:
            return "🌐 **Web Source**"

# Example usage function
def demo_enhanced_citations():
    """Demo the enhanced citation system"""
    
    # You would replace these with your actual API keys
    API_KEY = "your_google_api_key"
    SEARCH_ENGINE_ID = "your_search_engine_id"
    
    # Initialize components
    google_search = GoogleSearchCitations(API_KEY, SEARCH_ENGINE_ID)
    citation_generator = EnhancedCitationGenerator(google_search)
    
    # Sample RAG response
    sample_rag_response = """
    Phishing attacks are a major cybersecurity threat. Common indicators include urgent requests for personal information, suspicious links, and poor grammar. Organizations should implement multi-factor authentication and regular security training to protect against these attacks.
    """
    
    sample_rag_sources = [
        {
            'content': 'Phishing indicators include urgent requests for personal information...',
            'metadata': {'source': 'NIST Cybersecurity Framework'},
            'relevance_score': 0.95
        }
    ]
    
    # Generate enhanced response
    result = citation_generator.generate_enhanced_response(
        query="What are phishing indicators?",
        rag_response=sample_rag_response,
        rag_sources=sample_rag_sources
    )
    
    print("Enhanced Response with Citations:")
    print(result['enhanced_answer'])
    print("\nSources:")
    print(CitationFormatter.format_citation_list(result['all_sources']))

if __name__ == "__main__":
    demo_enhanced_citations()
