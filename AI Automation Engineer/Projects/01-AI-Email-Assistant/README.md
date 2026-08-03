# AI Email Assistant

A CLI tool that uses AI (OpenAI) to categorize emails, draft replies, and summarize your inbox.

## Features

- **AI Email Categorization**: Automatically sorts emails into categories (urgent_work, work, personal, newsletter, social, billing, spam)
- **Priority Detection**: Assigns high/medium/low priority based on content
- **Smart Summaries**: One-line AI-generated summaries for quick scanning
- **Draft Replies**: AI-generated reply drafts with customizable tone (professional, casual, brief, detailed)
- **Inbox Summary**: Overview with category breakdown, action items, and urgent count
- **Search**: Keyword search across sender, subject, and body
- **Export**: JSON report export for further analysis

## Setup

### 1. Install Dependencies

```bash
pip install openai python-dotenv rich tabulate
```

### 2. Create Environment File

Create a `.env` file in this directory:

```
OPENAI_API_KEY=sk-your-openai-api-key-here
```

### 3. Run the App

```bash
# Demo mode (processes mock emails automatically)
python main.py

# Interactive CLI mode (uncomment cli.run() in main.py)
python main.py
```

## How to Run

The app works out of the box with mock email data -- no real email server needed.

**Demo Mode** (default): Automatically processes all emails and shows results.

**Interactive Mode**: Uncomment `cli.run()` at the bottom of `main.py` for a menu-driven interface where you can:
- Browse your inbox
- Read individual emails
- Ask AI to categorize everything
- Draft replies with different tones
- Search and export

## Project Structure

```
01-AI-Email-Assistant/
  main.py          # Main application code
  .env             # Your OpenAI API key (create this)
  README.md        # This file
```

## Learning Objectives

1. **OpenAI API Integration**: Making chat completion calls with system/user prompts
2. **Structured AI Output**: Getting JSON responses from AI (categorization)
3. **Prompt Engineering**: Writing prompts for classification, summarization, and generation
4. **CLI Application Design**: Building interactive terminal apps in Python
5. **Data Modeling**: Using Python dataclasses (similar to TypeScript interfaces)
6. **Error Handling**: Gracefully handling AI API failures and invalid JSON

## Customization

- **Add real emails**: Replace `generate_mock_emails()` with Gmail API or IMAP integration
- **Change categories**: Edit the system prompt in `categorize_email()`
- **Adjust AI model**: Change `self.model` in `AIEmailEngine` (try gpt-4o for better results)
- **Add more tones**: Extend the `draft_reply()` tone options

## Next Steps

After completing this project, you'll have the skills to:
- Connect to real email APIs (Gmail, Outlook)
- Build email automation workflows
- Create AI-powered notification systems
