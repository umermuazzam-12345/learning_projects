"""
Project 03: AI Web Scraper & Summarizer
========================================

Scrape websites, extract content, use AI to summarize and analyze.
Combines web scraping + AI for practical automation.

Use cases:
- Summarize long articles
- Extract key points from research
- Compare content across multiple URLs
- Monitor competitor websites for changes
- Build datasets from web content

Requirements (save as requirements.txt):
    openai==1.52.0
    requests==2.32.3
    beautifulsoup4==4.12.3
    python-dotenv==1.0.1
    html2text==2024.2.26     # HTML to Markdown converter
    rich==13.9.2

Setup:
    1. pip install openai requests beautifulsoup4 python-dotenv html2text
    2. Create .env with: OPENAI_API_KEY=sk-your-key-here
    3. python main.py
"""

import os
import re
import json
import time
import hashlib
from datetime import datetime
from dataclasses import dataclass, field
from typing import Optional
from urllib.parse import urlparse, urljoin

# Uncomment when packages installed:
# import requests
# from bs4 import BeautifulSoup
# import html2text
# from openai import OpenAI
# from dotenv import load_dotenv
# load_dotenv()


# =============================================================================
# DATA MODELS
# =============================================================================

@dataclass
class ScrapedPage:
    """Represents a scraped web page."""
    url: str
    title: str
    text_content: str
    html_content: str = ""
    word_count: int = 0
    links: list = field(default_factory=list)
    images: list = field(default_factory=list)
    scraped_at: str = ""
    status_code: int = 200


@dataclass
class AnalysisResult:
    """AI analysis result for a scraped page."""
    url: str
    summary: str
    key_points: list
    sentiment: str
    topics: list
    reading_time_minutes: int
    quality_score: float  # 0-1
    generated_at: str = ""


# =============================================================================
# WEB SCRAPER
# =============================================================================

class WebScraper:
    """
    Scrape web pages and extract clean text content.

    Like using Puppeteer/Cheerio in Node, but with:
    - requests (like axios)
    - BeautifulSoup (like cheerio)
    """

    def __init__(self):
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml",
            "Accept-Language": "en-US,en;q=0.9",
        }
        self.cache = {}

    def scrape_url(self, url: str, use_cache: bool = True) -> ScrapedPage:
        """
        Scrape a URL and extract text content.

        Real implementation:
            response = requests.get(url, headers=self.headers, timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')

        For demo, we use mock data.
        """
        # Check cache
        if use_cache and url in self.cache:
            print(f"  [CACHE] {url}")
            return self.cache[url]

        print(f"  [SCRAPING] {url}")

        # Mock scraping for demo (replace with real requests + BeautifulSoup)
        page = self._mock_scrape(url)

        self.cache[url] = page
        return page

    def _mock_scrape(self, url: str) -> ScrapedPage:
        """Mock scraping with realistic content."""
        mock_pages = {
            "https://example.com/ai-guide": ScrapedPage(
                url="https://example.com/ai-guide",
                title="Complete Guide to AI in 2024",
                text_content="""Complete Guide to AI in 2024

Artificial intelligence has transformed from a research curiosity into a practical
tool used by millions of developers. This guide covers the essential concepts
every developer needs to know.

What is AI?
AI refers to systems that can perform tasks typically requiring human intelligence.
This includes understanding language, recognizing patterns, making decisions, and
generating creative content.

Key Technologies:
Large Language Models (LLMs) like GPT-4 and Claude power chatbots, code assistants,
and content generation tools. These models are trained on vast amounts of text data
and can understand and generate human-like text.

Embeddings and Vector Databases enable semantic search -- finding content by meaning
rather than keywords. This powers RAG (Retrieval Augmented Generation) systems.

Computer Vision models can analyze and generate images. Models like DALL-E and
Stable Diffusion have made image generation accessible to everyone.

Getting Started:
1. Learn Python basics (if you haven't already)
2. Get an OpenAI API key
3. Start with simple prompt engineering
4. Build a RAG application
5. Explore fine-tuning for your specific use case

The AI landscape is evolving rapidly. Focus on understanding patterns and
architectures rather than specific tools, as the tools will change but the
concepts remain stable.""",
                word_count=180,
                links=["https://example.com/llm-guide", "https://example.com/rag-tutorial"],
                images=["ai-diagram.png", "llm-architecture.png"],
                scraped_at=datetime.now().isoformat(),
            ),
            "https://example.com/python-tips": ScrapedPage(
                url="https://example.com/python-tips",
                title="10 Python Tips for Better AI Code",
                text_content="""10 Python Tips for Better AI Code

Writing AI applications in Python requires attention to performance, readability,
and maintainability. Here are 10 tips from experienced AI engineers.

1. Use Type Hints Everywhere
Type hints make your code self-documenting and catch bugs early. Tools like
mypy can verify your types at build time.

2. Embrace Async/Await
AI API calls are IO-bound. Using async allows concurrent requests, dramatically
improving throughput. Use aiohttp or httpx for async HTTP.

3. Cache Everything
API calls cost money. Cache embeddings, completions, and intermediate results.
Redis is perfect for this. A simple functools.lru_cache works for prototypes.

4. Use Pydantic for Data Validation
Pydantic models validate AI inputs and outputs automatically. They integrate
with FastAPI and provide clear error messages.

5. Implement Retry Logic
AI APIs are unreliable. Use tenacity or backoff libraries for automatic retries
with exponential backoff.

6. Stream Long Responses
For chat applications, stream responses token-by-token. Users perceive faster
response times even though total time is the same.

7. Monitor Token Usage
Track input and output tokens per request. Set budget alerts. A runaway loop
can burn through hundreds of dollars in minutes.

8. Use Environment Variables
Never hardcode API keys. Use python-dotenv for development, environment
variables for production. Store secrets in AWS SSM or Vault.

9. Write Evaluation Tests
Create test datasets with expected outputs. Run evaluations after prompt
changes. Track metrics like accuracy, relevance, and latency.

10. Batch When Possible
Embedding APIs support batching. Send 100 texts at once instead of 100
individual requests. Saves time and often reduces costs.""",
                word_count=250,
                links=["https://example.com/fastapi-guide"],
                images=["python-logo.png"],
                scraped_at=datetime.now().isoformat(),
            ),
        }

        # Return mock page or generate a generic one
        if url in mock_pages:
            return mock_pages[url]

        domain = urlparse(url).netloc
        return ScrapedPage(
            url=url,
            title=f"Page from {domain}",
            text_content=f"This is sample content scraped from {url}. "
                         f"It contains information about various topics related to {domain}. "
                         f"The page discusses important concepts and provides useful insights.",
            word_count=30,
            links=[],
            images=[],
            scraped_at=datetime.now().isoformat(),
        )

    def extract_clean_text(self, html: str) -> str:
        """
        Extract clean text from HTML, removing scripts, styles, nav, etc.

        Real implementation:
            soup = BeautifulSoup(html, 'html.parser')

            # Remove unwanted elements
            for tag in soup(['script', 'style', 'nav', 'footer', 'header', 'aside']):
                tag.decompose()

            # Get text
            text = soup.get_text(separator='\\n', strip=True)

            # Clean up whitespace
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            return '\\n'.join(lines)
        """
        # Simple regex-based cleaning for demo
        text = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL)
        text = re.sub(r'<style[^>]*>.*?</style>', '', html, flags=re.DOTALL)
        text = re.sub(r'<[^>]+>', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def extract_links(self, html: str, base_url: str) -> list[str]:
        """
        Extract all links from a page.

        Real implementation:
            soup = BeautifulSoup(html, 'html.parser')
            links = []
            for a in soup.find_all('a', href=True):
                href = urljoin(base_url, a['href'])
                if href.startswith('http'):
                    links.append(href)
            return list(set(links))
        """
        return []


# =============================================================================
# AI ANALYZER
# =============================================================================

class AIAnalyzer:
    """
    Use AI to analyze and summarize scraped content.
    """

    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self.model = "gpt-4o-mini"

    def _call_ai(self, system_prompt: str, user_prompt: str) -> str:
        """
        Call OpenAI API.

        Real implementation:
            client = OpenAI()
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.3,
            )
            return response.choices[0].message.content
        """
        return self._mock_response(system_prompt, user_prompt)

    def _mock_response(self, system_prompt: str, user_prompt: str) -> str:
        """Mock AI responses for demo."""
        if "summarize" in system_prompt.lower():
            return json.dumps({
                "summary": "This article covers essential concepts and practical tips for the topic at hand, providing actionable guidance for developers.",
                "key_points": [
                    "Core concepts explained clearly for beginners",
                    "Practical tips from experienced practitioners",
                    "Step-by-step guidance for getting started",
                    "Focus on patterns over specific tools",
                ],
                "word_count": len(user_prompt.split()),
            })
        elif "sentiment" in system_prompt.lower():
            return json.dumps({
                "sentiment": "positive",
                "confidence": 0.85,
                "tone": "educational and encouraging",
            })
        elif "topic" in system_prompt.lower():
            return json.dumps({
                "topics": ["artificial intelligence", "software development", "Python", "best practices"],
                "primary_topic": "AI development",
            })
        elif "compare" in system_prompt.lower():
            return json.dumps({
                "similarities": ["Both cover AI/development topics", "Both target developers"],
                "differences": ["Different focus areas", "Different depth levels"],
                "recommendation": "Read both for comprehensive understanding",
            })
        return "{}"

    def summarize(self, page: ScrapedPage, max_length: int = 200) -> dict:
        """Summarize a scraped page."""
        system_prompt = """Summarize the article and extract key points.
Return JSON with:
- "summary": 2-3 sentence summary
- "key_points": list of 3-5 key takeaways
- "word_count": original word count"""

        user_prompt = f"Title: {page.title}\n\nContent:\n{page.text_content[:3000]}"
        response = self._call_ai(system_prompt, user_prompt)

        try:
            result = json.loads(response)
        except json.JSONDecodeError:
            result = {"summary": response, "key_points": [], "word_count": page.word_count}

        return result

    def analyze_sentiment(self, page: ScrapedPage) -> dict:
        """Analyze the sentiment and tone of the content."""
        system_prompt = """Analyze the sentiment and tone of this content.
Return JSON with:
- "sentiment": positive/negative/neutral
- "confidence": 0-1
- "tone": descriptive tone (e.g., "educational", "persuasive", "critical")"""

        response = self._call_ai(system_prompt, page.text_content[:2000])
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"sentiment": "unknown", "confidence": 0, "tone": "unknown"}

    def extract_topics(self, page: ScrapedPage) -> dict:
        """Extract main topics from the content."""
        system_prompt = """Extract the main topics from this content.
Return JSON with:
- "topics": list of topic strings
- "primary_topic": the main topic"""

        response = self._call_ai(system_prompt, page.text_content[:2000])
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"topics": [], "primary_topic": "unknown"}

    def compare_pages(self, pages: list[ScrapedPage]) -> dict:
        """Compare content across multiple pages."""
        system_prompt = """Compare these articles and identify:
Return JSON with:
- "similarities": list of common themes
- "differences": list of differing perspectives
- "recommendation": which to read and why"""

        summaries = []
        for i, page in enumerate(pages):
            summaries.append(f"Article {i+1}: {page.title}\n{page.text_content[:500]}")

        user_prompt = "\n\n---\n\n".join(summaries)
        response = self._call_ai(system_prompt, user_prompt)

        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"error": "Could not parse comparison"}

    def full_analysis(self, page: ScrapedPage) -> AnalysisResult:
        """Run complete analysis on a scraped page."""
        summary_data = self.summarize(page)
        sentiment_data = self.analyze_sentiment(page)
        topics_data = self.extract_topics(page)

        reading_time = max(1, page.word_count // 200)  # ~200 words per minute

        return AnalysisResult(
            url=page.url,
            summary=summary_data.get("summary", ""),
            key_points=summary_data.get("key_points", []),
            sentiment=sentiment_data.get("sentiment", "unknown"),
            topics=topics_data.get("topics", []),
            reading_time_minutes=reading_time,
            quality_score=sentiment_data.get("confidence", 0),
            generated_at=datetime.now().isoformat(),
        )


# =============================================================================
# RESULTS SAVER
# =============================================================================

class ResultsSaver:
    """Save analysis results in various formats."""

    @staticmethod
    def save_json(results: list[dict], filename: str = "scrape_results.json"):
        """Save results as JSON."""
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"  Saved JSON: {filename}")

    @staticmethod
    def save_markdown(results: list[AnalysisResult], filename: str = "scrape_report.md"):
        """Save results as a Markdown report."""
        lines = [
            f"# Web Scraping & AI Analysis Report",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"",
            f"---",
            f"",
        ]

        for i, result in enumerate(results):
            lines.extend([
                f"## {i+1}. {result.url}",
                f"",
                f"**Sentiment:** {result.sentiment} | "
                f"**Reading Time:** {result.reading_time_minutes} min | "
                f"**Topics:** {', '.join(result.topics)}",
                f"",
                f"### Summary",
                f"{result.summary}",
                f"",
                f"### Key Points",
            ])
            for point in result.key_points:
                lines.append(f"- {point}")
            lines.extend(["", "---", ""])

        with open(filename, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print(f"  Saved Markdown: {filename}")

    @staticmethod
    def save_csv(results: list[AnalysisResult], filename: str = "scrape_results.csv"):
        """Save results as CSV."""
        import csv

        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "URL", "Summary", "Sentiment", "Topics",
                "Reading Time (min)", "Key Points", "Generated At"
            ])
            for result in results:
                writer.writerow([
                    result.url,
                    result.summary,
                    result.sentiment,
                    "; ".join(result.topics),
                    result.reading_time_minutes,
                    "; ".join(result.key_points),
                    result.generated_at,
                ])
        print(f"  Saved CSV: {filename}")


# =============================================================================
# CLI APPLICATION
# =============================================================================

class ScraperCLI:
    """Command-line interface for the scraper."""

    def __init__(self):
        self.scraper = WebScraper()
        self.analyzer = AIAnalyzer()
        self.saver = ResultsSaver()
        self.results = []

    def scrape_and_analyze(self, urls: list[str]) -> list[AnalysisResult]:
        """Scrape multiple URLs and analyze each one."""
        results = []

        print(f"\nProcessing {len(urls)} URLs...")
        for i, url in enumerate(urls):
            print(f"\n[{i+1}/{len(urls)}] {url}")

            # Scrape
            page = self.scraper.scrape_url(url)
            print(f"  Title: {page.title}")
            print(f"  Words: {page.word_count}")

            # Analyze
            analysis = self.analyzer.full_analysis(page)
            results.append(analysis)

            print(f"  Sentiment: {analysis.sentiment}")
            print(f"  Topics: {', '.join(analysis.topics[:3])}")
            print(f"  Summary: {analysis.summary[:100]}...")

        self.results = results
        return results

    def display_results(self, results: list[AnalysisResult]):
        """Display analysis results in the terminal."""
        print(f"\n{'='*70}")
        print(f"  ANALYSIS RESULTS ({len(results)} pages)")
        print(f"{'='*70}")

        for i, result in enumerate(results):
            print(f"\n--- [{i+1}] {result.url} ---")
            print(f"  Sentiment: {result.sentiment}")
            print(f"  Reading time: {result.reading_time_minutes} min")
            print(f"  Topics: {', '.join(result.topics)}")
            print(f"\n  Summary:")
            print(f"    {result.summary}")
            print(f"\n  Key Points:")
            for point in result.key_points:
                print(f"    - {point}")

    def save_results(self, results: list[AnalysisResult]):
        """Save results in multiple formats."""
        print("\nSaving results...")

        # JSON
        json_data = [
            {
                "url": r.url,
                "summary": r.summary,
                "key_points": r.key_points,
                "sentiment": r.sentiment,
                "topics": r.topics,
                "reading_time": r.reading_time_minutes,
            }
            for r in results
        ]
        self.saver.save_json(json_data)
        self.saver.save_markdown(results)
        self.saver.save_csv(results)

    def run_interactive(self):
        """Interactive mode."""
        print("\n" + "=" * 60)
        print("  AI WEB SCRAPER & SUMMARIZER")
        print("=" * 60)

        while True:
            print("\n--- MENU ---")
            print("  1. Scrape & analyze URLs")
            print("  2. Compare multiple pages")
            print("  3. View results")
            print("  4. Save results")
            print("  0. Exit")

            choice = input("\nChoose: ").strip()

            if choice == "1":
                print("Enter URLs (one per line, empty line to finish):")
                urls = []
                while True:
                    url = input("  URL: ").strip()
                    if not url:
                        break
                    urls.append(url)

                if urls:
                    results = self.scrape_and_analyze(urls)
                    self.display_results(results)

            elif choice == "2":
                if not self.results:
                    print("No results yet. Scrape some pages first.")
                    continue

                pages = [self.scraper.scrape_url(r.url) for r in self.results]
                comparison = self.analyzer.compare_pages(pages)
                print(f"\n--- Comparison ---")
                print(json.dumps(comparison, indent=2))

            elif choice == "3":
                if self.results:
                    self.display_results(self.results)
                else:
                    print("No results yet.")

            elif choice == "4":
                if self.results:
                    self.save_results(self.results)
                else:
                    print("No results to save.")

            elif choice == "0":
                print("Goodbye!")
                break


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("AI Web Scraper & Summarizer - Demo Mode")
    print("=" * 60)

    cli = ScraperCLI()

    # Demo URLs (using mock data)
    demo_urls = [
        "https://example.com/ai-guide",
        "https://example.com/python-tips",
    ]

    # Scrape and analyze
    results = cli.scrape_and_analyze(demo_urls)

    # Display results
    cli.display_results(results)

    # Compare pages
    print(f"\n{'='*70}")
    print("  PAGE COMPARISON")
    print(f"{'='*70}")
    pages = [cli.scraper.scrape_url(url) for url in demo_urls]
    comparison = cli.analyzer.compare_pages(pages)
    print(json.dumps(comparison, indent=2))

    # Save results
    print(f"\n{'='*70}")
    print("  SAVING RESULTS")
    print(f"{'='*70}")
    cli.save_results(results)

    print("\n" + "=" * 60)
    print("Files saved: scrape_results.json, scrape_report.md, scrape_results.csv")
    print("To run interactive mode, uncomment: cli.run_interactive()")
    print("=" * 60)

    # Uncomment for interactive mode:
    # cli.run_interactive()
