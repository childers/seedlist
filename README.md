# RareSeeds Web Scraper

This project contains Python scripts to scrape seed product information from rareseeds.com.

## Scripts

### 1. `scrape_rareseeds.py` (Basic BeautifulSoup version)
Uses BeautifulSoup for static HTML parsing. Good for testing but may miss dynamically-loaded content.

**Usage:**
```bash
python scrape_rareseeds.py [output_file.csv]
```

**Features:**
- Scrapes product name, variety, description, price, seed count, and product link
- Outputs to CSV and JSON formats
- Handles pagination
- Includes error handling and logging

### 2. `scrape_rareseeds_selenium.py` (Advanced Selenium version)
Uses Selenium WebDriver to handle JavaScript rendering and dynamic content loading. More reliable for modern websites.

**Usage:**
```bash
python scrape_rareseeds_selenium.py [output_file.csv]
```

**Features:**
- Handles dynamic content and infinite scroll
- Waits for page elements to load
- More robust for JavaScript-heavy sites
- Better for comprehensive data collection

**Requirements:**
- Chrome/Chromium browser installed
- ChromeDriver (will auto-detect in PATH)

## Installation

1. Install Python 3.7+

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. For Selenium version, ensure you have ChromeDriver installed:
   - macOS: `brew install chromedriver`
   - Linux: `sudo apt-get install chromium-chromedriver`
   - Windows: Download from https://chromedriver.chromium.org/

## Output Files

Both scripts generate:
- **CSV file**: Formatted table with seed product information
- **JSON file**: Structured data for programmatic access

Columns included:
- `name`: Full product name
- `variety`: Specific variety name
- `description`: Product description (up to 500 chars)
- `price`: Listing price (e.g., $3.50)
- `units`: Seed count (e.g., 25 seeds)
- `link`: Direct product URL

## Example Output

```
Name                           | Variety              | Price    | Units       
Cherokee Purple                | Cherokee Purple      | $3.50    | 25 seeds
Bonny Best                      | Bonny Best           | $3.00    | 25 seeds
Dragon Tongue Bush             | Dragon Tongue Bush   | $4.00    | 40 seeds
```

## Configuration

Edit the scripts to:
- Change output filename: `output_file = "my_seeds.csv"`
- Limit product quantity: Modify `max_pages` or product list slicing
- Change category: Modify `category_path` parameter
- Toggle headless mode: Set `headless=False` to see browser window

## Notes

- Respect the website's terms of service and robots.txt
- Use appropriate delays between requests to avoid overloading servers
- The Selenium version automatically includes 1-2 second delays between requests
- For large-scale scraping, consider reaching out to rareseeds.com for data export options

## Troubleshooting

**"WebDriver not found"**: Install ChromeDriver and add to PATH

**"No products found"**: The site structure may have changed. Inspect the page HTML and update CSS selectors in the script

**Timeout errors**: Increase timeout values in the script if the site is slow

**Only getting categories, not products**: The site uses significant JavaScript. Use the Selenium version instead.
