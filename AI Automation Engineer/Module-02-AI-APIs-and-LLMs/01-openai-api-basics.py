"""
Module 2, Lesson 1: OpenAI API Basics
======================================
The OpenAI API is the most common starting point for AI automation.
This lesson covers everything you need for production use.

Setup: pip install openai
API Key: export OPENAI_API_KEY="sk-..."  (or set in .env)
"""

import os
import json
from typing import Optional

# =============================================================================
# 1. CLIENT SETUP
# =============================================================================
# Install: pip install openai python-dotenv

from openai import OpenAI

# Option A: Uses OPENAI_API_KEY env var automatically
client = OpenAI()

# Option B: Explicit key (useful for multiple keys or testing)
# client = OpenAI(api_key="sk-...")

# Option C: Load from .env file (like dotenv in Node)
# from dotenv import load_dotenv
# load_dotenv()
# client = OpenAI()  # picks up OPENAI_API_KEY from .env


# =============================================================================
# 2. CHAT COMPLETIONS -- The Core API
# =============================================================================
# This is 90% of what you'll use. It's a conversation-based API.

def simple_completion():
    """Most basic API call -- like calling an endpoint in Express."""
    response = client.chat.completions.create(
        model="gpt-4o-mini",  # cheaper model for learning; use gpt-4o for production
        messages=[
            {"role": "user", "content": "What is Python in one sentence?"}
        ],
    )
    # Extract the response text
    answer = response.choices[0].message.content
    print(f"Answer: {answer}")
    print(f"Tokens used: {response.usage.total_tokens}")
    return answer


# =============================================================================
# 3. MESSAGE ROLES: system, user, assistant
# =============================================================================

def roles_example():
    """The three roles control behavior:
    - system: Sets personality/rules (like configuring middleware)
    - user: The human's input
    - assistant: Previous AI responses (for multi-turn context)
    """
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a senior MERN stack developer who explains concepts "
                    "by comparing them to JavaScript/Node.js patterns. "
                    "Keep responses concise and code-focused."
                ),
            },
            {
                "role": "user",
                "content": "Explain Python decorators.",
            },
        ],
    )
    print(response.choices[0].message.content)


def multi_turn_conversation():
    """Simulate a conversation with history -- like chat in your apps.
    The API is stateless: you must send full history each time."""
    messages = [
        {"role": "system", "content": "You are a helpful coding assistant."},
        {"role": "user", "content": "What's a list comprehension in Python?"},
    ]

    # First turn
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
    )
    assistant_reply = response.choices[0].message.content
    print(f"AI: {assistant_reply[:150]}...")

    # Add assistant's reply to history
    messages.append({"role": "assistant", "content": assistant_reply})

    # Second turn -- AI remembers the context
    messages.append({"role": "user", "content": "Now show me the equivalent in JS."})
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
    )
    print(f"AI (follow-up): {response.choices[0].message.content[:150]}...")


# =============================================================================
# 4. KEY PARAMETERS
# =============================================================================

def parameters_demo():
    """Important parameters you'll tune for different use cases."""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Write a haiku about coding."}],

        # --- Temperature (0.0 - 2.0) ---
        # 0.0 = deterministic (for code gen, data extraction)
        # 0.7 = balanced (default, good for general use)
        # 1.5 = very creative (for brainstorming, creative writing)
        temperature=0.7,

        # --- Max Tokens ---
        # Limits response length. 1 token ~ 4 chars in English.
        # Set this to control costs and prevent runaway responses.
        max_tokens=150,

        # --- Top P (nucleus sampling) ---
        # Alternative to temperature. Use one or the other, not both.
        # top_p=0.9,

        # --- Stop sequences ---
        # Response stops when it generates any of these strings.
        # stop=["```", "\n\n"],

        # --- Presence/Frequency penalty (-2.0 to 2.0) ---
        # Reduce repetition in responses.
        # presence_penalty=0.6,
        # frequency_penalty=0.3,
    )
    print(response.choices[0].message.content)

    # Token usage breakdown (important for cost tracking!)
    usage = response.usage
    print(f"Prompt tokens: {usage.prompt_tokens}")
    print(f"Completion tokens: {usage.completion_tokens}")
    print(f"Total tokens: {usage.total_tokens}")


# =============================================================================
# 5. STREAMING RESPONSES
# =============================================================================

def streaming_example():
    """Stream tokens as they're generated -- like SSE in your Express apps.
    Essential for chatbot UIs where you want real-time output."""
    print("Streaming: ", end="", flush=True)

    stream = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Count from 1 to 10 with a word for each."}],
        stream=True,  # Enable streaming
    )

    full_response = ""
    for chunk in stream:
        # Each chunk has a delta (partial content)
        content = chunk.choices[0].delta.content
        if content:
            print(content, end="", flush=True)
            full_response += content

    print()  # newline after stream
    return full_response


# =============================================================================
# 6. ERROR HANDLING (Production-ready patterns)
# =============================================================================
from openai import (
    APIError,
    APIConnectionError,
    RateLimitError,
    AuthenticationError,
)
import time


def safe_completion(
    messages: list[dict],
    model: str = "gpt-4o-mini",
    max_retries: int = 3,
) -> Optional[str]:
    """Production-ready API call with comprehensive error handling."""
    for attempt in range(1, max_retries + 1):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                timeout=30,
            )
            return response.choices[0].message.content

        except AuthenticationError:
            # Bad API key -- don't retry
            print("ERROR: Invalid API key. Check your OPENAI_API_KEY.")
            return None

        except RateLimitError as e:
            # Too many requests -- wait and retry
            wait_time = 2 ** attempt
            print(f"Rate limited. Waiting {wait_time}s... (attempt {attempt})")
            time.sleep(wait_time)

        except APIConnectionError:
            # Network issue -- retry with backoff
            wait_time = 2 ** attempt
            print(f"Connection error. Retrying in {wait_time}s...")
            time.sleep(wait_time)

        except APIError as e:
            # Server-side error
            if e.status_code and e.status_code >= 500:
                print(f"Server error ({e.status_code}). Retrying...")
                time.sleep(2 ** attempt)
            else:
                print(f"API error: {e}")
                return None

    print(f"Failed after {max_retries} attempts.")
    return None


# =============================================================================
# 7. PRACTICAL HELPER: Reusable Chat Function
# =============================================================================

class ChatBot:
    """Reusable chatbot class -- like a service in your Express app."""

    def __init__(
        self,
        model: str = "gpt-4o-mini",
        system_prompt: str = "You are a helpful assistant.",
        max_history: int = 20,
    ):
        self.model = model
        self.system_prompt = system_prompt
        self.max_history = max_history
        self.history: list[dict] = []

    def chat(self, user_message: str, **kwargs) -> str:
        """Send a message and get a response. Maintains conversation history."""
        self.history.append({"role": "user", "content": user_message})

        # Trim history to prevent token overflow (keep recent messages)
        if len(self.history) > self.max_history:
            self.history = self.history[-self.max_history:]

        messages = [
            {"role": "system", "content": self.system_prompt},
            *self.history,
        ]

        response = safe_completion(messages, model=self.model, **kwargs)
        if response:
            self.history.append({"role": "assistant", "content": response})
        return response or "Error: No response generated."

    def reset(self):
        """Clear conversation history."""
        self.history = []

    def save_history(self, filepath: str):
        """Save conversation to JSON (like logging chats in MongoDB)."""
        with open(filepath, "w") as f:
            json.dump(self.history, f, indent=2)


# =============================================================================
# PRACTICE EXERCISES
# =============================================================================
if __name__ == "__main__":
    print("=" * 60)
    print("OPENAI API BASICS -- EXAMPLES")
    print("=" * 60)
    print("NOTE: Set OPENAI_API_KEY env var to run these examples.\n")

    # Check if API key is available
    if not os.environ.get("OPENAI_API_KEY"):
        print("No OPENAI_API_KEY found. Showing code structure only.")
        print("Set it with: export OPENAI_API_KEY='sk-...'")
        print("\nExamples that would run:")
        print("  1. simple_completion() -- basic chat call")
        print("  2. roles_example() -- system/user roles")
        print("  3. multi_turn_conversation() -- multi-turn chat")
        print("  4. parameters_demo() -- temperature, tokens")
        print("  5. streaming_example() -- real-time streaming")
        print("  6. ChatBot class -- reusable chatbot")
    else:
        # Uncomment the examples you want to run:
        print("\n--- Simple Completion ---")
        simple_completion()

        print("\n--- Roles ---")
        roles_example()

        print("\n--- Multi-turn ---")
        multi_turn_conversation()

        print("\n--- Parameters ---")
        parameters_demo()

        print("\n--- Streaming ---")
        streaming_example()

        print("\n--- ChatBot Class ---")
        bot = ChatBot(system_prompt="You are a Python tutor for JS developers.")
        print(bot.chat("What's the Python equivalent of Array.map()?"))
        print(bot.chat("Show me a more complex example."))

    print("\n--- Practice Challenges ---")
    print("1. Build a CLI chatbot using ChatBot class + input() loop")
    print("2. Create a code reviewer that takes a code snippet and returns feedback")
    print("3. Build a function that summarizes text with configurable length")
    print("4. Add token counting to ChatBot to estimate costs before sending")
