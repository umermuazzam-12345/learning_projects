# Automated Social Media Content Generator

Generate platform-optimized social media content using AI. Creates posts for Twitter/X, LinkedIn, and Instagram with proper tone, character limits, hashtag strategies, and content calendars.

## Features

- **Multi-Platform Posts**: Generate the same topic adapted for Twitter, LinkedIn, and Instagram
- **Twitter Threads**: Generate multi-tweet threads with hooks and CTAs
- **Hashtag Strategy**: AI-generated hashtag recommendations (high-reach, medium, niche)
- **Content Calendar**: Weekly content planning with scheduled dates and times
- **Tone Adaptation**: Automatically adjusts tone per platform
- **CSV Export**: Compatible with Buffer and Hootsuite import formats
- **Engagement Tips**: Each post includes engagement strategy recommendations

## Setup

### 1. Install Dependencies

```bash
pip install openai python-dotenv rich
```

### 2. Create Environment File

```bash
# .env
OPENAI_API_KEY=sk-your-openai-api-key-here
```

### 3. Run

```bash
python main.py
```

## How to Run

**Demo Mode** (default): Generates sample posts for all platforms, a Twitter thread, hashtag research, and a weekly calendar. Exports CSV files.

**Interactive Mode**: Uncomment `cli.run()` for a menu-driven interface.

## Output Files

- `buffer_import.csv` -- Import directly into Buffer for scheduling
- `content_report.csv` -- Full report with metadata, hashtags, and engagement tips

## Customization

- **Add platforms**: Add new entries to `PLATFORM_CONFIGS` dict
- **Change tone**: Pass custom `tone` parameter to `generate_post()`
- **Adjust timing**: Modify `best_times` and `best_days` in platform configs
- **Custom prompts**: Edit system prompts in `ContentGenerator` methods
- **Brand voice**: Add brand guidelines to the system prompt for consistent voice

## Platform Guidelines Built In

| Platform  | Max Chars | Hashtags | Tone                        |
|-----------|-----------|----------|-----------------------------|
| Twitter/X | 280       | 3        | Conversational, punchy      |
| LinkedIn  | 3,000     | 5        | Professional, insightful    |
| Instagram | 2,200     | 15       | Visual, inspiring, authentic|
