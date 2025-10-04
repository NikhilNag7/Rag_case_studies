#!/usr/bin/env python3
"""
PhishAware AI - Data Collection Script
Collects data from various sources for the RAG knowledge base
"""

import requests
import json
import os
import time
from datetime import datetime
from pathlib import Path
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataCollector:
    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'PhishAware AI Data Collector 1.0'
        })
    
    def collect_nist_documents(self):
        """Collect NIST cybersecurity documents"""
        logger.info("Collecting NIST documents...")
        
        nist_sources = [
            {
                "name": "NIST Cybersecurity Framework",
                "url": "https://www.nist.gov/cyberframework",
                "type": "web"
            },
            {
                "name": "NIST Special Publication 800-63B",
                "url": "https://pages.nist.gov/800-63-3/sp800-63b.html",
                "type": "web"
            }
        ]
        
        for source in nist_sources:
            try:
                response = self.session.get(source["url"])
                response.raise_for_status()
                
                # Save raw HTML
                file_path = self.data_dir / f"nist_{source['name'].lower().replace(' ', '_')}.html"
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(response.text)
                
                logger.info(f"Saved {source['name']} to {file_path}")
                
            except Exception as e:
                logger.error(f"Failed to collect {source['name']}: {e}")
    
    def collect_cisa_alerts(self):
        """Collect CISA alerts and advisories"""
        logger.info("Collecting CISA alerts...")
        
        try:
            # CISA RSS feed
            rss_url = "https://www.cisa.gov/news-events/cybersecurity-advisories/rss.xml"
            response = self.session.get(rss_url)
            response.raise_for_status()
            
            # Save RSS feed
            rss_path = self.data_dir / "cisa_alerts.rss"
            with open(rss_path, 'w', encoding='utf-8') as f:
                f.write(response.text)
            
            logger.info(f"Saved CISA alerts to {rss_path}")
            
        except Exception as e:
            logger.error(f"Failed to collect CISA alerts: {e}")
    
    def collect_owasp_resources(self):
        """Collect OWASP security resources"""
        logger.info("Collecting OWASP resources...")
        
        owasp_sources = [
            {
                "name": "OWASP Top 10",
                "url": "https://owasp.org/www-project-top-ten/",
                "type": "web"
            },
            {
                "name": "OWASP Testing Guide",
                "url": "https://owasp.org/www-project-web-security-testing-guide/",
                "type": "web"
            },
            {
                "name": "OWASP Cheat Sheets",
                "url": "https://cheatsheetseries.owasp.org/",
                "type": "web"
            }
        ]
        
        for source in owasp_sources:
            try:
                response = self.session.get(source["url"])
                response.raise_for_status()
                
                # Save raw HTML
                file_path = self.data_dir / f"owasp_{source['name'].lower().replace(' ', '_')}.html"
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(response.text)
                
                logger.info(f"Saved {source['name']} to {file_path}")
                
            except Exception as e:
                logger.error(f"Failed to collect {source['name']}: {e}")
    
    def collect_phishing_datasets(self):
        """Collect phishing datasets from various sources"""
        logger.info("Collecting phishing datasets...")
        
        # This would typically involve downloading from Hugging Face, Kaggle, etc.
        # For now, we'll create a placeholder structure
        
        datasets_info = {
            "phreshphish": {
                "source": "Hugging Face",
                "description": "Large-scale phishing website dataset",
                "url": "https://huggingface.co/datasets/phreshphish"
            },
            "fraud_r1": {
                "source": "Hugging Face", 
                "description": "Fraud detection benchmark",
                "url": "https://huggingface.co/datasets/fraud-r1"
            },
            "uci_phishing": {
                "source": "UCI ML Repository",
                "description": "Phishing websites dataset",
                "url": "https://archive.ics.uci.edu/dataset/327/phishing+websites"
            }
        }
        
        # Save dataset information
        datasets_path = self.data_dir / "datasets_info.json"
        with open(datasets_path, 'w') as f:
            json.dump(datasets_info, f, indent=2)
        
        logger.info(f"Saved dataset information to {datasets_path}")
    
    def collect_phish_tank_data(self):
        """Collect data from PhishTank API"""
        logger.info("Collecting PhishTank data...")
        
        try:
            # PhishTank API (requires registration)
            # For demo purposes, we'll create a placeholder
            phish_tank_data = {
                "source": "PhishTank",
                "description": "Community-verified phishing URLs",
                "api_url": "https://www.phishtank.com/api/",
                "note": "Requires API key registration"
            }
            
            phish_tank_path = self.data_dir / "phish_tank_info.json"
            with open(phish_tank_path, 'w') as f:
                json.dump(phish_tank_data, f, indent=2)
            
            logger.info(f"Saved PhishTank info to {phish_tank_path}")
            
        except Exception as e:
            logger.error(f"Failed to collect PhishTank data: {e}")
    
    def create_data_summary(self):
        """Create a summary of collected data"""
        logger.info("Creating data summary...")
        
        summary = {
            "collection_date": datetime.now().isoformat(),
            "data_directory": str(self.data_dir),
            "files_collected": [],
            "sources": {
                "nist": "NIST Cybersecurity Framework and related documents",
                "cisa": "CISA alerts and advisories",
                "owasp": "OWASP security resources and cheat sheets",
                "datasets": "Academic and research phishing datasets",
                "phish_tank": "Community-verified phishing URLs"
            }
        }
        
        # List collected files
        for file_path in self.data_dir.glob("*"):
            if file_path.is_file():
                summary["files_collected"].append({
                    "name": file_path.name,
                    "size": file_path.stat().st_size,
                    "modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
                })
        
        # Save summary
        summary_path = self.data_dir / "collection_summary.json"
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)
        
        logger.info(f"Data collection summary saved to {summary_path}")
        return summary
    
    def run_collection(self):
        """Run the complete data collection process"""
        logger.info("Starting data collection process...")
        
        try:
            # Collect from various sources
            self.collect_nist_documents()
            time.sleep(1)  # Be respectful to servers
            
            self.collect_cisa_alerts()
            time.sleep(1)
            
            self.collect_owasp_resources()
            time.sleep(1)
            
            self.collect_phishing_datasets()
            time.sleep(1)
            
            self.collect_phish_tank_data()
            
            # Create summary
            summary = self.create_data_summary()
            
            logger.info("Data collection completed successfully!")
            logger.info(f"Collected {len(summary['files_collected'])} files")
            
            return summary
            
        except Exception as e:
            logger.error(f"Data collection failed: {e}")
            raise

def main():
    """Main function to run data collection"""
    collector = DataCollector()
    
    try:
        summary = collector.run_collection()
        print("\n" + "="*50)
        print("DATA COLLECTION SUMMARY")
        print("="*50)
        print(f"Collection Date: {summary['collection_date']}")
        print(f"Data Directory: {summary['data_directory']}")
        print(f"Files Collected: {len(summary['files_collected'])}")
        print("\nFiles:")
        for file_info in summary['files_collected']:
            print(f"  - {file_info['name']} ({file_info['size']} bytes)")
        print("\nSources:")
        for source, description in summary['sources'].items():
            print(f"  - {source.upper()}: {description}")
        
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())

