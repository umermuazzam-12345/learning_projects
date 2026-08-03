"""
Project 3: Web Scraper with BeautifulSoup
==========================================
Learn: HTTP requests, HTML parsing, list comprehensions, writing CSV
Python-specific: This is where Python truly shines over Node.js!

Setup: pip install requests beautifulsoup4
Run:   python scraper.py

This scrapes quotes from a practice website (http://quotes.toscrape.com)
and saves them to a CSV file.
"""

import csv
import os
import requests
from bs4 import BeautifulSoup


def scrape_quotes(pages=3):
    """Scrape quotes from multiple pages."""
    all_quotes = []

    for page in range(1, pages + 1):
        url = f"http://quotes.toscrape.com/page/{page}/"
        print(f"Scraping page {page}...")

        # requests.get() is like fetch() or axios.get() in JS
        response = requests.get(url)

        if response.status_code != 200:
            print(f"Failed to fetch page {page} (status: {response.status_code})")
            continue

        # BeautifulSoup parses HTML - like cheerio in Node.js
        soup = BeautifulSoup(response.text, "html.parser")

        # .select() works like document.querySelectorAll() in the browser!
        quote_divs = soup.select(".quote")

        for div in quote_divs:
            quote = {
                "text": div.select_one(".text").get_text(),
                "author": div.select_one(".author").get_text(),
                "tags": [tag.get_text() for tag in div.select(".tag")],
                # ^ List comprehension! Like tags.map(tag => tag.textContent) in JS
            }
            all_quotes.append(quote)

    return all_quotes


def save_to_csv(quotes, filename="quotes.csv"):
    """Save quotes to a CSV file."""
    filepath = os.path.join(os.path.dirname(__file__), filename)

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["text", "author", "tags"])
        writer.writeheader()
        for quote in quotes:
            quote["tags"] = ", ".join(quote["tags"])  # Convert list to string
            writer.writerow(quote)

    print(f"\nSaved {len(quotes)} quotes to {filepath}")


def display_stats(quotes):
    """Show some fun stats using Python features."""

    # Counter - a handy Python collections tool
    from collections import Counter

    # Count quotes per author
    authors = Counter(q["author"] for q in quotes)

    print("\n--- Quote Stats ---")
    print(f"Total quotes: {len(quotes)}")
    print(f"Unique authors: {len(authors)}")

    print("\nTop 5 authors:")
    for author, count in authors.most_common(5):
        print(f"  {author}: {count} quotes")

    # Collect all tags using a set (unique values, like new Set() in JS)
    all_tags = set()
    for q in quotes:
        if isinstance(q["tags"], list):
            all_tags.update(q["tags"])
        else:
            all_tags.update(q["tags"].split(", "))

    print(f"\nUnique tags found: {len(all_tags)}")
    print(f"Tags: {', '.join(sorted(all_tags)[:10])}...")


if __name__ == "__main__":
    print("=== Python Web Scraper ===\n")
    quotes = scrape_quotes(pages=3)

    if quotes:
        display_stats(quotes)
        save_to_csv(quotes)
        print("\nDone! Check quotes.csv for the full data.")
    else:
        print("No quotes scraped. Check your internet connection.")
