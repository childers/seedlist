#!/usr/bin/env python3
"""
Web scraper for Free Heirloom Seeds (freeheirloomseeds.org)
Extracts seed product information from the free seed list
"""

import requests
from bs4 import BeautifulSoup
import csv
import json
import time
import logging
import re
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class FreeHeirloomSeedsOrgScraper:
    def __init__(self):
        self.base_url = "https://www.freeheirloomseeds.org"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
        self.products = []
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def get_page(self, url):
        """Fetch a page with error handling"""
        try:
            logger.info(f"Fetching: {url}")
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            logger.error(f"Error fetching {url}: {e}")
            return None

    def parse_seed_entry(self, text):
        """Parse a single seed entry from the list format"""
        # Pattern: #CODE-Category- Variety with flexible format
        
        # Try to match basic pattern: #CODE-Category- Rest
        basic_match = re.match(r'#([A-Z0-9]+)-([^-]+)-\s*(.*)', text.strip())
        
        if not basic_match:
            return None
        
        code, category, rest = basic_match.groups()
        
        # Now parse the rest which can have various formats:
        # "Variety, (Days) Description"
        # "Variety (Days) Description"  
        # "Variety Description" (no days)
        
        variety = ""
        days = ""
        description = rest
        
        # Try to extract variety and days info
        # Pattern 1: Variety, (Days) Description
        detail_match = re.match(r'([^,]+),\s*\(([^)]*)\)\s*(.*)', rest)
        if detail_match:
            variety, days, description = detail_match.groups()
        else:
            # Pattern 2: Variety (Days) Description
            detail_match = re.match(r'([^(]+)\(([^)]*)\)\s*(.*)', rest)
            if detail_match:
                variety, days, description = detail_match.groups()
            else:
                # Pattern 3: Just description (try to extract variety from first part)
                # Take everything up to first comma or the whole rest as variety
                if ',' in rest:
                    variety = rest.split(',', 1)[0]
                    description = rest.split(',', 1)[1] if len(rest.split(',', 1)) > 1 else rest
                else:
                    # Use first few words as variety, rest as description
                    parts = rest.split(None, 3)  # Split on whitespace, max 4 parts
                    if len(parts) >= 2:
                        variety = ' '.join(parts[:2])
                        description = ' '.join(parts[2:]) if len(parts) > 2 else rest
                    else:
                        variety = rest
                        description = rest
        
        # Extract amount per request (look for patterns like "1/8th tsp", "100 seeds", etc.)
        amount_match = re.search(r'appx\.?\s*([^,\n]+(?:seeds|tsp)[^,\n]*)', description, re.IGNORECASE)
        amount = amount_match.group(1).strip() if amount_match else "Standard"
        
        # Extract special notes
        special_notes = ""
        if "organic" in description.lower():
            special_notes = "Organic"
        if "pre-inoculated" in description.lower():
            special_notes += " Pre-inoculated" if special_notes else "Pre-inoculated"
        if "perennial" in description.lower():
            special_notes += " Perennial" if special_notes else "Perennial"
        
        product_info = {
            'code': code,
            'category': category.strip(),
            'variety': variety.strip(),
            'days_to_maturity': days.strip() if days else "N/A",
            'description': description.strip(),
            'amount_per_request': amount,
            'special_notes': special_notes if special_notes else "N/A",
            'link': self.base_url
        }
        
        logger.info(f"Parsed: #{code} - {variety}")
        return product_info

    def scrape_home_page(self):
        """Scrape seed list from home page"""
        logger.info(f"Scraping home page: {self.base_url}")
        html = self.get_page(self.base_url)
        
        if not html:
            logger.error("Could not fetch home page")
            return
        
        soup = BeautifulSoup(html, 'lxml')
        
        # Find text containing seed list - look for content with "#" codes
        text_content = soup.get_text()
        
        # Split by lines and find seed entries
        lines = text_content.split('\n')
        
        for line in lines:
            if line.strip().startswith('#') and '-' in line:
                product_info = self.parse_seed_entry(line)
                if product_info:
                    self.products.append(product_info)
        
        logger.info(f"Total seeds found: {len(self.products)}")

    def save_csv(self, filename='freeheirloomseeds_org_catalog.csv'):
        """Save products to CSV file"""
        if not self.products:
            logger.warning("No products to save")
            return
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                fieldnames = ['code', 'category', 'variety', 'days_to_maturity', 'description', 
                            'amount_per_request', 'special_notes', 'link']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(self.products)
            logger.info(f"Saved {len(self.products)} seeds to {filename}")
        except Exception as e:
            logger.error(f"Error saving CSV: {e}")

    def save_json(self, filename='freeheirloomseeds_org_catalog.json'):
        """Save products to JSON file"""
        if not self.products:
            logger.warning("No products to save")
            return
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.products, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved {len(self.products)} seeds to {filename}")
        except Exception as e:
            logger.error(f"Error saving JSON: {e}")

    def print_table(self):
        """Print seeds as formatted table"""
        if not self.products:
            logger.warning("No seeds to display")
            return
        
        print("\n" + "="*150)
        print("FREE HEIRLOOM SEEDS (.org) - SEED CATALOG")
        print("="*150)
        print(f"{'Code':<8} | {'Category':<15} | {'Variety':<30} | {'Days':<10} | {'Amount':<25}")
        print("="*150)
        
        for seed in self.products:
            code = seed['code'][:6].ljust(6)
            category = seed['category'][:13].ljust(13)
            variety = seed['variety'][:28].ljust(28)
            days = seed['days_to_maturity'][:8].ljust(8)
            amount = seed['amount_per_request'][:23].ljust(23)
            print(f"{code} | {category} | {variety} | {days} | {amount}")
        
        print("="*150)
        print(f"Total: {len(self.products)} seed varieties\n")


def main():
    scraper = FreeHeirloomSeedsOrgScraper()
    scraper.scrape_home_page()
    scraper.save_csv()
    scraper.save_json()
    scraper.print_table()


if __name__ == '__main__':
    main()
