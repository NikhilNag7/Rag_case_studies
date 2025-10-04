"""
PhishAware AI - RAG Pipeline
Combines Groq LLM with ChromaDB vector store for phishing detection
"""

import os
import logging
import time
from typing import List, Dict, Any
from pathlib import Path

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from groq import Groq
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from langchain.prompts import PromptTemplate
from langchain.chains import RetrievalQA

import config
from metrics_tracker import track_query_metrics

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PhishAwareRAG:
    def __init__(self):
        """Initialize the RAG pipeline with Groq and ChromaDB"""
        self.groq_api_key = config.GROQ_API_KEY
        self.chroma_path = config.CHROMA_DB_PATH
        self.collection_name = config.COLLECTION_NAME
        
        # Initialize components
        self._setup_llm()
        self._setup_embedder()
        self._setup_vector_store()
        self._setup_text_splitter()
        self._setup_prompt()
        
    def _setup_llm(self):
        """Set up Groq LLM"""
        try:
            self.groq_client = Groq(api_key=self.groq_api_key)
            logger.info(f"✅ Groq client initialized with model: {config.GROQ_MODEL}")
        except Exception as e:
            logger.error(f"❌ Failed to initialize Groq client: {e}")
            raise
    
    def _setup_embedder(self):
        """Set up sentence transformer for embeddings"""
        try:
            self.embedder = SentenceTransformer(config.EMBEDDING_MODEL)
            logger.info(f"✅ Embedder initialized: {config.EMBEDDING_MODEL}")
        except Exception as e:
            logger.error(f"❌ Failed to initialize embedder: {e}")
            raise
    
    def _setup_vector_store(self):
        """Set up ChromaDB vector store"""
        try:
            # Create directory if it doesn't exist
            os.makedirs(self.chroma_path, exist_ok=True)
            
            # Initialize ChromaDB client
            self.chroma_client = chromadb.PersistentClient(
                path=self.chroma_path,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Get or create collection
            try:
                self.collection = self.chroma_client.get_collection(
                    name=self.collection_name
                )
                logger.info(f"✅ Loaded existing collection: {self.collection_name}")
            except Exception:
                self.collection = self.chroma_client.create_collection(
                    name=self.collection_name,
                    metadata={"description": "Phishing detection knowledge base"}
                )
                logger.info(f"✅ Created new collection: {self.collection_name}")
                
        except Exception as e:
            logger.error(f"❌ Failed to setup ChromaDB: {e}")
            raise
    
    def _setup_text_splitter(self):
        """Set up text splitter for document chunking"""
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=config.CHUNK_SIZE,
            chunk_overlap=config.CHUNK_OVERLAP,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
        logger.info("✅ Text splitter configured")
    
    def _setup_prompt(self):
        """Set up prompt template for RAG responses"""
        self.prompt_template = PromptTemplate(
            input_variables=["context", "question"],
            template="""
You are PhishAware AI, an expert cybersecurity assistant specializing in phishing detection and prevention.

Context: {context}

Question: {question}

Instructions:
1. Provide accurate, helpful answers based on the context provided
2. Always cite your sources when referencing specific information
3. If the context doesn't contain enough information, say so clearly
4. Focus on practical, actionable advice for phishing detection
5. Maintain a professional, educational tone
6. Include specific indicators of phishing when relevant

Answer:"""
        )
        logger.info("✅ Prompt template configured")
    
    def add_documents(self, documents: List[str], metadata: List[Dict] = None):
        """Add documents to the knowledge base"""
        try:
            if metadata is None:
                metadata = [{"source": f"document_{i}"} for i in range(len(documents))]
            
            # Split documents into chunks
            all_chunks = []
            all_metadata = []
            
            for i, doc in enumerate(documents):
                chunks = self.text_splitter.split_text(doc)
                all_chunks.extend(chunks)
                
                # Add metadata for each chunk
                for j, chunk in enumerate(chunks):
                    chunk_metadata = {
                        **metadata[i],
                        "chunk_id": f"{i}_{j}",
                        "chunk_index": j,
                        "total_chunks": len(chunks)
                    }
                    all_metadata.append(chunk_metadata)
            
            # Generate embeddings
            embeddings = self.embedder.encode(all_chunks).tolist()
            
            # Add to ChromaDB
            ids = [f"chunk_{i}" for i in range(len(all_chunks))]
            
            self.collection.add(
                embeddings=embeddings,
                documents=all_chunks,
                metadatas=all_metadata,
                ids=ids
            )
            
            logger.info(f"✅ Added {len(all_chunks)} chunks to knowledge base")
            return len(all_chunks)
            
        except Exception as e:
            logger.error(f"❌ Failed to add documents: {e}")
            raise
    
    def query(self, question: str, top_k: int = None) -> Dict[str, Any]:
        """Query the knowledge base and generate response"""
        start_time = time.time()
        
        try:
            if top_k is None:
                top_k = config.TOP_K_RESULTS
            
            # Generate query embedding
            query_embedding = self.embedder.encode([question]).tolist()[0]
            
            # Search similar documents
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                include=["documents", "metadatas", "distances"]
            )
            
            # Extract results
            if results['documents'] and results['documents'][0]:
                documents = results['documents'][0]
                metadatas = results['metadatas'][0]
                distances = results['distances'][0]
                
                # Combine context
                context = "\n\n".join([
                    f"Source: {meta.get('source', 'Unknown')}\nContent: {doc}"
                    for doc, meta in zip(documents, metadatas)
                ])
                
                # Generate response using Groq
                prompt = self.prompt_template.format(
                    context=context,
                    question=question
                )
                
                response = self.groq_client.chat.completions.create(
                    messages=[
                        {"role": "user", "content": prompt}
                    ],
                    model=config.GROQ_MODEL,
                    temperature=0.1,
                    max_tokens=1000
                )
                response = response.choices[0].message.content
                
                # Prepare sources
                sources = [
                    {
                        "content": doc,
                        "metadata": meta,
                        "relevance_score": 1 - dist  # Convert distance to similarity
                    }
                    for doc, meta, dist in zip(documents, metadatas, distances)
                ]
                
                # Calculate response time
                response_time = time.time() - start_time
                
                # Track metrics
                query_id = track_query_metrics(question, response_time, len(documents), response, sources)
                
                return {
                    "answer": response,
                    "sources": sources,
                    "query": question,
                    "num_sources": len(documents),
                    "response_time": response_time,
                    "query_id": query_id
                }
            else:
                return {
                    "answer": "I don't have enough information in my knowledge base to answer this question accurately. Please try rephrasing your question or add more relevant documents to the knowledge base.",
                    "sources": [],
                    "query": question,
                    "num_sources": 0
                }
                
        except Exception as e:
            logger.error(f"❌ Query failed: {e}")
            return {
                "answer": f"Sorry, I encountered an error while processing your question: {str(e)}",
                "sources": [],
                "query": question,
                "num_sources": 0
            }
    
    def get_knowledge_base_stats(self) -> Dict[str, Any]:
        """Get statistics about the knowledge base"""
        try:
            count = self.collection.count()
            return {
                "total_chunks": count,
                "collection_name": self.collection_name,
                "embedding_model": config.EMBEDDING_MODEL,
                "llm_model": config.GROQ_MODEL
            }
        except Exception as e:
            logger.error(f"❌ Failed to get stats: {e}")
            return {"error": str(e)}

def main():
    """Test the RAG pipeline"""
    # Initialize RAG
    rag = PhishAwareRAG()
    
    # Add some sample documents
    sample_docs = [
        "Phishing is a cyber attack that uses disguised email as a weapon. The goal is to trick the email recipient into believing that the message is something they want or need.",
        "Common phishing indicators include: urgent requests for personal information, suspicious links, poor grammar and spelling, and unexpected attachments.",
        "NIST recommends implementing multi-factor authentication, regular security training, and email filtering to protect against phishing attacks."
    ]
    
    sample_metadata = [
        {"source": "NIST Cybersecurity Framework", "type": "guidance"},
        {"source": "CISA Phishing Guidance", "type": "indicators"},
        {"source": "OWASP Security Guidelines", "type": "prevention"}
    ]
    
    # Add documents
    rag.add_documents(sample_docs, sample_metadata)
    
    # Test query
    question = "What are the common indicators of phishing attacks?"
    result = rag.query(question)
    
    print("="*50)
    print("PHISHAWARE AI - RAG PIPELINE TEST")
    print("="*50)
    print(f"Question: {question}")
    print(f"Answer: {result['answer']}")
    print(f"Sources: {result['num_sources']}")
    print("="*50)
    
    # Get stats
    stats = rag.get_knowledge_base_stats()
    print(f"Knowledge Base Stats: {stats}")

if __name__ == "__main__":
    main()
