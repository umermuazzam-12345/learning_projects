"""
Module 2, Lesson 3: Anthropic Claude API
=========================================
Claude is Anthropic's frontier model. The API is similar to OpenAI's
but has key differences you need to know.

Setup: pip install anthropic
API Key: export ANTHROPIC_API_KEY="sk-ant-..."
"""

import os
import json
from typing import Optional

# =============================================================================
# 1. CLIENT SETUP
# =============================================================================
# Install: pip install anthropic

from anthropic import Anthropic

# Uses ANTHROPIC_API_KEY env var automatically
client = Anthropic()

# Explicit key:
# client = Anthropic(api_key="sk-ant-...")


# =============================================================================
# 2. BASIC MESSAGES API
# =============================================================================
# KEY DIFFERENCE: Claude uses a separate `system` parameter, not a system message
# in the messages list like OpenAI does.

def simple_message():
    """Basic Claude API call."""
    message = client.messages.create(
        model="claude-sonnet-4-20250514",  # or claude-3-haiku, claude-3-opus
        max_tokens=1024,  # REQUIRED in Claude (optional in OpenAI)
        messages=[
            {"role": "user", "content": "What is Python in one sentence?"},
        ],
    )
    # Response structure differs from OpenAI
    # OpenAI:  response.choices[0].message.content  (string)
    # Claude:  message.content[0].text  (list of content blocks)
    print(f"Answer: {message.content[0].text}")
    print(f"Stop reason: {message.stop_reason}")  # "end_turn", "max_tokens", etc.
    print(f"Input tokens: {message.usage.input_tokens}")
    print(f"Output tokens: {message.usage.output_tokens}")
    return message.content[0].text


# =============================================================================
# 3. SYSTEM PROMPTS (Different from OpenAI!)
# =============================================================================

def system_prompt_example():
    """In Claude, system prompt is a TOP-LEVEL parameter, not a message role.
    OpenAI: messages=[{"role": "system", "content": "..."}]
    Claude: system="..."  (separate parameter)
    """
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        system=(  # <-- separate parameter, NOT in messages list
            "You are a MERN stack expert helping a developer learn Python. "
            "Always compare Python concepts to their JavaScript equivalents. "
            "Use code examples in both languages."
        ),
        messages=[
            {"role": "user", "content": "How do Python classes compare to JS classes?"},
        ],
    )
    print(message.content[0].text)


def multi_turn_conversation():
    """Multi-turn works the same as OpenAI -- send full history.
    Messages must alternate: user, assistant, user, assistant, ..."""
    messages = [
        {"role": "user", "content": "What's a Python decorator?"},
    ]

    # First turn
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        system="You are a concise Python tutor.",
        messages=messages,
    )
    assistant_text = response.content[0].text
    print(f"Turn 1: {assistant_text[:150]}...")

    # Add to history and continue
    messages.append({"role": "assistant", "content": assistant_text})
    messages.append({"role": "user", "content": "Show me a practical example."})

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        system="You are a concise Python tutor.",
        messages=messages,
    )
    print(f"Turn 2: {response.content[0].text[:150]}...")


# =============================================================================
# 4. STREAMING
# =============================================================================

def streaming_example():
    """Stream responses token by token -- similar to OpenAI streaming
    but uses a different event structure."""
    print("Streaming: ", end="", flush=True)

    full_response = ""
    # Claude uses a context manager for streaming
    with client.messages.stream(
        model="claude-sonnet-4-20250514",
        max_tokens=256,
        messages=[
            {"role": "user", "content": "List 5 Python libraries for AI automation."},
        ],
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
            full_response += text

    print()  # newline
    return full_response


def streaming_with_events():
    """Access all stream events for fine-grained control."""
    with client.messages.stream(
        model="claude-sonnet-4-20250514",
        max_tokens=256,
        messages=[{"role": "user", "content": "Hello!"}],
    ) as stream:
        for event in stream:
            # Events: message_start, content_block_start, content_block_delta,
            #         content_block_stop, message_delta, message_stop
            pass
        # Get the final assembled message
        final_message = stream.get_final_message()
        print(f"Final: {final_message.content[0].text}")
        print(f"Total tokens: {final_message.usage.input_tokens + final_message.usage.output_tokens}")


# =============================================================================
# 5. TOOL USE (Function Calling)
# =============================================================================
# Claude's tool use is similar to OpenAI's function calling.
# You define tools, Claude decides when to call them, you execute and return results.

def tool_use_example():
    """Define tools that Claude can use -- like defining API routes that
    the model can call. Similar to OpenAI function calling."""

    # Define available tools (like defining your API endpoints)
    tools = [
        {
            "name": "get_weather",
            "description": "Get the current weather for a given location.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "City and state, e.g., 'San Francisco, CA'",
                    },
                    "unit": {
                        "type": "string",
                        "enum": ["celsius", "fahrenheit"],
                        "description": "Temperature unit",
                    },
                },
                "required": ["location"],
            },
        },
        {
            "name": "search_database",
            "description": "Search the user database by name or email.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search term"},
                    "field": {
                        "type": "string",
                        "enum": ["name", "email"],
                        "description": "Field to search",
                    },
                },
                "required": ["query"],
            },
        },
    ]

    # Claude will decide if it needs to use a tool
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        tools=tools,
        messages=[
            {"role": "user", "content": "What's the weather in New York?"},
        ],
    )

    # Check if Claude wants to use a tool
    for block in response.content:
        if block.type == "tool_use":
            print(f"Claude wants to call: {block.name}")
            print(f"With arguments: {json.dumps(block.input, indent=2)}")
            print(f"Tool use ID: {block.id}")

            # In production, you'd execute the actual function here:
            # result = get_weather(**block.input)

            # Then send the result back to Claude
            tool_result_response = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1024,
                tools=tools,
                messages=[
                    {"role": "user", "content": "What's the weather in New York?"},
                    {"role": "assistant", "content": response.content},
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": json.dumps({
                                    "temperature": 72,
                                    "unit": "fahrenheit",
                                    "conditions": "partly cloudy",
                                }),
                            }
                        ],
                    },
                ],
            )
            print(f"Final answer: {tool_result_response.content[0].text}")

        elif block.type == "text":
            print(f"Text response: {block.text}")


# =============================================================================
# 6. OPENAI vs CLAUDE API -- Side-by-side Comparison
# =============================================================================

COMPARISON = """
Feature          | OpenAI                              | Claude (Anthropic)
=================|=====================================|====================================
Install          | pip install openai                   | pip install anthropic
Client           | OpenAI()                             | Anthropic()
Env var          | OPENAI_API_KEY                       | ANTHROPIC_API_KEY
System prompt    | messages=[{"role":"system",...}]      | system="..." (top-level param)
Response text    | response.choices[0].message.content  | message.content[0].text
Max tokens       | Optional (default varies)            | REQUIRED
Streaming        | stream=True, iterate chunks          | messages.stream(), context manager
Function calling | tools=[{"type":"function",...}]       | tools=[{"name":...,"input_schema"}]
Token counting   | response.usage.total_tokens          | message.usage.input_tokens + output
Models           | gpt-4o, gpt-4o-mini                  | claude-sonnet, claude-haiku, opus
JSON mode        | response_format={"type":"json_obj"}  | Use tool_use or prompt for JSON
Stop reason      | response.choices[0].finish_reason    | message.stop_reason
"""


# =============================================================================
# 7. PRODUCTION HELPER: Unified AI Client
# =============================================================================

class UnifiedAIClient:
    """Wrapper that works with both OpenAI and Claude.
    Like creating an adapter pattern in your Express middleware."""

    def __init__(self, provider: str = "claude", model: Optional[str] = None):
        self.provider = provider
        if provider == "claude":
            self.client = Anthropic()
            self.model = model or "claude-sonnet-4-20250514"
        elif provider == "openai":
            from openai import OpenAI as OAI
            self.client = OAI()
            self.model = model or "gpt-4o-mini"
        else:
            raise ValueError(f"Unknown provider: {provider}")

    def chat(
        self,
        user_message: str,
        system_prompt: str = "You are a helpful assistant.",
        max_tokens: int = 1024,
        temperature: float = 0.7,
    ) -> str:
        """Unified chat interface -- same call regardless of provider."""
        if self.provider == "claude":
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[{"role": "user", "content": user_message}],
                temperature=temperature,
            )
            return response.content[0].text

        else:  # openai
            response = self.client.chat.completions.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
            )
            return response.choices[0].message.content


# =============================================================================
# PRACTICE EXERCISES
# =============================================================================
if __name__ == "__main__":
    print("=" * 60)
    print("ANTHROPIC CLAUDE API -- EXAMPLES")
    print("=" * 60)

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("No ANTHROPIC_API_KEY found. Showing structure only.\n")
        print("Set it with: export ANTHROPIC_API_KEY='sk-ant-...'")
        print(COMPARISON)
        print("\nExamples that would run:")
        print("  1. simple_message() -- basic API call")
        print("  2. system_prompt_example() -- system prompt usage")
        print("  3. multi_turn_conversation() -- multi-turn chat")
        print("  4. streaming_example() -- real-time streaming")
        print("  5. tool_use_example() -- function calling")
        print("  6. UnifiedAIClient -- provider-agnostic wrapper")
    else:
        print("\n--- Basic Message ---")
        simple_message()

        print("\n--- System Prompt ---")
        system_prompt_example()

        print("\n--- Multi-turn ---")
        multi_turn_conversation()

        print("\n--- Streaming ---")
        streaming_example()

        print("\n--- Tool Use ---")
        tool_use_example()

        print("\n--- API Comparison ---")
        print(COMPARISON)

    print("\n--- Practice Challenges ---")
    print("1. Build a CLI chatbot using Claude with conversation history")
    print("2. Implement a tool-use loop that handles multiple tool calls")
    print("3. Create a function that tries Claude first, falls back to OpenAI")
    print("4. Build a streaming chat UI that works with both providers")
