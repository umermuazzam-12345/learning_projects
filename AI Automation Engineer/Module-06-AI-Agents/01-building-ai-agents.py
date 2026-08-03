"""
Module 06 - Lesson 01: Building AI Agents from Scratch
========================================================
No frameworks. Pure Python. Understand what's under the hood before
using LangChain/CrewAI. An agent is just a loop: Think -> Act -> Observe.

This is the ReAct pattern (Reasoning + Acting) implemented from scratch.

Prerequisites: pip install openai
"""

import json
import re
from datetime import datetime
from typing import Any, Callable

# =============================================================================
# 1. WHAT IS AN AI AGENT?
# =============================================================================
#
# An agent is an LLM in a loop that can use tools.
#
# Express analogy: Imagine a request handler that:
#   1. Reads the request (user query)
#   2. Decides which middleware/service to call (tool selection)
#   3. Calls it and reads the response (tool execution)
#   4. Decides if it needs more info or can respond (loop)
#   5. Sends the final response
#
# That's literally an AI agent.
#
# The ReAct Loop:
#   THOUGHT -> ACTION -> OBSERVATION -> THOUGHT -> ... -> FINAL ANSWER
# =============================================================================


# =============================================================================
# 2. TOOL REGISTRY - Like Express route registration
# =============================================================================

class Tool:
    """A tool the agent can use. Like registering an Express route handler."""

    def __init__(self, name: str, description: str, func: Callable, parameters: dict = None):
        self.name = name
        self.description = description
        self.func = func
        self.parameters = parameters or {}

    def execute(self, **kwargs) -> str:
        try:
            result = self.func(**kwargs)
            return json.dumps(result) if not isinstance(result, str) else result
        except Exception as e:
            return f"Error: {str(e)}"

    def to_schema(self) -> dict:
        """Convert to the format LLMs expect for function calling."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": self.parameters,
                    "required": list(self.parameters.keys()),
                },
            },
        }


class ToolRegistry:
    """Registry of available tools. Like an Express Router."""

    def __init__(self):
        self.tools: dict[str, Tool] = {}

    def register(self, name: str, description: str, parameters: dict = None):
        """Decorator to register a tool. Like @app.get('/path')."""
        def decorator(func: Callable):
            self.tools[name] = Tool(name, description, func, parameters)
            return func
        return decorator

    def get(self, name: str) -> Tool | None:
        return self.tools.get(name)

    def list_tools(self) -> list[dict]:
        return [tool.to_schema() for tool in self.tools.values()]

    def get_tool_descriptions(self) -> str:
        lines = []
        for tool in self.tools.values():
            params = ", ".join(f"{k}: {v.get('type', 'string')}" for k, v in tool.parameters.items())
            lines.append(f"- {tool.name}({params}): {tool.description}")
        return "\n".join(lines)


# =============================================================================
# 3. DEFINE TOOLS - Real, working tools
# =============================================================================

registry = ToolRegistry()


@registry.register(
    "calculator",
    "Evaluate a math expression. Use for any calculations.",
    {"expression": {"type": "string", "description": "Math expression like '2 + 3 * 4'"}},
)
def calculator(expression: str) -> dict:
    # Safely evaluate math expressions
    allowed = set("0123456789+-*/.() ")
    if not all(c in allowed for c in expression):
        return {"error": "Invalid characters in expression"}
    result = eval(expression)  # Safe because we filtered chars
    return {"expression": expression, "result": result}


@registry.register(
    "get_weather",
    "Get current weather for a city.",
    {"city": {"type": "string", "description": "City name"}},
)
def get_weather(city: str) -> dict:
    # Mock weather data (replace with real API call)
    weather_data = {
        "new york": {"temp": 72, "condition": "Sunny", "humidity": 45},
        "london": {"temp": 59, "condition": "Cloudy", "humidity": 78},
        "tokyo": {"temp": 68, "condition": "Clear", "humidity": 55},
    }
    data = weather_data.get(city.lower(), {"temp": 65, "condition": "Unknown", "humidity": 50})
    return {"city": city, **data}


@registry.register(
    "search_database",
    "Search for records in the database by keyword.",
    {"query": {"type": "string", "description": "Search query"}},
)
def search_database(query: str) -> dict:
    # Mock database (replace with real DB query)
    records = [
        {"id": 1, "title": "Python Automation Guide", "category": "tech"},
        {"id": 2, "title": "AI Agent Architecture", "category": "ai"},
        {"id": 3, "title": "Web Scraping Best Practices", "category": "tech"},
        {"id": 4, "title": "Machine Learning Basics", "category": "ai"},
    ]
    results = [r for r in records if query.lower() in r["title"].lower() or query.lower() in r["category"]]
    return {"query": query, "results": results, "count": len(results)}


@registry.register(
    "save_note",
    "Save a note or finding for the user.",
    {"content": {"type": "string", "description": "Note content"}},
)
def save_note(content: str) -> dict:
    timestamp = datetime.now().isoformat()
    return {"saved": True, "content": content, "timestamp": timestamp}


# =============================================================================
# 4. MEMORY MANAGEMENT - Conversation and working memory
# =============================================================================

class AgentMemory:
    """
    Agent memory management. Like Redux state but for an AI agent.
    - Short-term: current conversation
    - Working: intermediate results during a task
    """

    def __init__(self, max_history: int = 20):
        self.conversation: list[dict] = []   # Chat history
        self.working: dict[str, Any] = {}    # Scratch pad for current task
        self.max_history = max_history

    def add_message(self, role: str, content: str):
        self.conversation.append({"role": role, "content": content})
        # Sliding window - keep recent history (like a ring buffer)
        if len(self.conversation) > self.max_history:
            # Keep system message + recent messages
            system = [m for m in self.conversation if m["role"] == "system"]
            recent = self.conversation[-self.max_history:]
            self.conversation = system + recent

    def add_tool_result(self, tool_name: str, result: str):
        self.conversation.append({
            "role": "tool",
            "content": f"[{tool_name}] {result}",
        })

    def set_working(self, key: str, value: Any):
        self.working[key] = value

    def get_working(self, key: str) -> Any:
        return self.working.get(key)

    def get_context(self) -> list[dict]:
        return self.conversation.copy()

    def clear_working(self):
        self.working = {}


# =============================================================================
# 5. THE AGENT - Bringing it all together
# =============================================================================

class Agent:
    """
    A ReAct agent built from scratch. No LangChain, no frameworks.
    Just an LLM in a loop with tools.
    """

    def __init__(self, name: str, system_prompt: str, tools: ToolRegistry, max_steps: int = 10):
        self.name = name
        self.tools = tools
        self.memory = AgentMemory()
        self.max_steps = max_steps

        # System prompt tells the LLM it's an agent with tools
        full_prompt = f"""{system_prompt}

You have access to the following tools:
{tools.get_tool_descriptions()}

To use a tool, respond with EXACTLY this format:
THOUGHT: <your reasoning about what to do>
ACTION: <tool_name>
ACTION_INPUT: {{"param": "value"}}

After receiving tool results, continue reasoning.
When you have the final answer, respond with:
THOUGHT: <your final reasoning>
FINAL_ANSWER: <your response to the user>

Always think step by step. Use tools when needed."""

        self.memory.add_message("system", full_prompt)

    def _mock_llm_call(self, messages: list[dict]) -> str:
        """
        Mock LLM call. Replace with real OpenAI/Anthropic call:

        from openai import OpenAI
        client = OpenAI()
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
        )
        return response.choices[0].message.content
        """
        last_msg = messages[-1]["content"] if messages else ""

        if "weather" in last_msg.lower() and "ACTION" not in last_msg:
            return (
                "THOUGHT: The user wants weather info. I'll use the get_weather tool.\n"
                'ACTION: get_weather\nACTION_INPUT: {"city": "New York"}'
            )
        elif "calculate" in last_msg.lower() or "math" in last_msg.lower():
            return (
                "THOUGHT: I need to do a calculation.\n"
                'ACTION: calculator\nACTION_INPUT: {"expression": "42 * 3 + 15"}'
            )
        elif "search" in last_msg.lower() or "find" in last_msg.lower():
            return (
                "THOUGHT: Let me search the database.\n"
                'ACTION: search_database\nACTION_INPUT: {"query": "ai"}'
            )
        else:
            return (
                "THOUGHT: I have enough information to answer.\n"
                "FINAL_ANSWER: Based on my analysis, here are the results. "
                "I used the available tools to gather the information you need."
            )

    def _parse_response(self, response: str) -> dict:
        """Parse the LLM's response to extract thoughts, actions, or final answer."""
        result = {"thought": "", "action": None, "action_input": None, "final_answer": None}

        # Extract THOUGHT
        thought_match = re.search(r"THOUGHT:\s*(.+?)(?=\nACTION|\nFINAL_ANSWER|$)", response, re.DOTALL)
        if thought_match:
            result["thought"] = thought_match.group(1).strip()

        # Extract FINAL_ANSWER
        answer_match = re.search(r"FINAL_ANSWER:\s*(.+)", response, re.DOTALL)
        if answer_match:
            result["final_answer"] = answer_match.group(1).strip()
            return result

        # Extract ACTION and ACTION_INPUT
        action_match = re.search(r"ACTION:\s*(\w+)", response)
        input_match = re.search(r"ACTION_INPUT:\s*(\{.+?\})", response, re.DOTALL)
        if action_match:
            result["action"] = action_match.group(1)
        if input_match:
            try:
                result["action_input"] = json.loads(input_match.group(1))
            except json.JSONDecodeError:
                result["action_input"] = {}

        return result

    def run(self, user_input: str) -> str:
        """
        The agent loop. This is the core of any AI agent:
        1. Send context to LLM
        2. Parse response for tool calls
        3. Execute tools
        4. Feed results back
        5. Repeat until final answer
        """
        print(f"\n{'='*50}")
        print(f"Agent '{self.name}' processing: {user_input}")
        print(f"{'='*50}")

        self.memory.add_message("user", user_input)

        for step in range(self.max_steps):
            print(f"\n--- Step {step + 1} ---")

            # Call LLM
            response = self._mock_llm_call(self.memory.get_context())
            parsed = self._parse_response(response)

            print(f"Thought: {parsed['thought']}")

            # Check for final answer
            if parsed["final_answer"]:
                print(f"Final Answer: {parsed['final_answer']}")
                self.memory.add_message("assistant", parsed["final_answer"])
                return parsed["final_answer"]

            # Execute tool
            if parsed["action"]:
                tool = self.tools.get(parsed["action"])
                if tool:
                    print(f"Action: {parsed['action']}({parsed['action_input']})")
                    result = tool.execute(**(parsed["action_input"] or {}))
                    print(f"Observation: {result}")

                    # Feed result back into context
                    self.memory.add_message("assistant", response)
                    self.memory.add_tool_result(parsed["action"], result)
                else:
                    self.memory.add_message("assistant", f"Tool '{parsed['action']}' not found.")
            else:
                # No action and no final answer - force completion
                self.memory.add_message("assistant", response)

        return "Agent reached maximum steps without a final answer."


# =============================================================================
# 6. RUNNING THE AGENT
# =============================================================================

def demo_agent():
    """Run the agent with different queries."""

    agent = Agent(
        name="Research Assistant",
        system_prompt="You are a helpful research assistant. Use your tools to find information and perform calculations.",
        tools=registry,
        max_steps=5,
    )

    # Test different scenarios
    queries = [
        "What's the weather like in New York?",
        "Search the database for AI-related articles",
        "Calculate 42 * 3 + 15 for me",
    ]

    for query in queries:
        result = agent.run(query)
        print(f"\nResult: {result}\n")
        print("-" * 50)


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("BUILDING AI AGENTS FROM SCRATCH")
    print("=" * 60)

    print("\n--- Tool Registry ---")
    print("Available tools:")
    print(registry.get_tool_descriptions())

    print("\n--- Direct Tool Usage ---")
    calc_result = registry.get("calculator").execute(expression="100 / 4 + 25")
    print(f"Calculator: {calc_result}")

    weather_result = registry.get("get_weather").execute(city="Tokyo")
    print(f"Weather: {weather_result}")

    print("\n--- Agent Demo ---")
    demo_agent()

    # =========================================================================
    # PRACTICE EXERCISES
    # =========================================================================
    print("\n" + "=" * 60)
    print("PRACTICE EXERCISES")
    print("=" * 60)
    print("""
    1. Add a new tool: "web_search" that calls a real search API.
       Register it and test with the agent.

    2. Replace _mock_llm_call with a real OpenAI API call.
       Test the agent with complex multi-step queries.

    3. Add persistent memory: save conversation history to a JSON
       file so the agent remembers across sessions.

    4. Build a "code reviewer" agent with tools: read_file,
       search_code, run_tests. Use subprocess for real execution.

    5. Implement a multi-agent system: one agent for research,
       one for writing, one for review. Have them collaborate.
    """)
