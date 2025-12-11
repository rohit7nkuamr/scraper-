"""
Tender Alert Sniper Bot - Government Contractor Solution
For GeM & eProcure Tender Tracking with WhatsApp Alerts
"""

import json
import sqlite3
from datetime import datetime, timedelta
from typing import List, Dict
import re

# ==================== DATABASE SETUP ====================
class TenderDatabase:
    def __init__(self, db_name='tender_sniper.db'):
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.create_tables()
    
    def create_tables(self):
        cursor = self.conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT UNIQUE NOT NULL,
                email TEXT,
                subscription_plan TEXT DEFAULT 'premium',
                subscription_start DATE,
                subscription_end DATE,
                active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Keywords table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS keywords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                keyword TEXT NOT NULL,
                category TEXT,
                location TEXT,
                min_value INTEGER,
                max_value INTEGER,
                active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Tenders table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tenders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tender_id TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                organization TEXT,
                source TEXT,
                category TEXT,
                location TEXT,
                value INTEGER,
                publish_date DATE,
                deadline DATE,
                bid_number TEXT,
                url TEXT,
                status TEXT DEFAULT 'active',
                scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Alerts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                tender_id INTEGER,
                keyword_id INTEGER,
                sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                delivery_status TEXT DEFAULT 'pending',
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (tender_id) REFERENCES tenders (id),
                FOREIGN KEY (keyword_id) REFERENCES keywords (id)
            )
        ''')
        
        self.conn.commit()
    
    def add_user(self, name, phone, email=None):
        cursor = self.conn.cursor()
        subscription_start = datetime.now()
        subscription_end = subscription_start + timedelta(days=30)
        
        cursor.execute('''
            INSERT INTO users (name, phone, email, subscription_start, subscription_end)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, phone, email, subscription_start, subscription_end))
        
        self.conn.commit()
        return cursor.lastrowid
    
    def add_keyword(self, user_id, keyword, category=None, location=None, min_value=200000, max_value=2000000):
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO keywords (user_id, keyword, category, location, min_value, max_value)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, keyword, category, location, min_value, max_value))
        
        self.conn.commit()
        return cursor.lastrowid
    
    def add_tender(self, tender_data):
        cursor = self.conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO tenders (tender_id, title, description, organization, source, 
                                    category, location, value, publish_date, deadline, 
                                    bid_number, url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                tender_data['tender_id'],
                tender_data['title'],
                tender_data.get('description', ''),
                tender_data['organization'],
                tender_data['source'],
                tender_data['category'],
                tender_data['location'],
                tender_data['value'],
                tender_data['publish_date'],
                tender_data['deadline'],
                tender_data.get('bid_number', ''),
                tender_data.get('url', '')
            ))
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            return None  # Tender already exists
    
    def get_active_users(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT id, name, phone, subscription_end 
            FROM users 
            WHERE active = 1 AND subscription_end >= date('now')
        ''')
        return cursor.fetchall()
    
    def get_user_keywords(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT id, keyword, category, location, min_value, max_value
            FROM keywords
            WHERE user_id = ? AND active = 1
        ''', (user_id,))
        return cursor.fetchall()
    
    def get_recent_tenders(self, days=7):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM tenders
            WHERE publish_date >= date('now', '-' || ? || ' days')
            AND status = 'active'
            ORDER BY publish_date DESC
        ''', (days,))
        return cursor.fetchall()
    
    def log_alert(self, user_id, tender_id, keyword_id):
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO alerts (user_id, tender_id, keyword_id, delivery_status)
            VALUES (?, ?, ?, 'sent')
        ''', (user_id, tender_id, keyword_id))
        self.conn.commit()
        return cursor.lastrowid


# ==================== TENDER SCRAPER ====================
class TenderScraper:
    """
    Simulated scraper for GeM and eProcure portals
    In production, you would use Selenium or BeautifulSoup with actual portal URLs
    """
    
    @staticmethod
    def scrape_gem_portal():
        """Scrape GeM Portal for tenders"""
        # Simulated GeM data
        return [
            {
                'tender_id': 'GEM/2025/B/4523891',
                'title': 'Electrical Maintenance Work - Pune Municipal Corporation',
                'description': 'Annual electrical maintenance contract for all PMC buildings',
                'organization': 'Pune Municipal Corporation',
                'source': 'GeM',
                'category': 'Electrical',
                'location': 'Pune',
                'value': 450000,
                'publish_date': '2025-12-10',
                'deadline': '2025-12-17',
                'bid_number': 'PMC/EL/2025/001',
                'url': 'https://gem.gov.in/tender/4523891'
            },
            {
                'tender_id': 'GEM/2025/B/4523892',
                'title': 'CCTV Installation - Mumbai Police Headquarters',
                'description': 'Supply and installation of 200 CCTV cameras',
                'organization': 'Mumbai Police',
                'source': 'GeM',
                'category': 'Civil',
                'location': 'Mumbai',
                'value': 1850000,
                'publish_date': '2025-12-10',
                'deadline': '2025-12-20',
                'bid_number': 'MP/CCTV/2025/045',
                'url': 'https://gem.gov.in/tender/4523892'
            },
            {
                'tender_id': 'GEM/2025/B/4523893',
                'title': 'Road Repair and Maintenance - Nagpur',
                'description': 'Repair of internal roads in Zone 3',
                'organization': 'Nagpur Municipal Corporation',
                'source': 'GeM',
                'category': 'Civil',
                'location': 'Nagpur',
                'value': 680000,
                'publish_date': '2025-12-09',
                'deadline': '2025-12-16',
                'bid_number': 'NMC/ROAD/2025/089',
                'url': 'https://gem.gov.in/tender/4523893'
            }
        ]
    
    @staticmethod
    def scrape_eprocure_portal():
        """Scrape eProcure Portal for tenders"""
        return [
            {
                'tender_id': 'EP/2025/T/8934',
                'title': 'Electrical Wiring Work - Pune Collector Office',
                'description': 'Complete rewiring of collector office building',
                'organization': 'Pune District Collectorate',
                'source': 'eProcure',
                'category': 'Electrical',
                'location': 'Pune',
                'value': 520000,
                'publish_date': '2025-12-10',
                'deadline': '2025-12-18',
                'bid_number': 'PDC/EL/2025/012',
                'url': 'https://eprocure.gov.in/tender/8934'
            },
            {
                'tender_id': 'EP/2025/T/8935',
                'title': 'Building Maintenance - Mumbai Port Trust',
                'description': 'Annual maintenance contract for port buildings',
                'organization': 'Mumbai Port Trust',
                'source': 'eProcure',
                'category': 'Maintenance',
                'location': 'Mumbai',
                'value': 1250000,
                'publish_date': '2025-12-09',
                'deadline': '2025-12-19',
                'bid_number': 'MPT/MAINT/2025/067',
                'url': 'https://eprocure.gov.in/tender/8935'
            }
        ]
    
    @staticmethod
    def scrape_all():
        """Scrape all portals"""
        tenders = []
        tenders.extend(TenderScraper.scrape_gem_portal())
        tenders.extend(TenderScraper.scrape_eprocure_portal())
        return tenders


# ==================== MATCHING ENGINE ====================
class MatchingEngine:
    @staticmethod
    def match_tender_to_keywords(tender, keywords):
        """Match a tender against user keywords"""
        matches = []
        
        tender_text = f"{tender['title']} {tender['description']} {tender['category']} {tender['location']}".lower()
        
        for keyword_data in keywords:
            keyword_id, keyword, category, location, min_value, max_value = keyword_data
            
            # Check keyword match
            keyword_match = keyword.lower() in tender_text
            
            # Check category match (if specified)
            category_match = (category is None or 
                            category.lower() == tender['category'].lower())
            
            # Check location match (if specified)
            location_match = (location is None or 
                            location.lower() in tender['location'].lower())
            
            # Check value range
            value_match = min_value <= tender['value'] <= max_value
            
            if keyword_match and category_match and location_match and value_match:
                matches.append(keyword_id)
        
        return matches


# ==================== WHATSAPP ALERT SYSTEM ====================
class WhatsAppAlertSystem:
    """
    WhatsApp Integration using Twilio API or WhatsApp Business API
    For demo purposes, we'll simulate the messages
    """
    
    @staticmethod
    def send_alert(phone, tender, keyword):
        """Send WhatsApp alert to user"""
        
        # Calculate days left
        deadline = datetime.strptime(tender['deadline'], '%Y-%m-%d')
        days_left = (deadline - datetime.now()).days
        
        # Format value in lakhs
        value_lakhs = tender['value'] / 100000
        
        # Create message
        message = f"""
🎯 *NEW TENDER ALERT!*

📋 *{tender['title']}*

🏢 Organization: {tender['organization']}
📍 Location: {tender['location']}
💰 Value: ₹{value_lakhs:.2f}L
📅 Deadline: {tender['deadline']} ({days_left} days left)
🔖 Bid No: {tender['bid_number']}
🌐 Portal: {tender['source']}

🔗 Link: {tender['url']}

⚡ Matched Keyword: "{keyword}"

⏰ Don't miss this opportunity!
        """.strip()
        
        # In production, use Twilio:
        # client = TwilioClient(account_sid, auth_token)
        # message = client.messages.create(
        #     from_='whatsapp:+14155238886',
        #     body=message,
        #     to=f'whatsapp:{phone}'
        # )
        
        print(f"\n{'='*60}")
        print(f"WhatsApp Alert to: {phone}")
        print(f"{'='*60}")
        print(message)
        print(f"{'='*60}\n")
        
        return True


# ==================== MAIN BOT ENGINE ====================
class TenderSniperBot:
    def __init__(self):
        self.db = TenderDatabase()
        self.scraper = TenderScraper()
        self.matcher = MatchingEngine()
        self.whatsapp = WhatsAppAlertSystem()
    
    def run_daily_scan(self):
        """Main function to run daily tender scan"""
        print("\n🚀 Starting Tender Sniper Bot - Daily Scan")
        print(f"⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        # 1. Scrape all portals
        print("📡 Scraping GeM & eProcure portals...")
        tenders = self.scraper.scrape_all()
        print(f"✅ Found {len(tenders)} tenders\n")
        
        # 2. Save new tenders to database
        new_tenders = []
        for tender in tenders:
            tender_id = self.db.add_tender(tender)
            if tender_id:
                new_tenders.append(tender)
        
        print(f"✨ {len(new_tenders)} new tenders added to database\n")
        
        # 3. Get all active users
        users = self.db.get_active_users()
        print(f"👥 Processing {len(users)} active subscribers\n")
        
        # 4. Match tenders to user keywords and send alerts
        total_alerts = 0
        for user in users:
            user_id, name, phone, subscription_end = user
            keywords = self.db.get_user_keywords(user_id)
            
            if not keywords:
                continue
            
            print(f"🔍 Checking matches for {name} ({phone})")
            user_alerts = 0
            
            for tender in new_tenders:
                matched_keywords = self.matcher.match_tender_to_keywords(tender, keywords)
                
                for keyword_id in matched_keywords:
                    # Get keyword text
                    keyword_text = next((k[1] for k in keywords if k[0] == keyword_id), '')
                    
                    # Send WhatsApp alert
                    self.whatsapp.send_alert(phone, tender, keyword_text)
                    
                    # Log alert in database
                    self.db.log_alert(user_id, tender['id'] if 'id' in tender else 1, keyword_id)
                    
                    user_alerts += 1
                    total_alerts += 1
            
            if user_alerts > 0:
                print(f"  ✅ Sent {user_alerts} alerts to {name}\n")
            else:
                print(f"  ℹ️  No matching tenders for {name}\n")
        
        print(f"\n✨ Scan Complete! Total alerts sent: {total_alerts}")
        print(f"{'='*60}\n")
    
    def add_demo_user(self):
        """Add a demo user for testing"""
        user_id = self.db.add_user(
            name="Rajesh Kumar Contractors",
            phone="+91 9876543210",
            email="rajesh@gmail.com"
        )
        
        # Add keywords
        self.db.add_keyword(user_id, "electrical maintenance pune", "Electrical", "Pune", 200000, 2000000)
        self.db.add_keyword(user_id, "CCTV installation mumbai", "Civil", "Mumbai", 500000, 2000000)
        self.db.add_keyword(user_id, "wiring", "Electrical", None, 200000, 1000000)
        
        print(f"✅ Demo user created: {user_id}")
        return user_id
    
    def show_dashboard(self):
        """Display dashboard statistics"""
        cursor = self.db.conn.cursor()
        
        # Get stats
        cursor.execute("SELECT COUNT(*) FROM users WHERE active = 1")
        active_users = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM tenders WHERE status = 'active'")
        active_tenders = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM alerts WHERE sent_at >= date('now', '-7 days')")
        alerts_7days = cursor.fetchone()[0]
        
        cursor.execute("SELECT SUM(value) FROM tenders WHERE publish_date >= date('now', '-7 days')")
        total_value = cursor.fetchone()[0] or 0
        
        print("\n" + "="*60)
        print("📊 TENDER SNIPER BOT - DASHBOARD")
        print("="*60)
        print(f"👥 Active Subscribers: {active_users}")
        print(f"📋 Active Tenders: {active_tenders}")
        print(f"🔔 Alerts (Last 7 Days): {alerts_7days}")
        print(f"💰 Total Opportunity Value: ₹{total_value/100000:.2f}L")
        print("="*60 + "\n")


# ==================== CLI INTERFACE ====================
def main():
    bot = TenderSniperBot()
    
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║        🎯 TENDER ALERT SNIPER BOT 🎯                     ║
    ║                                                           ║
    ║        The Opportunity Hunter for Contractors            ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    while True:
        print("\n📋 MENU:")
        print("1. Run Daily Tender Scan")
        print("2. Add Demo User & Keywords")
        print("3. Show Dashboard")
        print("4. View Recent Tenders")
        print("5. Exit")
        
        choice = input("\n👉 Enter your choice (1-5): ").strip()
        
        if choice == '1':
            bot.run_daily_scan()
        
        elif choice == '2':
            bot.add_demo_user()
        
        elif choice == '3':
            bot.show_dashboard()
        
        elif choice == '4':
            cursor = bot.db.conn.cursor()
            cursor.execute("""
                SELECT title, organization, category, location, value, deadline, source
                FROM tenders
                ORDER BY publish_date DESC
                LIMIT 10
            """)
            tenders = cursor.fetchall()
            
            print("\n" + "="*80)
            print("📋 RECENT TENDERS")
            print("="*80)
            for tender in tenders:
                print(f"\n📌 {tender[0]}")
                print(f"   🏢 {tender[1]}")
                print(f"   📂 {tender[2]} | 📍 {tender[3]}")
                print(f"   💰 ₹{tender[4]/100000:.2f}L | 📅 Deadline: {tender[5]} | 🌐 {tender[6]}")
            print("="*80)
        
        elif choice == '5':
            print("\n👋 Thank you for using Tender Sniper Bot!")
            break
        
        else:
            print("\n❌ Invalid choice. Please try again.")


# ==================== DEPLOYMENT NOTES ====================
"""
DEPLOYMENT GUIDE:
=================

1. INSTALL DEPENDENCIES:
   pip install sqlite3 twilio selenium beautifulsoup4 requests schedule

2. WHATSAPP INTEGRATION:
   - Sign up for Twilio: https://www.twilio.com/
   - Get WhatsApp Business API access
   - Add credentials in WhatsAppAlertSystem class

3. REAL SCRAPING:
   - For GeM: Use Selenium to navigate portal
   - For eProcure: Use BeautifulSoup + Requests
   - Handle authentication and CAPTCHA

4. SCHEDULE DAILY RUNS:
   import schedule
   schedule.every().day.at("09:00").do(bot.run_daily_scan)
   
   while True:
       schedule.run_pending()
       time.sleep(60)

5. WEB DASHBOARD (Flask):
   - Create Flask app for user registration
   - Add payment gateway (Razorpay/Stripe)
   - Implement user portal for keyword management

6. DATABASE:
   - For production, use PostgreSQL or MySQL
   - Add indexes for faster queries
   - Implement backup strategy

7. MONITORING:
   - Add logging (Python logging module)
   - Set up error notifications
   - Track conversion metrics

REVENUE MODEL:
==============
- Premium Plan: ₹2,499/month
- Features: Unlimited keywords, WhatsApp + Email alerts, 24/7 support
- Target: 100 users = ₹2,49,900/month revenue 
"""

if __name__ == "__main__":
    main()