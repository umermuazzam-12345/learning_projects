"""
Module 04 - Lesson 01: Web Scraping with Python
=================================================
For MERN developers: Think of requests as axios, BeautifulSoup as cheerio,
and Selenium as Puppeteer. Same concepts, Python ecosystem.

Prerequisites: pip install requests beautifulsoup4 selenium lxml
"""

import requests
from bs4 import BeautifulSoup
import csv
import json
import time

# =============================================================================
# 1. BASIC REQUESTS - Like axios.get() but Python
# =============================================================================

def fetch_page(url: str) -> BeautifulSoup:
    """Fetch a page and return a BeautifulSoup object for parsing."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()  # Throws on 4xx/5xx, like axios interceptors
    return BeautifulSoup(response.text, "lxml")


# =============================================================================
# 2. CSS SELECTORS - You already know these from frontend dev
# =============================================================================

def css_selector_examples():
    """Demonstrate CSS selectors - identical syntax to document.querySelector."""
    html = """
    <div class="products">
        <div class="product" data-id="1">
            <h2 class="title">Widget A</h2>
            <span class="price">$29.99</span>
            <ul class="tags">
                <li>electronics</li>
                <li>gadgets</li>
            </ul>
        </div>
        <div class="product" data-id="2">
            <h2 class="title">Widget B</h2>
            <span class="price sale">$19.99</span>
            <ul class="tags">
                <li>home</li>
            </ul>
        </div>
    </div>
    """
    soup = BeautifulSoup(html, "lxml")

    # select_one = querySelector, select = querySelectorAll
    first_title = soup.select_one(".product .title")
    print(f"First title: {first_title.text}")  # "Widget A"

    all_prices = soup.select(".product .price")
    prices = [p.text for p in all_prices]
    print(f"All prices: {prices}")  # ['$29.99', '$19.99']

    # Attribute selectors - same as CSS
    product_2 = soup.select_one('[data-id="2"]')
    print(f"Product 2 title: {product_2.select_one('.title').text}")

    # Sale prices specifically
    sale_items = soup.select(".price.sale")
    print(f"Sale items: {[s.text for s in sale_items]}")

    # Nested lists
    all_tags = soup.select(".product .tags li")
    print(f"All tags: {[t.text for t in all_tags]}")


# =============================================================================
# 3. SCRAPING TABLES - Common real-world task
# =============================================================================

def scrape_table(url: str) -> list[dict]:
    """
    Scrape an HTML table into a list of dicts.
    Like converting a DOM table to JSON - something you'd do with JS too.
    """
    soup = fetch_page(url)
    table = soup.select_one("table")
    if not table:
        return []

    # Get headers
    headers = [th.text.strip() for th in table.select("thead th")]

    # Get rows
    rows = []
    for tr in table.select("tbody tr"):
        cells = [td.text.strip() for td in tr.select("td")]
        if cells:
            rows.append(dict(zip(headers, cells)))

    return rows


def scrape_table_demo():
    """Demo with a sample HTML table."""
    html = """
    <table>
        <thead><tr><th>Name</th><th>Role</th><th>Salary</th></tr></thead>
        <tbody>
            <tr><td>Alice</td><td>Engineer</td><td>$120k</td></tr>
            <tr><td>Bob</td><td>Designer</td><td>$95k</td></tr>
            <tr><td>Carol</td><td>PM</td><td>$110k</td></tr>
        </tbody>
    </table>
    """
    soup = BeautifulSoup(html, "lxml")
    headers = [th.text.strip() for th in soup.select("thead th")]
    rows = []
    for tr in soup.select("tbody tr"):
        cells = [td.text.strip() for td in tr.select("td")]
        rows.append(dict(zip(headers, cells)))

    print("Scraped table:")
    for row in rows:
        print(f"  {row}")
    return rows


# =============================================================================
# 4. HANDLING PAGINATION - Like infinite scroll API calls
# =============================================================================

def scrape_with_pagination(base_url: str, max_pages: int = 5) -> list[dict]:
    """
    Handle paginated sites. Same concept as calling /api/items?page=1,2,3
    in your React apps, but on rendered HTML.
    """
    all_items = []

    for page in range(1, max_pages + 1):
        url = f"{base_url}?page={page}"
        print(f"Scraping page {page}: {url}")

        try:
            soup = fetch_page(url)
        except requests.RequestException as e:
            print(f"Failed on page {page}: {e}")
            break

        items = soup.select(".item")  # Adjust selector for target site
        if not items:
            print("No more items found, stopping.")
            break

        for item in items:
            all_items.append({
                "title": item.select_one(".title").text.strip(),
                "link": item.select_one("a")["href"],
            })

        time.sleep(1)  # Be polite - like rate limiting your API calls

    return all_items


# "Next button" pattern - when pages use next links instead of page numbers
def scrape_with_next_button(start_url: str, max_pages: int = 10) -> list[dict]:
    """Follow 'Next' links until there are no more pages."""
    all_items = []
    current_url = start_url

    for _ in range(max_pages):
        soup = fetch_page(current_url)
        items = soup.select(".item")
        for item in items:
            all_items.append({"text": item.text.strip()})

        next_link = soup.select_one("a.next")
        if not next_link or not next_link.get("href"):
            break
        current_url = next_link["href"]
        time.sleep(1)

    return all_items


# =============================================================================
# 5. SELENIUM FOR DYNAMIC PAGES - Like Puppeteer for Python
# =============================================================================

def selenium_scrape_example():
    """
    Use when content is loaded via JavaScript (SPAs, React apps, etc).
    You know the problem: view-source shows empty divs, data loads via fetch.

    pip install selenium
    Also need chromedriver: https://chromedriver.chromium.org/
    """
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options

    # Headless mode - like Puppeteer's headless option
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")

    driver = webdriver.Chrome(options=options)

    try:
        driver.get("https://example.com/spa-page")

        # Wait for element - like page.waitForSelector() in Puppeteer
        wait = WebDriverWait(driver, 10)
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".dynamic-content")))

        # Now scrape the fully rendered page
        items = driver.find_elements(By.CSS_SELECTOR, ".item")
        results = []
        for item in items:
            results.append({
                "title": item.find_element(By.CSS_SELECTOR, ".title").text,
                "price": item.find_element(By.CSS_SELECTOR, ".price").text,
            })

        # Interact with the page - click, type, scroll
        search_box = driver.find_element(By.CSS_SELECTOR, "input[type='search']")
        search_box.send_keys("python automation")
        search_box.submit()

        # Scroll to load lazy content (like infinite scroll)
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)

        return results
    finally:
        driver.quit()  # Always clean up - like closing DB connections


# =============================================================================
# 6. SAVING DATA - CSV and JSON
# =============================================================================

def save_to_csv(data: list[dict], filename: str = "scraped_data.csv"):
    """Save scraped data to CSV. Works great with pandas later."""
    if not data:
        print("No data to save.")
        return

    keys = data[0].keys()
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(data)
    print(f"Saved {len(data)} rows to {filename}")


def save_to_json(data: list[dict], filename: str = "scraped_data.json"):
    """Save to JSON - you know this format well from Express APIs."""
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(data)} items to {filename}")


# =============================================================================
# 7. COMPLETE SCRAPING PIPELINE
# =============================================================================

def scraping_pipeline():
    """
    Full example: scrape books from a practice site.
    Uses http://books.toscrape.com - a safe site built for scraping practice.
    """
    base_url = "http://books.toscrape.com/catalogue/page-{}.html"
    all_books = []

    for page_num in range(1, 4):  # First 3 pages
        url = base_url.format(page_num)
        print(f"Scraping: {url}")

        try:
            soup = fetch_page(url)
        except requests.RequestException as e:
            print(f"Error: {e}")
            continue

        books = soup.select("article.product_pod")
        for book in books:
            title = book.select_one("h3 a")["title"]
            price = book.select_one(".price_color").text
            rating_class = book.select_one("p.star-rating")["class"][1]  # e.g. "Three"
            in_stock = "In stock" in book.select_one(".availability").text

            all_books.append({
                "title": title,
                "price": price,
                "rating": rating_class,
                "in_stock": in_stock,
            })

        time.sleep(0.5)

    print(f"\nScraped {len(all_books)} books total")

    # Save both formats
    save_to_csv(all_books, "books.csv")
    save_to_json(all_books, "books.json")

    # Preview
    for book in all_books[:3]:
        print(f"  {book['title'][:40]:40s} | {book['price']:>8s} | {book['rating']}")

    return all_books


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("WEB SCRAPING DEMOS")
    print("=" * 60)

    print("\n--- CSS Selector Examples ---")
    css_selector_examples()

    print("\n--- Table Scraping Demo ---")
    scrape_table_demo()

    print("\n--- Full Scraping Pipeline ---")
    print("(Uncomment to run - requires internet)")
    # scraping_pipeline()

    # =========================================================================
    # PRACTICE EXERCISES
    # =========================================================================
    print("\n" + "=" * 60)
    print("PRACTICE EXERCISES")
    print("=" * 60)
    print("""
    1. Scrape http://books.toscrape.com and extract all book titles,
       prices, and ratings. Save to both CSV and JSON.

    2. Scrape a Wikipedia table (e.g., list of countries by population).
       Clean the data and save as CSV.

    3. Build a price tracker: scrape a product page, save the price
       with a timestamp. Run it daily with schedule (next module).

    4. Use Selenium to scrape a JavaScript-heavy site (e.g., a React
       app you've built). Compare the experience to Puppeteer.

    5. Build a scraper with retry logic and error handling that
       gracefully handles 404s, timeouts, and rate limiting.
    """)
