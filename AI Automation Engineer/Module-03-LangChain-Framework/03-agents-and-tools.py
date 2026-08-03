"""
Module 3, Lesson 3: LangChain Agents and Tools
================================================
Agents are LLMs that can DECIDE which actions to take -- they can
call functions, search the web, run code, and chain actions together.
Think of it like an Express app where the AI is both the router
AND the controller, deciding which endpoints to call.

Setup:
    pip install langchain langchain-openai langchain-community
    pip install duckduckgo-search  # for web search tool
"""

import os
import json
from typing import Optional

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.tools import tool, Tool
from langchain_core.output_parsers import StrOutputParser

# =============================================================================
# 1. WHAT ARE TOOLS? (Functions the AI can call)
# =============================================================================
# Tools are like API endpoints that the agent can choose to call.
# You define them, the agent decides when and how to use them.
# Similar concept to OpenAI function calling, but more structured.


# --- Creating tools with the @tool decorator ---
@tool
def calculate(expression: str) -> str:
    """Evaluate a mathematical expression. Use this for any math calculation.

    Args:
        expression: A mathematical expression like '2 + 2' or '(10 * 5) / 3'
    """
    try:
        # WARNING: eval() is dangerous in production. Use a safe math parser.
        # This is for demonstration only.
        allowed_chars = set("0123456789+-*/.() ")
        if not all(c in allowed_chars for c in expression):
            return "Error: Invalid characters in expression"
        result = eval(expression)
        return str(result)
    except Exception as e:
        return f"Error: {e}"


@tool
def get_current_time() -> str:
    """Get the current date and time. Use when the user asks about today's date or current time."""
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@tool
def search_users(query: str, field: str = "name") -> str:
    """Search the user database by name or email.

    Args:
        query: The search term
        field: Which field to search -- 'name' or 'email'
    """
    # Simulated database (in production, this would query MongoDB)
    users_db = [
        {"id": 1, "name": "Alice Johnson", "email": "alice@example.com", "role": "admin"},
        {"id": 2, "name": "Bob Smith", "email": "bob@example.com", "role": "developer"},
        {"id": 3, "name": "Carol Williams", "email": "carol@example.com", "role": "designer"},
        {"id": 4, "name": "Dave Brown", "email": "dave@example.com", "role": "developer"},
    ]

    results = [u for u in users_db if query.lower() in u.get(field, "").lower()]
    if results:
        return json.dumps(results, indent=2)
    return f"No users found matching '{query}' in field '{field}'"


@tool
def create_task(title: str, assignee: str, priority: str = "medium") -> str:
    """Create a new task in the project management system.

    Args:
        title: The task title/description
        assignee: Who the task is assigned to
        priority: Task priority -- 'low', 'medium', or 'high'
    """
    task = {
        "id": "TASK-" + str(hash(title))[-4:],
        "title": title,
        "assignee": assignee,
        "priority": priority,
        "status": "todo",
    }
    return f"Task created: {json.dumps(task, indent=2)}"


# --- Creating tools from functions (alternative approach) ---
def word_count(text: str) -> str:
    """Count words in a text."""
    count = len(text.split())
    return f"Word count: {count}"

word_count_tool = Tool(
    name="word_counter",
    func=word_count,
    description="Count the number of words in a given text. Input should be the text to count.",
)


# =============================================================================
# 2. TOOL CALLING WITH LLMs (Manual approach)
# =============================================================================

def manual_tool_calling():
    """Bind tools to an LLM and handle tool calls manually.
    This shows what's happening under the hood before we use agents."""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    # Bind tools to the LLM (tells it what's available)
    tools = [calculate, get_current_time, search_users]
    llm_with_tools = llm.bind_tools(tools)

    # The LLM decides whether to call a tool
    response = llm_with_tools.invoke("What is 42 * 17 + 33?")

    # Check if the LLM wants to call a tool
    if response.tool_calls:
        for tool_call in response.tool_calls:
            print(f"Tool: {tool_call['name']}")
            print(f"Args: {tool_call['args']}")

            # Execute the tool (you'd dispatch to the right function)
            tool_map = {t.name: t for t in tools}
            result = tool_map[tool_call["name"]].invoke(tool_call["args"])
            print(f"Result: {result}")
    else:
        print(f"Direct answer: {response.content}")


# =============================================================================
# 3. AGENTS (LLM + Tools + Decision Loop)
# =============================================================================
# An agent is an LLM in a loop:
#   1. Receive user input
#   2. Decide: answer directly or call a tool?
#   3. If tool: execute it, feed result back to LLM
#   4. Repeat until the LLM has a final answer
#
# Like an Express request handler that can call multiple services.

from langgraph.prebuilt import create_react_agent


def react_agent_example():
    """ReAct agent -- Reason + Act. The most common agent pattern.
    It thinks about what to do, takes an action, observes the result, repeats."""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    tools = [calculate, get_current_time, search_users, create_task]

    # Create the agent using LangGraph's prebuilt ReAct agent
    agent = create_react_agent(llm, tools)

    # Run the agent -- it will decide which tools to use
    print("--- Simple query (no tools needed) ---")
    result = agent.invoke(
        {"messages": [HumanMessage(content="What is LangChain?")]}
    )
    print(f"Answer: {result['messages'][-1].content[:200]}...")

    print("\n--- Query requiring a tool ---")
    result = agent.invoke(
        {"messages": [HumanMessage(content="What is 1234 * 5678?")]}
    )
    # Print the full message chain to see the agent's reasoning
    for msg in result["messages"]:
        role = msg.__class__.__name__
        content = str(msg.content)[:150] if msg.content else "(tool call)"
        print(f"  {role}: {content}")

    print("\n--- Multi-tool query ---")
    result = agent.invoke(
        {"messages": [HumanMessage(
            content="Find the developer named Bob and create a high-priority task for him to fix the login bug."
        )]}
    )
    for msg in result["messages"]:
        role = msg.__class__.__name__
        content = str(msg.content)[:150] if msg.content else "(tool call)"
        print(f"  {role}: {content}")


# =============================================================================
# 4. CUSTOM AGENT WITH SYSTEM PROMPT
# =============================================================================

def custom_agent_example():
    """Agent with a custom system prompt -- controls personality and behavior."""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    tools = [calculate, search_users, create_task, get_current_time]

    system_prompt = (
        "You are a project management assistant. You help users manage their team "
        "and tasks. Always be professional and concise.\n\n"
        "Guidelines:\n"
        "- When creating tasks, always confirm the details with the user first\n"
        "- When searching for users, try to find the most relevant match\n"
        "- If you're unsure, ask for clarification\n"
        "- Always provide a summary of actions taken"
    )

    agent = create_react_agent(llm, tools, prompt=system_prompt)

    result = agent.invoke(
        {"messages": [HumanMessage(
            content="Who are the developers on our team?"
        )]}
    )
    print(f"Answer: {result['messages'][-1].content}")


# =============================================================================
# 5. STRUCTURED (MULTI-INPUT) TOOLS
# =============================================================================
# Tools that accept complex, structured input using Pydantic models.

from langchain_core.pydantic_v1 import BaseModel, Field


class APIRequestInput(BaseModel):
    """Input schema for making API requests."""
    method: str = Field(description="HTTP method: GET, POST, PUT, DELETE")
    endpoint: str = Field(description="API endpoint path, e.g., /users/123")
    body: Optional[dict] = Field(default=None, description="Request body as JSON")


@tool(args_schema=APIRequestInput)
def mock_api_request(method: str, endpoint: str, body: Optional[dict] = None) -> str:
    """Make a simulated API request. Use this to interact with the backend API.

    Args:
        method: HTTP method (GET, POST, PUT, DELETE)
        endpoint: The API endpoint path
        body: Optional JSON body for POST/PUT requests
    """
    # In production, this would make actual HTTP requests
    response = {
        "status": 200,
        "method": method,
        "endpoint": endpoint,
        "body": body,
        "response": {"message": f"Simulated {method} {endpoint} successful"},
    }
    return json.dumps(response, indent=2)


# =============================================================================
# 6. BUILDING A COMPLETE AGENT APPLICATION
# =============================================================================

class ProjectAssistant:
    """A complete agent-based assistant -- like building a full Express app
    with routes, middleware, and controllers, but the AI handles routing."""

    def __init__(self, model: str = "gpt-4o-mini"):
        self.llm = ChatOpenAI(model=model, temperature=0)
        self.tools = [calculate, get_current_time, search_users, create_task]
        self.history: list = []

        system_prompt = (
            "You are a senior project management AI assistant.\n"
            "You have access to tools for searching users, creating tasks, "
            "doing calculations, and checking the time.\n"
            "Be concise but thorough. Always explain what you did and why."
        )

        self.agent = create_react_agent(self.llm, self.tools, prompt=system_prompt)

    def chat(self, user_input: str) -> str:
        """Send a message to the agent and get a response."""
        self.history.append(HumanMessage(content=user_input))

        result = self.agent.invoke({"messages": self.history})

        # Extract messages added by the agent
        new_messages = result["messages"][len(self.history):]
        self.history.extend(new_messages)

        # Return the final text response
        final_message = result["messages"][-1]
        return final_message.content

    def reset(self):
        """Clear conversation history."""
        self.history = []


def run_interactive_agent():
    """Run the assistant in interactive mode."""
    assistant = ProjectAssistant()
    print("Project Assistant ready! Type 'quit' to exit.\n")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break
        if not user_input:
            continue

        response = assistant.chat(user_input)
        print(f"Assistant: {response}\n")


# =============================================================================
# 7. ERROR HANDLING FOR AGENTS
# =============================================================================

@tool
def risky_operation(data: str) -> str:
    """A tool that might fail -- demonstrates error handling.

    Args:
        data: Input data to process
    """
    if not data:
        raise ValueError("Data cannot be empty")
    return f"Processed: {data.upper()}"


def agent_with_error_handling():
    """Agents handle tool errors gracefully -- the LLM sees the error
    and can decide how to recover."""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    # The agent will see tool errors as messages and adapt
    agent = create_react_agent(llm, [risky_operation, calculate])

    try:
        result = agent.invoke(
            {"messages": [HumanMessage(
                content="Process the data 'hello world' using the risky operation tool"
            )]}
        )
        print(f"Result: {result['messages'][-1].content}")
    except Exception as e:
        print(f"Agent failed: {e}")


# =============================================================================
# PRACTICE EXERCISES
# =============================================================================
if __name__ == "__main__":
    print("=" * 60)
    print("LANGCHAIN AGENTS & TOOLS -- EXAMPLES")
    print("=" * 60)

    # Tool demos (work without API key)
    print("\n--- Tool Execution (no LLM needed) ---")
    print(calculate.invoke({"expression": "42 * 17 + 33"}))
    print(get_current_time.invoke({}))
    print(search_users.invoke({"query": "developer", "field": "role"}))
    print(create_task.invoke({"title": "Fix login bug", "assignee": "Bob", "priority": "high"}))

    if not os.environ.get("OPENAI_API_KEY"):
        print("\nNo OPENAI_API_KEY found. Set it to run agent examples.\n")
        print("Agent concepts covered:")
        print("  1. Tools -- functions the AI can call (@tool decorator)")
        print("  2. Tool calling -- LLM decides which tools to use")
        print("  3. ReAct agents -- reason + act loop")
        print("  4. Custom agents -- with system prompts")
        print("  5. Structured tools -- complex input schemas")
        print("  6. Complete app -- ProjectAssistant class")
    else:
        print("\n--- Manual Tool Calling ---")
        manual_tool_calling()

        print("\n--- ReAct Agent ---")
        react_agent_example()

        print("\n--- Custom Agent ---")
        custom_agent_example()

        print("\n--- Error Handling ---")
        agent_with_error_handling()

        # Uncomment to run interactive mode:
        # print("\n--- Interactive Mode ---")
        # run_interactive_agent()

    print("\n--- Practice Challenges ---")
    print("1. Create a tool that queries a real API (e.g., weather, GitHub)")
    print("2. Build an agent that can search the web and summarize results")
    print("3. Create a 'DevOps Agent' with tools for checking system health")
    print("4. Build a multi-agent system where agents collaborate on a task")
    print("5. Add conversation memory to the ProjectAssistant class")
