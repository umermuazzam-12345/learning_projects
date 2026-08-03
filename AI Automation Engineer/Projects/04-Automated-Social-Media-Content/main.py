"""
Project 04: Automated Social Media Content Generator
=====================================================

Generate social media posts for different platforms using AI:
- Twitter/X (280 char limit, hashtags, threads)
- LinkedIn (professional tone, longer form)
- Instagram (visual descriptions, hashtag strategy)

Features:
- Content calendar generation
- Hashtag research and generation
- Tone adaptation per platform
- CSV export for scheduling tools (Buffer, Hootsuite)
- Batch content generation
- Thread/carousel planning

Requirements (save as requirements.txt):
    openai==1.52.0
    python-dotenv==1.0.1
    rich==13.9.2

Setup:
    1. pip install openai python-dotenv rich
    2. Create .env with: OPENAI_API_KEY=sk-your-key-here
    3. python main.py
"""

import os
import csv
import json
import random
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from typing import Optional

# Uncomment when packages installed:
# from openai import OpenAI
# from dotenv import load_dotenv
# load_dotenv()


# =============================================================================
# DATA MODELS
# =============================================================================

@dataclass
class SocialPost:
    """Represents a single social media post."""
    platform: str                # twitter, linkedin, instagram
    content: str                 # The post text
    hashtags: list = field(default_factory=list)
    scheduled_date: str = ""
    scheduled_time: str = ""
    post_type: str = "text"      # text, thread, carousel, poll
    tone: str = "professional"
    topic: str = ""
    character_count: int = 0
    engagement_tips: list = field(default_factory=list)

    def __post_init__(self):
        self.character_count = len(self.content)


@dataclass
class ContentCalendar:
    """A week's worth of scheduled content."""
    week_start: str
    posts: list = field(default_factory=list)
    theme: str = ""
    goal: str = ""


# =============================================================================
# PLATFORM CONFIGS
# =============================================================================

PLATFORM_CONFIGS = {
    "twitter": {
        "max_chars": 280,
        "hashtag_count": 3,
        "best_times": ["9:00 AM", "12:00 PM", "5:00 PM"],
        "best_days": ["Tuesday", "Wednesday", "Thursday"],
        "tone": "conversational, punchy, use emojis sparingly",
        "tips": [
            "Ask questions to boost engagement",
            "Use 1-2 emojis max",
            "Start with a hook",
            "End with a CTA",
        ],
    },
    "linkedin": {
        "max_chars": 3000,
        "hashtag_count": 5,
        "best_times": ["8:00 AM", "10:00 AM", "12:00 PM"],
        "best_days": ["Tuesday", "Wednesday", "Thursday"],
        "tone": "professional, insightful, value-driven",
        "tips": [
            "Start with a bold statement or statistic",
            "Use line breaks for readability",
            "Share personal experience",
            "End with a question to drive comments",
        ],
    },
    "instagram": {
        "max_chars": 2200,
        "hashtag_count": 15,
        "best_times": ["11:00 AM", "2:00 PM", "7:00 PM"],
        "best_days": ["Monday", "Wednesday", "Friday"],
        "tone": "visual, inspiring, authentic, emoji-friendly",
        "tips": [
            "First line is the hook (shows in feed preview)",
            "Use line breaks and emojis",
            "Tell a story",
            "Put hashtags in first comment or at the end",
        ],
    },
}


# =============================================================================
# AI CONTENT GENERATOR
# =============================================================================

class ContentGenerator:
    """
    Generate social media content using AI.
    Adapts tone, length, and format per platform.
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
                temperature=0.8,  # Higher for creative content
            )
            return response.choices[0].message.content
        """
        return self._mock_response(system_prompt, user_prompt)

    def _mock_response(self, system_prompt: str, user_prompt: str) -> str:
        """Mock AI responses for demo."""
        if "twitter" in system_prompt.lower():
            return json.dumps({
                "content": "AI isn't replacing developers -- it's supercharging them. The devs who learn to work WITH AI will build 10x faster than those who ignore it. What's your AI workflow? #AIdev #coding",
                "hashtags": ["#AIdev", "#coding", "#webdev"],
                "engagement_tips": ["Asks a question", "Bold statement hook", "Short and punchy"],
            })
        elif "linkedin" in system_prompt.lower():
            return json.dumps({
                "content": "I spent 6 months integrating AI into my development workflow.\n\nHere's what changed:\n\n1. Code reviews went from 2 hours to 30 minutes\n2. Documentation that used to take a day now takes an hour\n3. Bug triage is 70% faster with AI-assisted analysis\n\nBut here's the thing most people miss:\n\nAI doesn't replace the thinking. It replaces the typing.\n\nYou still need to:\n- Understand the architecture\n- Make design decisions\n- Review AI suggestions critically\n\nThe developers who thrive will be the ones who treat AI as a junior pair programmer -- helpful, fast, but needs supervision.\n\nWhat's been your experience with AI in development?",
                "hashtags": ["#AI", "#SoftwareDevelopment", "#DevTools", "#Productivity", "#TechLeadership"],
                "engagement_tips": ["Personal story", "Numbered list", "Contrarian hook", "Question CTA"],
            })
        elif "instagram" in system_prompt.lower():
            return json.dumps({
                "content": "Stop scrolling. This changed how I code forever.\n\nI used to spend 3 hours writing boilerplate.\nNow AI does it in 30 seconds.\n\nBut it's not about being lazy --\nit's about focusing on what MATTERS:\n\nArchitecture. Design. User experience.\n\nSwipe to see my exact AI workflow\nthat saves me 10+ hours per week.\n\nSave this for later!\n\n.\n.\n.",
                "hashtags": ["#coding", "#developer", "#ai", "#programming", "#webdev", "#tech", "#softwareengineer", "#reactjs", "#python", "#javascript", "#codelife", "#devlife", "#learntocode", "#buildinpublic", "#techcommunity"],
                "engagement_tips": ["Stop scrolling hook", "Save CTA", "Swipe CTA for carousel"],
            })
        elif "hashtag" in system_prompt.lower():
            return json.dumps({
                "hashtags": {
                    "high_reach": ["#AI", "#tech", "#coding", "#developer", "#programming"],
                    "medium_reach": ["#webdev", "#python", "#javascript", "#reactjs", "#nodejs"],
                    "niche": ["#buildinpublic", "#devlife", "#AItools", "#MERNstack", "#learnAI"],
                },
                "strategy": "Mix 2 high-reach + 3 medium + 5 niche for best results",
            })
        elif "calendar" in system_prompt.lower():
            return json.dumps({
                "theme": "AI for Developers Week",
                "posts": [
                    {"day": "Monday", "platform": "twitter", "topic": "AI myth-busting", "type": "text"},
                    {"day": "Tuesday", "platform": "linkedin", "topic": "Personal AI workflow story", "type": "text"},
                    {"day": "Wednesday", "platform": "instagram", "topic": "AI tools carousel", "type": "carousel"},
                    {"day": "Thursday", "platform": "twitter", "topic": "Quick AI tip thread", "type": "thread"},
                    {"day": "Friday", "platform": "linkedin", "topic": "Weekly learnings recap", "type": "text"},
                ],
            })
        elif "thread" in system_prompt.lower():
            return json.dumps({
                "thread": [
                    "Thread: 5 AI tools that changed my dev workflow (and they're all free)\n\nLet me break it down:",
                    "1/ GitHub Copilot (free for students/OSS)\n\nI was skeptical. Then it wrote an entire regex validation function in 3 seconds.\n\nNow I can't code without it.",
                    "2/ ChatGPT for debugging\n\nPaste your error + code.\nGet a fix in 10 seconds.\n\nSaved me HOURS of Stack Overflow hunting.",
                    "3/ Cursor IDE\n\nVS Code + AI on steroids.\nIt reads your entire codebase and gives context-aware suggestions.\n\nFree tier is generous.",
                    "4/ Perplexity for research\n\nLike Google but it actually answers your question.\nPerfect for 'how to implement X in Y' searches.",
                    "5/ Claude for code review\n\nPaste your PR diff.\nGet thoughtful review comments.\n\nBetter than most human reviewers (sorry).",
                    "That's the toolkit!\n\nWhich ones do you already use?\nDrop a reply with YOUR favorite AI dev tools.\n\nRetweet to help a dev friend!",
                ],
            })
        return "{}"

    def generate_post(
        self,
        topic: str,
        platform: str,
        tone: str = None,
        custom_instructions: str = "",
    ) -> SocialPost:
        """Generate a single social media post."""
        config = PLATFORM_CONFIGS.get(platform, PLATFORM_CONFIGS["twitter"])
        tone = tone or config["tone"]

        system_prompt = f"""You are a social media content expert for {platform}.

Rules:
- Maximum {config['max_chars']} characters
- Tone: {tone}
- Include {config['hashtag_count']} relevant hashtags
- Follow these platform tips: {json.dumps(config['tips'])}

Return JSON with:
- "content": the post text
- "hashtags": list of hashtags
- "engagement_tips": list of engagement strategies used"""

        user_prompt = f"Create a {platform} post about: {topic}"
        if custom_instructions:
            user_prompt += f"\nAdditional instructions: {custom_instructions}"

        response = self._call_ai(system_prompt, user_prompt)

        try:
            data = json.loads(response)
        except json.JSONDecodeError:
            data = {"content": response, "hashtags": [], "engagement_tips": []}

        post = SocialPost(
            platform=platform,
            content=data.get("content", ""),
            hashtags=data.get("hashtags", []),
            tone=tone,
            topic=topic,
            post_type="text",
            engagement_tips=data.get("engagement_tips", []),
        )

        return post

    def generate_hashtags(self, topic: str, platform: str) -> dict:
        """Generate hashtag strategy for a topic."""
        system_prompt = """You are a hashtag strategy expert.
Return JSON with:
- "hashtags": { "high_reach": [...], "medium_reach": [...], "niche": [...] }
- "strategy": recommendation for mixing hashtag types"""

        response = self._call_ai(system_prompt, f"Hashtag strategy for {platform} about: {topic}")

        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"hashtags": {"high_reach": [], "medium_reach": [], "niche": []}}

    def generate_thread(self, topic: str, num_tweets: int = 7) -> list[str]:
        """Generate a Twitter/X thread."""
        system_prompt = f"""Create a Twitter thread with {num_tweets} tweets about the topic.
Each tweet must be under 280 characters.
First tweet should hook the reader. Last tweet should have a CTA.

Return JSON with "thread": [list of tweet strings]"""

        response = self._call_ai(system_prompt, f"Thread topic: {topic}")

        try:
            data = json.loads(response)
            return data.get("thread", [])
        except json.JSONDecodeError:
            return [response]

    def generate_content_calendar(
        self,
        theme: str,
        num_days: int = 5,
        platforms: list = None,
    ) -> ContentCalendar:
        """Generate a content calendar for the week."""
        platforms = platforms or ["twitter", "linkedin", "instagram"]

        system_prompt = f"""Create a {num_days}-day content calendar for social media.
Platforms: {', '.join(platforms)}
Return JSON with:
- "theme": overall theme
- "posts": [{{ "day": "...", "platform": "...", "topic": "...", "type": "text/thread/carousel" }}]"""

        response = self._call_ai(system_prompt, f"Theme: {theme}")

        try:
            data = json.loads(response)
        except json.JSONDecodeError:
            data = {"theme": theme, "posts": []}

        # Generate actual content for each planned post
        calendar = ContentCalendar(
            week_start=datetime.now().strftime("%Y-%m-%d"),
            theme=data.get("theme", theme),
            goal=f"Build authority around: {theme}",
        )

        for i, plan in enumerate(data.get("posts", [])):
            post = self.generate_post(
                topic=plan.get("topic", theme),
                platform=plan.get("platform", "twitter"),
            )
            post.post_type = plan.get("type", "text")

            # Schedule it
            post_date = datetime.now() + timedelta(days=i)
            config = PLATFORM_CONFIGS.get(post.platform, PLATFORM_CONFIGS["twitter"])
            post.scheduled_date = post_date.strftime("%Y-%m-%d")
            post.scheduled_time = random.choice(config["best_times"])

            calendar.posts.append(post)

        return calendar


# =============================================================================
# CSV EXPORTER (for Buffer, Hootsuite, etc.)
# =============================================================================

class CSVExporter:
    """Export posts for social media scheduling tools."""

    @staticmethod
    def export_for_buffer(posts: list[SocialPost], filename: str = "buffer_import.csv"):
        """
        Export in Buffer-compatible CSV format.
        Buffer accepts: Text, Date, Time, Platform
        """
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Text", "Date", "Time", "Platform"])

            for post in posts:
                # Append hashtags to content
                full_content = post.content
                if post.hashtags:
                    full_content += "\n\n" + " ".join(post.hashtags)

                writer.writerow([
                    full_content,
                    post.scheduled_date,
                    post.scheduled_time,
                    post.platform,
                ])

        print(f"  Exported {len(posts)} posts to: {filename}")
        return filename

    @staticmethod
    def export_for_hootsuite(posts: list[SocialPost], filename: str = "hootsuite_import.csv"):
        """Export in Hootsuite-compatible format."""
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Date", "Time", "Message", "Social Profile"])

            for post in posts:
                full_content = post.content
                if post.hashtags:
                    full_content += "\n\n" + " ".join(post.hashtags)

                writer.writerow([
                    post.scheduled_date,
                    post.scheduled_time,
                    full_content,
                    post.platform,
                ])

        print(f"  Exported {len(posts)} posts to: {filename}")
        return filename

    @staticmethod
    def export_full_report(posts: list[SocialPost], filename: str = "content_report.csv"):
        """Export a detailed report with all metadata."""
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "Platform", "Date", "Time", "Type", "Topic", "Tone",
                "Content", "Hashtags", "Character Count", "Engagement Tips"
            ])

            for post in posts:
                writer.writerow([
                    post.platform,
                    post.scheduled_date,
                    post.scheduled_time,
                    post.post_type,
                    post.topic,
                    post.tone,
                    post.content,
                    " ".join(post.hashtags),
                    post.character_count,
                    "; ".join(post.engagement_tips),
                ])

        print(f"  Exported detailed report: {filename}")
        return filename


# =============================================================================
# CLI APPLICATION
# =============================================================================

class SocialMediaCLI:
    """Interactive CLI for social media content generation."""

    def __init__(self):
        self.generator = ContentGenerator()
        self.exporter = CSVExporter()
        self.generated_posts = []

    def display_post(self, post: SocialPost, index: int = 0):
        """Display a single post nicely."""
        print(f"\n  --- [{post.platform.upper()}] Post #{index + 1} ---")
        print(f"  Type: {post.post_type} | Tone: {post.tone}")
        print(f"  Scheduled: {post.scheduled_date} {post.scheduled_time}")
        print(f"  Characters: {post.character_count}")
        print(f"\n  Content:")
        # Indent the content
        for line in post.content.split("\n"):
            print(f"    {line}")
        if post.hashtags:
            print(f"\n  Hashtags: {' '.join(post.hashtags)}")
        if post.engagement_tips:
            print(f"  Tips: {', '.join(post.engagement_tips)}")

    def generate_single_post(self):
        """Generate a single post interactively."""
        topic = input("\nTopic: ").strip() or "AI in software development"
        print("Platform options: twitter, linkedin, instagram")
        platform = input("Platform: ").strip() or "twitter"

        post = self.generator.generate_post(topic, platform)
        self.generated_posts.append(post)
        self.display_post(post, len(self.generated_posts) - 1)

    def generate_multi_platform(self):
        """Generate the same topic adapted for all platforms."""
        topic = input("\nTopic: ").strip() or "AI tools for developers"

        print(f"\nGenerating for all platforms: {topic}")
        for platform in ["twitter", "linkedin", "instagram"]:
            post = self.generator.generate_post(topic, platform)
            self.generated_posts.append(post)
            self.display_post(post, len(self.generated_posts) - 1)

    def generate_thread(self):
        """Generate a Twitter thread."""
        topic = input("\nThread topic: ").strip() or "AI tools that changed my dev workflow"
        tweets = self.generator.generate_thread(topic)

        print(f"\n  --- TWITTER THREAD ({len(tweets)} tweets) ---")
        for i, tweet in enumerate(tweets):
            print(f"\n  [{i+1}/{len(tweets)}] ({len(tweet)} chars)")
            print(f"    {tweet}")

    def generate_calendar(self):
        """Generate a weekly content calendar."""
        theme = input("\nWeekly theme: ").strip() or "AI for developers"
        calendar = self.generator.generate_content_calendar(theme)

        print(f"\n{'='*60}")
        print(f"  CONTENT CALENDAR: {calendar.theme}")
        print(f"  Week of: {calendar.week_start}")
        print(f"  Goal: {calendar.goal}")
        print(f"{'='*60}")

        for i, post in enumerate(calendar.posts):
            self.generated_posts.append(post)
            self.display_post(post, i)

    def export_posts(self):
        """Export all generated posts."""
        if not self.generated_posts:
            print("No posts generated yet.")
            return

        print(f"\nExporting {len(self.generated_posts)} posts...")
        self.exporter.export_for_buffer(self.generated_posts)
        self.exporter.export_full_report(self.generated_posts)

    def run(self):
        """Main application loop."""
        print("\n" + "=" * 60)
        print("  AI SOCIAL MEDIA CONTENT GENERATOR")
        print("=" * 60)

        while True:
            print("\n--- MENU ---")
            print("  1. Generate single post")
            print("  2. Generate for all platforms (same topic)")
            print("  3. Generate Twitter thread")
            print("  4. Generate weekly calendar")
            print("  5. Hashtag research")
            print("  6. View all posts")
            print("  7. Export to CSV")
            print("  0. Exit")

            choice = input("\nChoose: ").strip()

            if choice == "1":
                self.generate_single_post()
            elif choice == "2":
                self.generate_multi_platform()
            elif choice == "3":
                self.generate_thread()
            elif choice == "4":
                self.generate_calendar()
            elif choice == "5":
                topic = input("Topic for hashtags: ").strip() or "AI development"
                platform = input("Platform: ").strip() or "instagram"
                result = self.generator.generate_hashtags(topic, platform)
                print(json.dumps(result, indent=2))
            elif choice == "6":
                if self.generated_posts:
                    for i, post in enumerate(self.generated_posts):
                        self.display_post(post, i)
                else:
                    print("No posts yet.")
            elif choice == "7":
                self.export_posts()
            elif choice == "0":
                print("Goodbye!")
                break


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("AI Social Media Content Generator - Demo Mode")
    print("=" * 60)

    cli = SocialMediaCLI()

    # Demo 1: Generate for all platforms
    print("\n--- Multi-Platform Post Generation ---")
    topic = "Why every MERN developer should learn AI automation"
    for platform in ["twitter", "linkedin", "instagram"]:
        post = cli.generator.generate_post(topic, platform)
        cli.generated_posts.append(post)
        cli.display_post(post, len(cli.generated_posts) - 1)

    # Demo 2: Generate a thread
    print(f"\n{'='*60}")
    print("--- Twitter Thread ---")
    tweets = cli.generator.generate_thread("AI tools that changed my dev workflow")
    for i, tweet in enumerate(tweets):
        print(f"\n  [{i+1}/{len(tweets)}] ({len(tweet)} chars)")
        print(f"    {tweet}")

    # Demo 3: Hashtag research
    print(f"\n{'='*60}")
    print("--- Hashtag Research ---")
    hashtags = cli.generator.generate_hashtags("AI development", "instagram")
    print(json.dumps(hashtags, indent=2))

    # Demo 4: Content calendar
    print(f"\n{'='*60}")
    print("--- Weekly Content Calendar ---")
    calendar = cli.generator.generate_content_calendar("AI for developers")
    for i, post in enumerate(calendar.posts):
        cli.generated_posts.append(post)
        print(f"\n  Day {i+1} ({post.scheduled_date}):")
        print(f"    Platform: {post.platform}")
        print(f"    Type: {post.post_type}")
        print(f"    Content preview: {post.content[:80]}...")

    # Demo 5: Export
    print(f"\n{'='*60}")
    print("--- Export ---")
    cli.export_posts()

    print("\n" + "=" * 60)
    print("Files created: buffer_import.csv, content_report.csv")
    print("To run interactive mode, uncomment: cli.run()")
    print("=" * 60)

    # Uncomment for interactive mode:
    # cli.run()
