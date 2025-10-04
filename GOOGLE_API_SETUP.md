# 🔍 Google Search API Setup Guide

## **Enhanced Citations with Google Custom Search**

This guide will help you set up Google Custom Search API to enable **real-time web citations** in your PhishAware AI system.

---

## **🎯 What This Adds to Your System**

### **Enhanced Features:**
- ✅ **Real-time web search** for current information
- ✅ **Inline citations** with clickable links
- ✅ **Authoritative source detection** (NIST, CISA, OWASP, etc.)
- ✅ **Source verification** and credibility scoring
- ✅ **Dynamic knowledge updates** beyond static documents

### **Citation Types:**
- 🛡️ **NIST Framework** - Official cybersecurity guidelines
- 🇺🇸 **CISA Guidance** - Government cybersecurity advice
- 🔒 **OWASP Guidelines** - Web application security
- 🚨 **FBI Advisories** - Law enforcement alerts
- 🎓 **Academic Research** - University studies
- 🌐 **Industry Reports** - Technology company insights

---

## **📋 Step-by-Step Setup**

### **Step 1: Create Google Cloud Project**

1. **Go to Google Cloud Console**
   - Visit: https://console.developers.google.com/
   - Sign in with your Google account

2. **Create a New Project**
   - Click "Select a project" → "New Project"
   - Name: `PhishAware AI` (or your preferred name)
   - Click "Create"

3. **Enable Custom Search API**
   - In the project dashboard, go to "APIs & Services" → "Library"
   - Search for "Custom Search API"
   - Click "Enable"

### **Step 2: Create API Credentials**

1. **Go to Credentials**
   - Navigate to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "API Key"

2. **Configure API Key**
   - Copy the generated API key
   - (Optional) Restrict the key to Custom Search API for security

3. **Save Your API Key**
   - Keep this key secure - you'll need it for configuration

### **Step 3: Create Custom Search Engine**

1. **Go to Custom Search**
   - Visit: https://cse.google.com/cse/
   - Click "Add" to create a new search engine

2. **Configure Search Engine**
   - **Sites to search**: Leave blank for web-wide search
   - **Name**: `PhishAware AI Citations`
   - **Language**: English
   - Click "Create"

3. **Get Search Engine ID**
   - In your search engine settings, find "Search engine ID"
   - Copy this ID - you'll need it for configuration

4. **Configure Search Settings**
   - Go to "Setup" → "Basics"
   - Enable "Image search" (optional)
   - Set "Safe search" to "Moderate"
   - Save changes

### **Step 4: Configure Your Application**

1. **Update Configuration File**
   ```python
   # In google_config.py, replace these values:
   GOOGLE_API_KEY = "your_actual_api_key_here"
   GOOGLE_SEARCH_ENGINE_ID = "your_actual_search_engine_id_here"
   ```

2. **Install Required Dependencies**
   ```bash
   pip install requests
   ```

3. **Test the Configuration**
   ```bash
   python enhanced_citations.py
   ```

---

## **🔧 Configuration Options**

### **Search Settings**
```python
SEARCH_SETTINGS = {
    'num_results': 5,           # Number of results to fetch
    'safe_search': 'medium',    # Safe search level
    'language': 'en',           # Search language
    'country': 'US',            # Country bias
    'file_types': ['pdf'],      # Prefer PDF documents
    'sort_by': 'date'           # Sort by recency
}
```

### **Authoritative Sources**
The system automatically identifies authoritative sources:
- **Government**: nist.gov, cisa.gov, fbi.gov
- **Cybersecurity**: owasp.org, sans.org, cert.org
- **Academic**: .edu domains
- **Industry**: microsoft.com, google.com, cisco.com

### **Citation Types**
```python
CITATION_TYPES = {
    'NIST Framework': {'domains': ['nist.gov'], 'priority': 1},
    'CISA Guidance': {'domains': ['cisa.gov'], 'priority': 1},
    'OWASP Guidelines': {'domains': ['owasp.org'], 'priority': 1},
    'Academic Research': {'domains': ['.edu'], 'priority': 2},
    # ... more types
}
```

---

## **🚀 Usage Examples**

### **Basic Usage**
```python
from enhanced_rag_pipeline import EnhancedPhishAwareRAG

# Initialize with web citations enabled
rag = EnhancedPhishAwareRAG(enable_web_citations=True)

# Query with enhanced citations
result = rag.query("What are the latest phishing techniques in 2024?")
print(result['answer'])  # Includes inline citations [1], [2], etc.
print(result['web_citations'])  # List of web sources with URLs
```

### **Citation Display**
```python
# Enhanced response includes:
{
    'answer': 'Phishing techniques include... [1] [2]',
    'web_citations': [
        {
            'title': 'NIST Cybersecurity Framework',
            'url': 'https://nist.gov/...',
            'relevance_score': 0.95,
            'is_authoritative': True
        }
    ],
    'all_sources': [...],  # Combined RAG + web sources
    'authoritative_sources': 3,
    'web_sources_count': 5
}
```

---

## **📊 Enhanced Metrics**

### **New Metrics Tracked:**
- **Web Sources Count**: Number of web citations included
- **Authoritative Sources**: Count of verified authoritative sources
- **Citation Quality**: Relevance scores for web sources
- **Source Types**: Distribution of citation types
- **Response Enhancement**: Impact of web citations on answer quality

### **Dashboard Features:**
- **Real-time citation tracking**
- **Source authority indicators**
- **Citation quality metrics**
- **Web vs. Knowledge Base source comparison**

---

## **🔒 Security Considerations**

### **API Key Security**
- **Restrict API Key**: Limit to Custom Search API only
- **Environment Variables**: Store keys in environment variables
- **Rate Limiting**: Google allows 100 queries/day (free tier)
- **Cost Monitoring**: Monitor usage to avoid unexpected charges

### **Search Safety**
- **Safe Search**: Enabled by default (moderate level)
- **Content Filtering**: Automatic filtering of inappropriate content
- **Source Verification**: Only authoritative sources are prioritized

---

## **💰 Cost Information**

### **Google Custom Search API**
- **Free Tier**: 100 queries per day
- **Paid Tier**: $5 per 1,000 queries
- **Monthly Limit**: Free tier resets monthly

### **Cost Optimization**
- **Caching**: Results are cached to reduce API calls
- **Smart Queries**: Only search when web citations are requested
- **Source Prioritization**: Focus on authoritative sources first

---

## **🛠️ Troubleshooting**

### **Common Issues**

1. **"API Key Invalid"**
   - Check if API key is correctly copied
   - Verify the key is enabled for Custom Search API

2. **"Search Engine ID Invalid"**
   - Verify the search engine ID is correct
   - Ensure the search engine is properly configured

3. **"No Results Found"**
   - Check if search engine is configured for web-wide search
   - Verify the search terms are appropriate

4. **"Rate Limit Exceeded"**
   - You've exceeded the daily quota
   - Wait for the quota to reset or upgrade to paid tier

### **Debug Mode**
```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Test search functionality
from enhanced_citations import GoogleSearchCitations
search = GoogleSearchCitations(api_key, search_engine_id)
results = search.search_phishing_info("phishing indicators")
print(f"Found {len(results)} results")
```

---

## **📈 Performance Optimization**

### **Caching Strategy**
- **Query Caching**: Cache search results for repeated queries
- **Source Caching**: Cache authoritative source information
- **Response Caching**: Cache enhanced responses

### **Query Optimization**
- **Query Enhancement**: Add relevant keywords automatically
- **Source Filtering**: Prioritize authoritative sources
- **Result Limiting**: Limit results to most relevant sources

---

## **🎯 Next Steps**

### **After Setup:**
1. **Test the System**: Run a few queries to verify everything works
2. **Monitor Usage**: Check Google Cloud Console for API usage
3. **Customize Sources**: Add more authoritative domains if needed
4. **Optimize Queries**: Adjust search parameters based on results
5. **User Feedback**: Collect feedback on citation quality

### **Advanced Features:**
- **Custom Search Engines**: Create specialized search engines for different topics
- **API Integration**: Integrate with other cybersecurity APIs
- **Machine Learning**: Use ML to improve source relevance scoring
- **Real-time Updates**: Set up automated knowledge base updates

---

## **✅ Verification Checklist**

- [ ] Google Cloud project created
- [ ] Custom Search API enabled
- [ ] API key generated and secured
- [ ] Custom search engine created
- [ ] Search engine ID obtained
- [ ] Configuration file updated
- [ ] Dependencies installed
- [ ] Test query executed successfully
- [ ] Citations displayed correctly
- [ ] Metrics tracking working

---

**🎉 Once configured, your PhishAware AI will have real-time web citations with inline references to authoritative sources!**

This transforms your system from a static knowledge base into a **dynamic, current, and comprehensively cited** cybersecurity assistant.


