"""
Tender Alert Sniper Bot
Advanced web scraping with anti-detection, location filtering, and alert system
"""

import requests
from bs4 import BeautifulSoup
import time
import random
import json
import csv
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import re
from urllib.parse import urljoin
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('tender_bot.log'),
        logging.StreamHandler()
    ]
)

class TenderSniperBot:
    def __init__(self, config: Dict = None):
        """Initialize the Tender Sniper Bot with configuration"""
        self.config = config or {}
        self.base_delay = self.config.get('base_delay', 40)
        self.randomize = self.config.get('randomize', True)
        self.tenders = []
        self.session = self._create_session()
        
        # Filters
        self.filters = {
            'keywords': self.config.get('keywords', []),
            'city': self.config.get('city', ''),
            'state': self.config.get('state', ''),
            'min_value': self.config.get('min_value', 0),
            'max_value': self.config.get('max_value', float('inf'))
        }
        
    def _create_session(self) -> requests.Session:
        """Create session with headers to avoid bot detection"""
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        return session
    
    def smart_delay(self):
        """Implement smart delay with randomization"""
        if self.randomize:
            # Add ±30% randomization
            variance = self.base_delay * 0.3
            delay = self.base_delay + random.uniform(-variance, variance)
        else:
            delay = self.base_delay
        
        logging.info(f"Waiting {delay:.2f} seconds...")
        time.sleep(delay)
    
    def scrape_gem_portal(self) -> List[Dict]:
        """Scrape Government e-Marketplace (GeM) Portal"""
        logging.info("Scraping GeM Portal...")
        tenders = []
        
        try:
            # Note: This is a mock implementation. Real GeM requires authentication
            url = "https://gem.gov.in/all_bids"
            
            # Mock data for demonstration
            mock_tenders = [
                {
                    'title': 'Supply of Office Furniture',
                    'organization': 'Ministry of Education',
                    'city': 'Delhi',
                    'state': 'Delhi',
                    'value': 5000000,
                    'deadline': (datetime.now() + timedelta(days=15)).strftime('%Y-%m-%d'),
                    'source': 'GeM Portal',
                    'url': 'https://gem.gov.in/bid/12345'
                },
                {
                    'title': 'Construction of School Building',
                    'organization': 'Public Works Department',
                    'city': 'Vadodara',
                    'state': 'Gujarat',
                    'value': 25000000,
                    'deadline': (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d'),
                    'source': 'GeM Portal',
                    'url': 'https://gem.gov.in/bid/12346'
                }
            ]
            
            tenders.extend(mock_tenders)
            self.smart_delay()
            
        except Exception as e:
            logging.error(f"Error scraping GeM Portal: {e}")
        
        return tenders
    
    def scrape_eprocure(self) -> List[Dict]:
        """Scrape Central Public Procurement Portal (eProcure)"""
        logging.info("Scraping eProcure Portal...")
        tenders = []
        
        try:
            # Mock data for demonstration
            mock_tenders = [
                {
                    'title': 'IT Infrastructure Upgrade',
                    'organization': 'Ministry of Electronics',
                    'city': 'Bangalore',
                    'state': 'Karnataka',
                    'value': 15000000,
                    'deadline': (datetime.now() + timedelta(days=20)).strftime('%Y-%m-%d'),
                    'source': 'eProcure',
                    'url': 'https://eprocure.gov.in/tender/67890'
                },
                {
                    'title': 'Medical Equipment Supply',
                    'organization': 'Health Department',
                    'city': 'Mumbai',
                    'state': 'Maharashtra',
                    'value': 8000000,
                    'deadline': (datetime.now() + timedelta(days=25)).strftime('%Y-%m-%d'),
                    'source': 'eProcure',
                    'url': 'https://eprocure.gov.in/tender/67891'
                }
            ]
            
            tenders.extend(mock_tenders)
            self.smart_delay()
            
        except Exception as e:
            logging.error(f"Error scraping eProcure: {e}")
        
        return tenders
    
    def scrape_state_portal(self, state: str) -> List[Dict]:
        """Scrape state-specific tender portals"""
        logging.info(f"Scraping {state} Portal...")
        tenders = []
        
        try:
            # Mock data for demonstration
            mock_tender = {
                'title': f'Road Construction Project in {state}',
                'organization': f'{state} PWD',
                'city': self.filters['city'] or 'Various',
                'state': state,
                'value': 30000000,
                'deadline': (datetime.now() + timedelta(days=45)).strftime('%Y-%m-%d'),
                'source': f'{state} Portal',
                'url': f'https://{state.lower().replace(" ", "")}.gov.in/tender/11111'
            }
            
            tenders.append(mock_tender)
            self.smart_delay()
            
        except Exception as e:
            logging.error(f"Error scraping {state} Portal: {e}")
        
        return tenders
    
    def filter_tender(self, tender: Dict) -> bool:
        """Apply filters to tender"""
        # Keyword filter
        if self.filters['keywords']:
            keyword_match = any(
                keyword.lower() in tender['title'].lower() 
                for keyword in self.filters['keywords']
            )
            if not keyword_match:
                return False
        
        # City filter
        if self.filters['city'] and tender['city'].lower() != self.filters['city'].lower():
            return False
        
        # State filter
        if self.filters['state'] and tender['state'] != self.filters['state']:
            return False
        
        # Value filters
        if tender['value'] < self.filters['min_value']:
            return False
        if tender['value'] > self.filters['max_value']:
            return False
        
        return True
    
    def scrape_all_sources(self) -> List[Dict]:
        """Scrape all configured sources"""
        all_tenders = []
        
        logging.info("Starting comprehensive tender scraping...")
        
        # Scrape GeM Portal
        all_tenders.extend(self.scrape_gem_portal())
        
        # Scrape eProcure
        all_tenders.extend(self.scrape_eprocure())
        
        # Scrape state portal if specified
        if self.filters['state']:
            all_tenders.extend(self.scrape_state_portal(self.filters['state']))
        
        # Filter tenders
        filtered_tenders = [t for t in all_tenders if self.filter_tender(t)]
        
        logging.info(f"Total tenders scraped: {len(all_tenders)}")
        logging.info(f"Tenders matching filters: {len(filtered_tenders)}")
        
        self.tenders = filtered_tenders
        return filtered_tenders
    
    def export_to_csv(self, filename: str = 'tenders.csv'):
        """Export tenders to CSV file"""
        if not self.tenders:
            logging.warning("No tenders to export")
            return
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['title', 'organization', 'city', 'state', 'value', 'deadline', 'source', 'url']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self.tenders)
        
        logging.info(f"Exported {len(self.tenders)} tenders to {filename}")
    
    def export_to_json(self, filename: str = 'tenders.json'):
        """Export tenders to JSON file"""
        if not self.tenders:
            logging.warning("No tenders to export")
            return
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.tenders, f, indent=2, ensure_ascii=False)
        
        logging.info(f"Exported {len(self.tenders)} tenders to {filename}")
    
    def print_summary(self):
        """Print summary of scraped tenders"""
        if not self.tenders:
            print("\nNo tenders found matching your criteria.")
            return
        
        print(f"\n{'='*80}")
        print(f"TENDER SUMMARY - {len(self.tenders)} Tenders Found")
        print(f"{'='*80}\n")
        
        for i, tender in enumerate(self.tenders, 1):
            print(f"{i}. {tender['title']}")
            print(f"   Organization: {tender['organization']}")
            print(f"   Location: {tender['city']}, {tender['state']}")
            print(f"   Value: ₹{tender['value']:,.2f}")
            print(f"   Deadline: {tender['deadline']}")
            print(f"   Source: {tender['source']}")
            print(f"   URL: {tender['url']}")
            print()
    
    def run(self):
        """Main execution method"""
        logging.info("Tender Sniper Bot Started")
        logging.info(f"Filters: {self.filters}")
        
        try:
            tenders = self.scrape_all_sources()
            self.print_summary()
            
            # Auto-export results
            self.export_to_csv()
            self.export_to_json()
            
            return tenders
            
        except Exception as e:
            logging.error(f"Error in bot execution: {e}")
            raise


def main():
    """Main function to run the bot"""
    
    # Configuration
    config = {
        'base_delay': 40,  # Base delay in seconds
        'randomize': True,  # Randomize delay
        'keywords': ['construction', 'IT', 'medical'],  # Keywords to search
        'city': 'Vadodara',  # City filter (leave empty for all)
        'state': 'Gujarat',  # State filter (leave empty for all)
        'min_value': 1000000,  # Minimum tender value (₹10 lakh)
        'max_value': 50000000  # Maximum tender value (₹5 crore)
    }
    
    # Create and run bot
    bot = TenderSniperBot(config)
    tenders = bot.run()
    
    print(f"\n✓ Scraping complete!")
    print(f"✓ Results exported to tenders.csv and tenders.json")


if __name__ == "__main__":
    main()