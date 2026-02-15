#!/usr/bin/env python3
"""
Selenium-based web scraper for Free Heirloom Seeds (.org)
Handles dynamic JavaScript content on the home page
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import csv
import json
import time
import logging
import re

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FreeHeirloomSeedsOrgSeleniumScraper:
    def __init__(self, headless=True):
        self.base_url = "https://www.freeheirloomseeds.org"
        self.products = []
        
        # Configure Chrome options
        chrome_options = Options()
        if headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--start-maximized")
        chrome_options.add_argument(
            "user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        )
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
        except Exception as e:
            logger.error(f"Error initializing Chrome driver: {e}")
            logger.info("Make sure you have chromedriver installed")
            raise

    def close(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()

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
        
        # Extract amount per request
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
        """Scrape seed list from home page with Selenium"""
        try:
            logger.info(f"Opening: {self.base_url}")
            self.driver.get(self.base_url)
            
            # Wait for page to load
            wait = WebDriverWait(self.driver, 10)
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            
            # Get page source and parse with BeautifulSoup
            soup = BeautifulSoup(self.driver.page_source, 'lxml')
            
            # Find text content
            text_content = soup.get_text()
            lines = text_content.split('\n')
            
            # Parse seed entries
            for line in lines:
                if line.strip().startswith('#') and '-' in line:
                    product_info = self.parse_seed_entry(line)
                    if product_info:
                        self.products.append(product_info)
            
            logger.info(f"Total seeds found: {len(self.products)}")
        
        except Exception as e:
            logger.error(f"Error scraping: {e}")

    def save_csv(self, filename='freeheirloomseeds_org_catalog.csv'):
        """Save products to CSV"""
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
        """Save products to JSON"""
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
    scraper = FreeHeirloomSeedsOrgSeleniumScraper(headless=True)
    try:
        scraper.scrape_home_page()
        scraper.save_csv()
        scraper.save_json()
        scraper.print_table()
    finally:
        scraper.close()


if __name__ == '__main__':
    main()
