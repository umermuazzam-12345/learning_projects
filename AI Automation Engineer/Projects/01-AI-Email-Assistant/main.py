"""
Project 01: AI Email Assistant
===============================

A CLI tool that:
1. Reads emails (mock data for learning -- no real email server needed)
2. Categorizes them using AI (work, personal, spam, newsletter, urgent)
3. Drafts reply suggestions
4. Summarizes your inbox

Tech: OpenAI API, Python CLI

Requirements (save as requirements.txt):
    openai==1.52.0
    python-dotenv==1.0.1
    rich==13.9.2         # Beautiful terminal output (like chalk for Node)
    tabulate==0.9.0      # Table formatting

Setup:
    1. pip install openai python-dotenv rich tabulate
    2. Create .env with: OPENAI_API_KEY=sk-your-key-here
    3. python main.py
"""

import os
import json
import time
from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass, field

# Uncomment these when you have the packages installed:
# from openai import OpenAI
# from dotenv import load_dotenv
# from rich.console import Console
# from rich.table import Table
# from rich.panel import Panel
# load_dotenv()


# =============================================================================
# DATA MODELS
# =============================================================================

@dataclass
class Email:
    """Represents a single email message."""
    id: int
    sender: str
    sender_email: str
    subject: str
    body: str
    received_at: str
    is_read: bool = False
    category: str = ""
    priority: str = ""
    draft_reply: str = ""
    summary: str = ""


@dataclass
class InboxSummary:
    """Summary of the entire inbox."""
    total_emails: int = 0
    unread: int = 0
    categories: dict = field(default_factory=dict)
    urgent_count: int = 0
    action_items: list = field(default_factory=list)


# =============================================================================
# MOCK EMAIL DATA
# =============================================================================
# In production, you'd connect to Gmail API, Outlook API, or IMAP.
# For learning, we use realistic mock data.

def generate_mock_emails() -> list[Email]:
    """Generate realistic mock email data for testing."""

    emails = [
        Email(
            id=1,
            sender="Sarah Chen",
            sender_email="sarah.chen@techcorp.com",
            subject="URGENT: Production server down - need help ASAP",
            body="""Hi,

Our main production server went down at 3:45 PM. The API is returning 503 errors
and customers are complaining. We've tried restarting the Docker containers but
the database connection keeps timing out.

Can you look into this immediately? The error logs show connection pool exhaustion.

Thanks,
Sarah""",
            received_at="2024-01-15 15:52:00",
            is_read=False,
        ),
        Email(
            id=2,
            sender="Dev Weekly Newsletter",
            sender_email="newsletter@devweekly.com",
            subject="This Week in Tech: AI Agents, New React Features, and More",
            body="""Dev Weekly - Issue #247

Top Stories:
1. OpenAI releases new GPT-4o mini model with improved reasoning
2. React 19 RC is now available with new hooks
3. Docker Desktop 4.35 brings improved Kubernetes support
4. Python 3.13 performance improvements benchmarked

Read more at devweekly.com""",
            received_at="2024-01-15 08:00:00",
            is_read=True,
        ),
        Email(
            id=3,
            sender="Mike Johnson",
            sender_email="mike.j@gmail.com",
            subject="Dinner plans for Saturday?",
            body="""Hey!

Are we still on for dinner this Saturday? I was thinking we could try that
new Thai place downtown. Let me know what time works for you.

Also, did you finish that side project you were telling me about?

Mike""",
            received_at="2024-01-15 12:30:00",
            is_read=False,
        ),
        Email(
            id=4,
            sender="Priya Patel",
            sender_email="priya.p@techcorp.com",
            subject="Code review needed: PR #342 - Auth middleware refactor",
            body="""Hi,

I've submitted PR #342 for the authentication middleware refactor we discussed.
Key changes:
- Migrated from JWT to session-based auth
- Added rate limiting middleware
- Updated all protected routes
- Added unit tests (92% coverage)

Could you review it by end of day tomorrow? No rush if you're busy with
the sprint tasks.

Link: github.com/techcorp/app/pull/342

Thanks!
Priya""",
            received_at="2024-01-15 14:15:00",
            is_read=False,
        ),
        Email(
            id=5,
            sender="LinkedIn",
            sender_email="notifications@linkedin.com",
            subject="You have 5 new connection requests",
            body="""You have new activity on LinkedIn:

- Alex Morgan wants to connect
- TechRecruit Inc sent you a message
- Your post got 150 impressions
- 3 people endorsed your skills

Visit linkedin.com to see more.""",
            received_at="2024-01-15 09:00:00",
            is_read=True,
        ),
        Email(
            id=6,
            sender="Boss (David Kim)",
            sender_email="david.kim@techcorp.com",
            subject="Q1 Planning Meeting - Action Items",
            body="""Team,

Following our Q1 planning meeting, here are the action items:

1. Complete the API migration by Jan 31st (assigned: you)
2. Set up monitoring dashboards for new microservices
3. Document the deployment process for the AI features
4. Schedule knowledge sharing session on LangChain

Please update the project board by Friday.

Best,
David""",
            received_at="2024-01-15 10:45:00",
            is_read=False,
        ),
        Email(
            id=7,
            sender="AWS Billing",
            sender_email="billing@aws.amazon.com",
            subject="Your AWS bill for December: $847.32",
            body="""Your AWS billing summary for December 2024:

Total: $847.32

Breakdown:
- EC2 instances: $412.50
- RDS (PostgreSQL): $189.00
- S3 storage: $45.82
- Lambda executions: $67.00
- CloudFront: $133.00

This is 23% higher than November ($689.15).
Review your usage at console.aws.amazon.com/billing

AWS Billing Team""",
            received_at="2024-01-15 06:00:00",
            is_read=False,
        ),
        Email(
            id=8,
            sender="GitHub",
            sender_email="noreply@github.com",
            subject="[Security] Dependabot found 3 vulnerabilities in your repo",
            body="""Dependabot found the following vulnerabilities in techcorp/main-app:

CRITICAL: lodash < 4.17.21 - Prototype Pollution (CVE-2021-23337)
HIGH: express < 4.19.2 - Path traversal (CVE-2024-29041)
MEDIUM: axios < 1.7.4 - SSRF vulnerability

Automated pull requests have been created.
Review at github.com/techcorp/main-app/security""",
            received_at="2024-01-15 07:30:00",
            is_read=False,
        ),
    ]

    return emails


# =============================================================================
# AI ENGINE -- OpenAI Integration
# =============================================================================

class AIEmailEngine:
    """
    AI engine for email processing.
    Uses OpenAI to categorize, summarize, and draft replies.
    """

    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self.model = "gpt-4o-mini"
        # In production: self.client = OpenAI(api_key=self.api_key)
        self.client = None  # Mock mode for demo

    def _call_ai(self, system_prompt: str, user_prompt: str) -> str:
        """
        Call OpenAI API. Returns the AI response text.

        Real implementation:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.3,  # Low temp for consistent classification
            )
            return response.choices[0].message.content
        """
        # Mock responses for demo (remove this block when using real API)
        return self._mock_response(system_prompt, user_prompt)

    def _mock_response(self, system_prompt: str, user_prompt: str) -> str:
        """Mock AI responses for demo purposes."""
        if "categorize" in system_prompt.lower():
            if "urgent" in user_prompt.lower() or "down" in user_prompt.lower():
                return json.dumps({"category": "urgent_work", "priority": "high", "confidence": 0.95})
            elif "newsletter" in user_prompt.lower() or "weekly" in user_prompt.lower():
                return json.dumps({"category": "newsletter", "priority": "low", "confidence": 0.92})
            elif "dinner" in user_prompt.lower() or "plans" in user_prompt.lower():
                return json.dumps({"category": "personal", "priority": "medium", "confidence": 0.88})
            elif "review" in user_prompt.lower() or "PR" in user_prompt.lower():
                return json.dumps({"category": "work", "priority": "medium", "confidence": 0.90})
            elif "security" in user_prompt.lower() or "vulnerability" in user_prompt.lower():
                return json.dumps({"category": "urgent_work", "priority": "high", "confidence": 0.93})
            elif "billing" in user_prompt.lower() or "bill" in user_prompt.lower():
                return json.dumps({"category": "billing", "priority": "medium", "confidence": 0.91})
            elif "linkedin" in user_prompt.lower():
                return json.dumps({"category": "social", "priority": "low", "confidence": 0.94})
            else:
                return json.dumps({"category": "work", "priority": "medium", "confidence": 0.85})
        elif "summarize" in system_prompt.lower():
            return "Email discusses key topics requiring attention and follow-up."
        elif "reply" in system_prompt.lower() or "draft" in system_prompt.lower():
            return "Thank you for reaching out. I'll look into this and get back to you shortly."
        return "Processed."

    def categorize_email(self, email: Email) -> dict:
        """
        Categorize an email using AI.

        Categories: urgent_work, work, personal, newsletter, social, billing, spam
        Priority: high, medium, low
        """
        system_prompt = """You are an email categorization assistant.
Categorize the email and return a JSON object with:
- "category": one of [urgent_work, work, personal, newsletter, social, billing, spam]
- "priority": one of [high, medium, low]
- "confidence": float between 0 and 1

Return ONLY the JSON object, no other text."""

        user_prompt = f"""From: {email.sender} <{email.sender_email}>
Subject: {email.subject}
Body: {email.body[:500]}"""

        response = self._call_ai(system_prompt, user_prompt)

        try:
            result = json.loads(response)
            email.category = result.get("category", "unknown")
            email.priority = result.get("priority", "medium")
            return result
        except json.JSONDecodeError:
            email.category = "unknown"
            email.priority = "medium"
            return {"category": "unknown", "priority": "medium", "confidence": 0}

    def summarize_email(self, email: Email) -> str:
        """Generate a one-line summary of an email."""
        system_prompt = """Summarize this email in one concise sentence (max 100 chars).
Focus on the key action or information."""

        user_prompt = f"Subject: {email.subject}\n\n{email.body[:500]}"

        summary = self._call_ai(system_prompt, user_prompt)
        email.summary = summary
        return summary

    def draft_reply(self, email: Email, tone: str = "professional") -> str:
        """
        Draft a reply to an email.

        Tones: professional, casual, brief, detailed
        """
        system_prompt = f"""Draft a {tone} email reply. Keep it concise and helpful.
Do NOT include subject line or email headers.
Just the body of the reply."""

        user_prompt = f"""Original email:
From: {email.sender}
Subject: {email.subject}
Body: {email.body}

Draft a {tone} reply:"""

        reply = self._call_ai(system_prompt, user_prompt)
        email.draft_reply = reply
        return reply

    def generate_inbox_summary(self, emails: list[Email]) -> InboxSummary:
        """Generate a summary of the entire inbox."""
        summary = InboxSummary(
            total_emails=len(emails),
            unread=sum(1 for e in emails if not e.is_read),
        )

        # Count categories
        for email in emails:
            cat = email.category or "uncategorized"
            summary.categories[cat] = summary.categories.get(cat, 0) + 1

        # Count urgent
        summary.urgent_count = sum(
            1 for e in emails if e.priority == "high"
        )

        # Extract action items from work emails
        for email in emails:
            if email.category in ("urgent_work", "work") and email.priority in ("high", "medium"):
                summary.action_items.append({
                    "from": email.sender,
                    "subject": email.subject,
                    "priority": email.priority,
                })

        return summary


# =============================================================================
# CLI INTERFACE
# =============================================================================

class EmailAssistantCLI:
    """
    Command-line interface for the Email Assistant.

    Like building a CLI with Inquirer.js in Node, but in Python.
    """

    def __init__(self):
        self.engine = AIEmailEngine()
        self.emails = generate_mock_emails()
        self.processed = False

    def display_header(self):
        """Display the app header."""
        print("\n" + "=" * 60)
        print("  AI EMAIL ASSISTANT")
        print("  Powered by OpenAI | Built with Python")
        print("=" * 60)

    def display_menu(self):
        """Display the main menu."""
        print("\n--- MENU ---")
        print("  1. View Inbox")
        print("  2. Categorize All Emails (AI)")
        print("  3. Summarize Inbox (AI)")
        print("  4. Read an Email")
        print("  5. Draft Reply (AI)")
        print("  6. View Inbox Summary")
        print("  7. Search Emails")
        print("  8. Export Report")
        print("  0. Exit")
        print()

    def process_all_emails(self):
        """Run AI categorization on all emails."""
        print("\nCategorizing emails with AI...")
        for email in self.emails:
            result = self.engine.categorize_email(email)
            self.engine.summarize_email(email)
            cat = result.get("category", "unknown")
            pri = result.get("priority", "?")
            conf = result.get("confidence", 0)
            print(f"  [{pri.upper():6}] {email.subject[:45]:45} -> {cat} ({conf:.0%})")
        self.processed = True
        print(f"\nProcessed {len(self.emails)} emails.")

    def display_inbox(self):
        """Display all emails in a table format."""
        print(f"\n{'='*80}")
        print(f"  INBOX ({len(self.emails)} emails, {sum(1 for e in self.emails if not e.is_read)} unread)")
        print(f"{'='*80}")
        print(f"  {'ID':>3} {'Read':4} {'Priority':8} {'Category':12} {'From':20} {'Subject'}")
        print(f"  {'-'*3} {'-'*4} {'-'*8} {'-'*12} {'-'*20} {'-'*30}")

        for email in self.emails:
            read_marker = "  " if email.is_read else "* "
            priority = email.priority.upper() if email.priority else "---"
            category = email.category if email.category else "---"
            print(
                f"  {email.id:>3} {read_marker:4} {priority:8} {category:12} "
                f"{email.sender[:20]:20} {email.subject[:35]}"
            )

    def read_email(self, email_id: int):
        """Display a single email."""
        email = next((e for e in self.emails if e.id == email_id), None)
        if not email:
            print(f"Email #{email_id} not found.")
            return

        email.is_read = True

        print(f"\n{'='*60}")
        print(f"  From: {email.sender} <{email.sender_email}>")
        print(f"  Subject: {email.subject}")
        print(f"  Date: {email.received_at}")
        print(f"  Category: {email.category or 'Not categorized'}")
        print(f"  Priority: {email.priority or 'Not set'}")
        print(f"{'='*60}")
        print(f"\n{email.body}")

        if email.summary:
            print(f"\n--- AI Summary ---")
            print(f"  {email.summary}")

        if email.draft_reply:
            print(f"\n--- Draft Reply ---")
            print(f"  {email.draft_reply}")

    def draft_reply_interactive(self):
        """Interactive reply drafting."""
        try:
            email_id = int(input("\nEnter email ID to reply to: "))
        except ValueError:
            print("Invalid ID.")
            return

        email = next((e for e in self.emails if e.id == email_id), None)
        if not email:
            print(f"Email #{email_id} not found.")
            return

        print(f"\nDrafting reply to: {email.subject}")
        print("Tone options: professional, casual, brief, detailed")
        tone = input("Choose tone (default: professional): ").strip() or "professional"

        reply = self.engine.draft_reply(email, tone=tone)
        print(f"\n--- Draft Reply ({tone}) ---")
        print(reply)
        print("\n(In production, this would open your email client or send via API)")

    def display_summary(self):
        """Display inbox summary."""
        if not self.processed:
            print("Run categorization first (option 2).")
            return

        summary = self.engine.generate_inbox_summary(self.emails)

        print(f"\n{'='*60}")
        print("  INBOX SUMMARY")
        print(f"{'='*60}")
        print(f"  Total emails: {summary.total_emails}")
        print(f"  Unread: {summary.unread}")
        print(f"  Urgent: {summary.urgent_count}")
        print(f"\n  Categories:")
        for cat, count in sorted(summary.categories.items()):
            bar = "#" * (count * 3)
            print(f"    {cat:15} {count:3} {bar}")

        if summary.action_items:
            print(f"\n  Action Items ({len(summary.action_items)}):")
            for item in summary.action_items:
                print(f"    [{item['priority'].upper()}] {item['from']}: {item['subject'][:40]}")

    def search_emails(self):
        """Search emails by keyword."""
        query = input("\nSearch query: ").strip().lower()
        if not query:
            return

        results = [
            e for e in self.emails
            if query in e.subject.lower()
            or query in e.body.lower()
            or query in e.sender.lower()
        ]

        if not results:
            print(f"  No emails matching '{query}'")
            return

        print(f"\n  Found {len(results)} emails matching '{query}':")
        for email in results:
            print(f"    [{email.id}] {email.sender}: {email.subject[:50]}")

    def export_report(self):
        """Export inbox report as JSON."""
        report = {
            "generated_at": datetime.now().isoformat(),
            "total_emails": len(self.emails),
            "emails": [],
        }

        for email in self.emails:
            report["emails"].append({
                "id": email.id,
                "sender": email.sender,
                "subject": email.subject,
                "category": email.category,
                "priority": email.priority,
                "is_read": email.is_read,
                "summary": email.summary,
            })

        filename = f"inbox_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, "w") as f:
            json.dump(report, f, indent=2)

        print(f"\n  Report exported to: {filename}")

    def run(self):
        """Main application loop."""
        self.display_header()

        while True:
            self.display_menu()
            choice = input("Choose an option: ").strip()

            if choice == "1":
                self.display_inbox()
            elif choice == "2":
                self.process_all_emails()
            elif choice == "3":
                self.process_all_emails()
                self.display_summary()
            elif choice == "4":
                try:
                    email_id = int(input("Enter email ID: "))
                    self.read_email(email_id)
                except ValueError:
                    print("Invalid ID.")
            elif choice == "5":
                self.draft_reply_interactive()
            elif choice == "6":
                self.display_summary()
            elif choice == "7":
                self.search_emails()
            elif choice == "8":
                self.export_report()
            elif choice == "0":
                print("\nGoodbye!")
                break
            else:
                print("Invalid option. Try again.")


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    # Quick demo mode: process emails and show results
    print("=" * 60)
    print("AI Email Assistant - Demo Mode")
    print("=" * 60)

    cli = EmailAssistantCLI()

    # Auto-process all emails
    cli.process_all_emails()

    # Show inbox
    cli.display_inbox()

    # Show summary
    cli.display_summary()

    # Draft a reply to the urgent email
    print("\n--- Drafting reply to urgent email ---")
    urgent_email = cli.emails[0]  # The production server down email
    reply = cli.engine.draft_reply(urgent_email, tone="professional")
    print(f"To: {urgent_email.sender}")
    print(f"Re: {urgent_email.subject}")
    print(f"\n{reply}")

    # Export report
    print("\n--- Exporting Report ---")
    cli.export_report()

    print("\n" + "=" * 60)
    print("To run the interactive CLI, uncomment the line below:")
    print("  # cli.run()")
    print("=" * 60)

    # Uncomment to run interactive mode:
    # cli.run()
