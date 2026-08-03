# AI Web Scraper & Summarizer

Scrape websites, extract content, and use AI to summarize, analyze sentiment, extract topics, and compare pages. Results are saved as JSON, Markdown, and CSV.

## Features

- **Web Scraping**: Fetch and extract clean text from any URL
- **AI Summarization**: Generate concise summaries of long articles
- **Key Point Extraction**: Pull out 3-5 main takeaways
- **Sentiment Analysis**: Detect positive/negative/neutral tone
- **Topic Extraction**: Identify main topics covered
- **Page Comparison**: Compare content across multiple URLs
- **Multi-format Export**: Save as JSON, Markdown report, and CSV
- **Caching**: Avoid re-scraping the same URL twice

## Setup

### 1. Install Dependencies

```bash
pip install openai requests beautifulsoup4 python-dotenv html2text rich
```

### 2. Create Environment File

```bash
# .env
OPENAI_API_KEY=sk-your-openai-api-key-here
```

### 3. Run

```bash
# Demo mode with sample URLs
python main.py

# Interactive mode (uncomment cli.run_interactive() in main.py)
python main.py
```

## How to Run

**Demo Mode**: Processes two sample articles and outputs analysis + comparison.

**Interactive Mode**: Menu-driven interface for:
- Scraping custom URLs
- Comparing multiple pages side-by-side
- Viewing and saving results

## Output Files

After running, you'll find:
- `scrape_results.json` -- Structured data for programmatic use
- `scrape_report.md` -- Human-readable Markdown report
- `scrape_results.csv` -- Spreadsheet-friendly format

## Customization

- **Real scraping**: The mock scraper can be replaced with `requests` + `BeautifulSoup` (see comments in code)
- **More analysis**: Add custom analysis prompts in `AIAnalyzer`
- **Batch processing**: Feed a list of URLs from a file
- **Scheduling**: Combine with `schedule` library to scrape on a timer
- **Different models**: Switch to `gpt-4o` for more nuanced analysis
