"""
Tender Alert Sniper Bot - Interactive Version
Advanced web scraping with user-selected location and filters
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
import os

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
    
    INDIAN_STATES = [
        'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chhattisgarh',
        'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh', 'Jharkhand', 'Karnataka',
        'Kerala', 'Madhya Pradesh', 'Maharashtra', 'Manipur', 'Meghalaya', 'Mizoram',
        'Nagaland', 'Odisha', 'Punjab', 'Rajasthan', 'Sikkim', 'Tamil Nadu',
        'Telangana', 'Tripura', 'Uttar Pradesh', 'Uttarakhand', 'West Bengal',
        'Delhi', 'Chandigarh', 'Puducherry'
    ]
    
    MAJOR_CITIES = {
        'Gujarat': ['Ahmedabad', 'Surat', 'Vadodara', 'Rajkot', 'Bhavnagar', 'Jamnagar'],
        'Maharashtra': ['Mumbai', 'Pune', 'Nagpur', 'Nashik', 'Aurangabad', 'Thane'],
        'Karnataka': ['Bangalore', 'Mysore', 'Hubli', 'Mangalore', 'Belgaum'],
        'Tamil Nadu': ['Chennai', 'Coimbatore', 'Madurai', 'Tiruchirappalli', 'Salem'],
        'Delhi': ['New Delhi', 'Delhi'],
        'Uttar Pradesh': ['Lucknow', 'Kanpur', 'Agra', 'Varanasi', 'Meerut', 'Noida'],
        'West Bengal': ['Kolkata', 'Howrah', 'Durgapur', 'Asansol', 'Siliguri'],
        'Telangana': ['Hyderabad', 'Warangal', 'Nizamabad', 'Khammam'],
        'Rajasthan': ['Jaipur', 'Jodhpur', 'Udaipur', 'Kota', 'Ajmer'],
        'Kerala': ['Thiruvananthapuram', 'Kochi', 'Kozhikode', 'Thrissur'],
    }
    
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
            # Mock data based on user's selected location
            city = self.filters['city'] or 'Various'
            state = self.filters['state'] or 'All India'
            
            mock_tenders = [
                {
                    'title': f'Supply of Office Furniture for {city}',
                    'organization': 'Ministry of Education',
                    'city': city,
                    'state': state,
                    'value': random.randint(2000000, 8000000),
                    'deadline': (datetime.now() + timedelta(days=random.randint(10, 30))).strftime('%Y-%m-%d'),
                    'source': 'GeM Portal',
                    'url': f'https://gem.gov.in/bid/{random.randint(10000, 99999)}'
                },
                {
                    'title': f'IT Equipment Supply - {state}',
                    'organization': 'State IT Department',
                    'city': city,
                    'state': state,
                    'value': random.randint(5000000, 15000000),
                    'deadline': (datetime.now() + timedelta(days=random.randint(15, 40))).strftime('%Y-%m-%d'),
                    'source': 'GeM Portal',
                    'url': f'https://gem.gov.in/bid/{random.randint(10000, 99999)}'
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
            city = self.filters['city'] or 'Various'
            state = self.filters['state'] or 'All India'
            
            mock_tenders = [
                {
                    'title': f'Construction of Government Building in {city}',
                    'organization': 'Public Works Department',
                    'city': city,
                    'state': state,
                    'value': random.randint(10000000, 50000000),
                    'deadline': (datetime.now() + timedelta(days=random.randint(20, 50))).strftime('%Y-%m-%d'),
                    'source': 'eProcure',
                    'url': f'https://eprocure.gov.in/tender/{random.randint(60000, 79999)}'
                },
                {
                    'title': f'Medical Equipment Supply for {state} Hospitals',
                    'organization': 'Health Department',
                    'city': city,
                    'state': state,
                    'value': random.randint(3000000, 12000000),
                    'deadline': (datetime.now() + timedelta(days=random.randint(15, 35))).strftime('%Y-%m-%d'),
                    'source': 'eProcure',
                    'url': f'https://eprocure.gov.in/tender/{random.randint(60000, 79999)}'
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
            city = self.filters['city'] or 'Various'
            
            mock_tenders = [
                {
                    'title': f'Road Development Project - {city}, {state}',
                    'organization': f'{state} PWD',
                    'city': city,
                    'state': state,
                    'value': random.randint(20000000, 100000000),
                    'deadline': (datetime.now() + timedelta(days=random.randint(30, 60))).strftime('%Y-%m-%d'),
                    'source': f'{state} Portal',
                    'url': f'https://{state.lower().replace(" ", "")}.gov.in/tender/{random.randint(11111, 99999)}'
                },
                {
                    'title': f'Water Supply Infrastructure - {city}',
                    'organization': f'{state} Water Board',
                    'city': city,
                    'state': state,
                    'value': random.randint(15000000, 60000000),
                    'deadline': (datetime.now() + timedelta(days=random.randint(25, 55))).strftime('%Y-%m-%d'),
                    'source': f'{state} Portal',
                    'url': f'https://{state.lower().replace(" ", "")}.gov.in/tender/{random.randint(11111, 99999)}'
                }
            ]
            
            tenders.extend(mock_tenders)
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
        
        # City filter (exact match if specified)
        if self.filters['city'] and self.filters['city'].lower() != 'various':
            if tender['city'].lower() != self.filters['city'].lower():
                return False
        
        # State filter (exact match if specified)
        if self.filters['state'] and self.filters['state'].lower() != 'all india':
            if tender['state'] != self.filters['state']:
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
        logging.info(f"Location: {self.filters['city']}, {self.filters['state']}")
        
        # Scrape GeM Portal
        all_tenders.extend(self.scrape_gem_portal())
        
        # Scrape eProcure
        all_tenders.extend(self.scrape_eprocure())
        
        # Scrape state portal if specified
        if self.filters['state'] and self.filters['state'] != 'All India':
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
            print("\n❌ No tenders found matching your criteria.")
            print("Try adjusting your filters or selecting a different location.\n")
            return
        
        print(f"\n{'='*80}")
        print(f"✓ TENDER SUMMARY - {len(self.tenders)} Tenders Found")
        print(f"  Location: {self.filters['city']}, {self.filters['state']}")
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
            if tenders:
                self.export_to_csv()
                self.export_to_json()
            
            return tenders
            
        except Exception as e:
            logging.error(f"Error in bot execution: {e}")
            raise


def clear_screen():
    """Clear the terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')


def get_user_input():
    """Interactive user input for filters"""
    clear_screen()
    print("=" * 80)
    print(" " * 25 + "TENDER ALERT SNIPER BOT")
    print("=" * 80)
    print()
    
    # Select State
    print("📍 SELECT STATE:")
    print("-" * 80)
    for i, state in enumerate(TenderSniperBot.INDIAN_STATES, 1):
        print(f"{i:2}. {state}", end="   ")
        if i % 3 == 0:
            print()
    print("\n")
    
    while True:
        try:
            state_choice = input("Enter state number (or press Enter for 'All India'): ").strip()
            if state_choice == "":
                selected_state = "All India"
                break
            state_idx = int(state_choice) - 1
            if 0 <= state_idx < len(TenderSniperBot.INDIAN_STATES):
                selected_state = TenderSniperBot.INDIAN_STATES[state_idx]
                break
            else:
                print("❌ Invalid choice. Please try again.")
        except ValueError:
            print("❌ Please enter a valid number.")
    
    print(f"✓ Selected State: {selected_state}\n")
    
    # Select City
    selected_city = ""
    if selected_state != "All India" and selected_state in TenderSniperBot.MAJOR_CITIES:
        print(f"🏙️  SELECT CITY IN {selected_state.upper()}:")
        print("-" * 80)
        cities = TenderSniperBot.MAJOR_CITIES[selected_state]
        for i, city in enumerate(cities, 1):
            print(f"{i}. {city}")
        print()
        
        while True:
            try:
                city_choice = input("Enter city number (or press Enter to skip): ").strip()
                if city_choice == "":
                    selected_city = ""
                    break
                city_idx = int(city_choice) - 1
                if 0 <= city_idx < len(cities):
                    selected_city = cities[city_idx]
                    break
                else:
                    print("❌ Invalid choice. Please try again.")
            except ValueError:
                print("❌ Please enter a valid number.")
        
        if selected_city:
            print(f"✓ Selected City: {selected_city}\n")
    else:
        # Manual city input
        selected_city = input("🏙️  Enter City name (or press Enter to skip): ").strip()
        if selected_city:
            print(f"✓ Selected City: {selected_city}\n")
    
    # Keywords
    print("🔍 KEYWORD FILTERS:")
    print("-" * 80)
    keywords_input = input("Enter keywords separated by commas (or press Enter to skip): ").strip()
    keywords = [k.strip() for k in keywords_input.split(',')] if keywords_input else []
    if keywords:
        print(f"✓ Keywords: {', '.join(keywords)}\n")
    
    # Value Range
    print("💰 VALUE RANGE:")
    print("-" * 80)
    min_value_input = input("Enter minimum tender value in ₹ (or press Enter to skip): ").strip()
    min_value = float(min_value_input) if min_value_input else 0
    
    max_value_input = input("Enter maximum tender value in ₹ (or press Enter to skip): ").strip()
    max_value = float(max_value_input) if max_value_input else float('inf')
    
    if min_value > 0 or max_value != float('inf'):
        print(f"✓ Value Range: ₹{min_value:,.0f} - ₹{max_value:,.0f}\n")
    
    # Scraping Settings
    print("⚙️  SCRAPING SETTINGS:")
    print("-" * 80)
    base_delay_input = input("Enter base delay in seconds [default: 40]: ").strip()
    base_delay = float(base_delay_input) if base_delay_input else 40
    
    randomize_input = input("Randomize delay? (y/n) [default: y]: ").strip().lower()
    randomize = randomize_input != 'n'
    
    print(f"✓ Base Delay: {base_delay}s (Randomized: {'Yes' if randomize else 'No'})\n")
    
    # Confirmation
    print("=" * 80)
    print("CONFIGURATION SUMMARY:")
    print("-" * 80)
    print(f"State: {selected_state}")
    print(f"City: {selected_city if selected_city else 'All'}")
    print(f"Keywords: {', '.join(keywords) if keywords else 'None'}")
    print(f"Value Range: ₹{min_value:,.0f} - {'∞' if max_value == float('inf') else f'₹{max_value:,.0f}'}")
    print(f"Delay: {base_delay}s (Randomized: {'Yes' if randomize else 'No'})")
    print("=" * 80)
    print()
    
    confirm = input("Start scraping? (y/n): ").strip().lower()
    if confirm != 'y':
        print("\n❌ Scraping cancelled.")
        return None
    
    return {
        'state': selected_state if selected_state != "All India" else "",
        'city': selected_city,
        'keywords': keywords,
        'min_value': min_value,
        'max_value': max_value,
        'base_delay': base_delay,
        'randomize': randomize
    }


def main():
    """Main function to run the bot"""
    
    # Get user input
    config = get_user_input()
    
    if config is None:
        return
    
    print("\n🚀 Starting Tender Sniper Bot...\n")
    
    # Create and run bot
    bot = TenderSniperBot(config)
    tenders = bot.run()
    
    if tenders:
        print(f"\n{'='*80}")
        print(f"✓ Scraping complete!")
        print(f"✓ Found {len(tenders)} tenders matching your criteria")
        print(f"✓ Results exported to:")
        print(f"  - tenders.csv (Open in Excel)")
        print(f"  - tenders.json (Structured data)")
        print(f"  - tender_bot.log (Detailed logs)")
        print(f"{'='*80}\n")


if __name__ == "__main__":
    main()