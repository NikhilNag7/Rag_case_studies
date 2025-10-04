# PhishAware AI - Quick Start Guide

## 🚀 Getting Started with Data Collection

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Data Collection
```bash
python data_collector.py
```

This will create a `data/` directory with:
- NIST cybersecurity documents
- CISA alerts and advisories  
- OWASP security resources
- Phishing dataset information
- Collection summary

### 3. Manual Data Sources

#### Official Documents (Download Manually)
- **NIST Cybersecurity Framework**: https://www.nist.gov/cyberframework
- **CISA Phishing Guidance**: https://www.cisa.gov/resources-tools/services/phishing-guidance
- **OWASP Top 10**: https://owasp.org/www-project-top-ten/
- **OWASP Testing Guide**: https://owasp.org/www-project-web-security-testing-guide/

#### Academic Datasets (Download from Hugging Face)
```python
from datasets import load_dataset

# PhreshPhish Dataset
phreshphish = load_dataset("phreshphish")

# Fraud-R1 Benchmark  
fraud_r1 = load_dataset("fraud-r1")
```

#### Real-time APIs
- **PhishTank**: https://www.phishtank.com/api/ (requires registration)
- **OpenPhish**: https://openphish.com/ (commercial)
- **CISA RSS**: https://www.cisa.gov/news-events/cybersecurity-advisories/rss.xml

### 4. Data Processing Pipeline

#### Step 1: Convert PDFs to Text
```python
import pdfplumber

def pdf_to_text(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        text = ""
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text
```

#### Step 2: Chunk Documents
```python
from langchain.text_splitter import RecursiveCharacterTextSplitter

def chunk_documents(text, chunk_size=1000, chunk_overlap=200):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    return splitter.split_text(text)
```

#### Step 3: Create Vector Store
```python
import chromadb
from sentence_transformers import SentenceTransformer

def create_vector_store(chunks):
    # Initialize ChromaDB
    client = chromadb.Client()
    collection = client.create_collection("phishing_knowledge")
    
    # Generate embeddings
    model = SentenceTransformer('all-MiniLM-L6-v2')
    embeddings = model.encode(chunks)
    
    # Add to collection
    collection.add(
        embeddings=embeddings.tolist(),
        documents=chunks,
        ids=[f"chunk_{i}" for i in range(len(chunks))]
    )
    
    return collection
```

### 5. Next Steps

1. **Run the data collector** to get initial data
2. **Download official PDFs** manually from government sites
3. **Set up Hugging Face datasets** for academic data
4. **Configure API keys** for real-time sources
5. **Process and chunk** all collected data
6. **Create vector store** for RAG pipeline

### 6. Troubleshooting

#### Common Issues
- **Rate limiting**: Add delays between requests
- **PDF parsing errors**: Try different PDF libraries
- **API authentication**: Check API key requirements
- **Memory issues**: Process data in batches

#### Getting Help
- Check the `data_collection_plan.md` for detailed information
- Review error logs in the console output
- Ensure all dependencies are installed correctly

### 7. Data Quality Checklist

- [ ] All official documents downloaded
- [ ] Academic datasets accessible
- [ ] API connections working
- [ ] Data properly chunked
- [ ] Vector store created
- [ ] Metadata preserved
- [ ] Source attribution maintained

---

**Note**: This is a starting point. You'll need to customize the data collection based on your specific requirements and available resources.


