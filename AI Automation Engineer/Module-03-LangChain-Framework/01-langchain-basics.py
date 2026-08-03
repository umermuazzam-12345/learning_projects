"""
Module 3, Lesson 1: LangChain Basics
=====================================
LangChain is to AI apps what Express is to web apps -- a framework
that gives you structure, reusable components, and common patterns.

Setup: pip install langchain langchain-openai langchain-anthropic
"""

import os
from typing import Optional

# =============================================================================
# 1. INSTALLATION & SETUP
# =============================================================================
# LangChain is modular -- install only what you need:
#
# pip install langchain              # Core framework
# pip install langchain-openai       # OpenAI integration
# pip install langchain-anthropic    # Claude integration
# pip install langchain-community    # Community integrations
#
# Think of it like npm packages:
#   langchain = express (core)
#   langchain-openai = a specific database driver

from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage


# =============================================================================
# 2. LLM WRAPPERS (Unified interface for any model)
# =============================================================================
# LangChain wraps different providers behind one interface.
# Like how Mongoose gives you one API regardless of MongoDB version.

def llm_wrapper_examples():
    """Create LLM instances -- same interface, different backends."""
    # OpenAI wrapper
    openai_llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.7,
        max_tokens=256,
        # api_key="sk-..."  # or uses OPENAI_API_KEY env var
    )

    # Anthropic wrapper -- same interface!
    claude_llm = ChatAnthropic(
        model="claude-sonnet-4-20250514",
        temperature=0.7,
        max_tokens=256,
    )

    # Use either one with the same code
    for llm in [openai_llm, claude_llm]:
        response = llm.invoke([HumanMessage(content="Say hello in one word.")])
        print(f"{llm.__class__.__name__}: {response.content}")

    return openai_llm


# =============================================================================
# 3. MESSAGES (Structured conversation)
# =============================================================================

def messages_example():
    """LangChain uses message objects instead of raw dicts.
    Similar to how Mongoose uses schemas instead of raw MongoDB docs."""
    llm = ChatOpenAI(model="gpt-4o-mini")

    messages = [
        SystemMessage(content="You are a Python tutor for JavaScript developers."),
        HumanMessage(content="What's the Python equivalent of Array.map()?"),
    ]

    response = llm.invoke(messages)
    print(f"Response: {response.content}")

    # Continue conversation by adding the AI response
    messages.append(AIMessage(content=response.content))
    messages.append(HumanMessage(content="Show a more complex example."))

    response2 = llm.invoke(messages)
    print(f"Follow-up: {response2.content[:150]}...")


# =============================================================================
# 4. PROMPT TEMPLATES (Reusable, parameterized prompts)
# =============================================================================
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

def prompt_template_basics():
    """Templates separate prompt logic from data -- like EJS/Handlebars
    templates in Express, but for AI prompts."""

    # Simple template with variables
    template = ChatPromptTemplate.from_messages([
        ("system", "You are a {role} who explains things using {style}."),
        ("human", "{question}"),
    ])

    # Fill in the variables (like res.render("template", { data }))
    messages = template.invoke({
        "role": "senior developer",
        "style": "real-world analogies",
        "question": "What is a Python generator?",
    })
    print(f"Formatted messages: {messages.to_messages()}")

    # Connect template to LLM
    llm = ChatOpenAI(model="gpt-4o-mini")
    response = llm.invoke(messages)
    print(f"Response: {response.content[:200]}...")


def template_with_history():
    """Template that includes conversation history -- for chatbots."""
    template = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful AI assistant."),
        MessagesPlaceholder(variable_name="history"),  # insert conversation history
        ("human", "{input}"),
    ])

    messages = template.invoke({
        "history": [
            HumanMessage(content="My name is Alice."),
            AIMessage(content="Nice to meet you, Alice!"),
        ],
        "input": "What's my name?",
    })
    print(f"Messages with history: {len(messages.to_messages())} messages")


# =============================================================================
# 5. CHAINS (Composable pipelines -- LangChain's core concept)
# =============================================================================
# Chains connect components together like Unix pipes: input | step1 | step2 | output
# In Express terms: middleware chain -- req -> middleware1 -> middleware2 -> response

from langchain_core.output_parsers import StrOutputParser, JsonOutputParser

def basic_chain():
    """The simplest chain: prompt -> LLM -> output parser.
    Uses the | operator (called LCEL -- LangChain Expression Language)."""
    llm = ChatOpenAI(model="gpt-4o-mini")

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a concise coding assistant."),
        ("human", "Explain {concept} in {language} in 2 sentences."),
    ])

    # Chain components with | (like Unix pipes)
    chain = prompt | llm | StrOutputParser()

    # Run the chain
    result = chain.invoke({
        "concept": "list comprehensions",
        "language": "Python",
    })
    print(f"Chain output: {result}")
    return chain


def sequential_chain():
    """Chain multiple steps together -- each step feeds into the next.
    Like Express middleware: req -> auth -> validate -> process -> respond."""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    # Step 1: Generate code
    code_prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a Python developer. Write only code, no explanation."),
        ("human", "Write a function that {task}"),
    ])

    # Step 2: Review the code
    review_prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a code reviewer. Review the code and suggest improvements."),
        ("human", "Review this code:\n{code}"),
    ])

    # Chain step 1
    code_chain = code_prompt | llm | StrOutputParser()

    # Chain step 2 (takes output of step 1)
    review_chain = review_prompt | llm | StrOutputParser()

    # Run sequentially
    code = code_chain.invoke({"task": "sorts a list of dicts by a given key"})
    print(f"Generated code:\n{code}\n")

    review = review_chain.invoke({"code": code})
    print(f"Review:\n{review}")


def parallel_chain():
    """Run multiple chains in parallel and combine results.
    Like Promise.all() in JavaScript."""
    from langchain_core.runnables import RunnableParallel

    llm = ChatOpenAI(model="gpt-4o-mini")

    # Define parallel tasks
    pros_prompt = ChatPromptTemplate.from_messages([
        ("human", "List 3 pros of {technology}. Be concise."),
    ])
    cons_prompt = ChatPromptTemplate.from_messages([
        ("human", "List 3 cons of {technology}. Be concise."),
    ])

    # Run both in parallel (like Promise.all)
    parallel = RunnableParallel(
        pros=pros_prompt | llm | StrOutputParser(),
        cons=cons_prompt | llm | StrOutputParser(),
    )

    result = parallel.invoke({"technology": "Python for web development"})
    print(f"Pros:\n{result['pros']}\n")
    print(f"Cons:\n{result['cons']}")


# =============================================================================
# 6. OUTPUT PARSERS (Structured data from LLM output)
# =============================================================================
from langchain_core.pydantic_v1 import BaseModel, Field

def json_output_example():
    """Parse LLM output into structured JSON using Pydantic models.
    Like defining a Mongoose schema for your LLM's output."""

    # Define the expected output structure (like a Mongoose schema)
    class TaskBreakdown(BaseModel):
        title: str = Field(description="The main task title")
        steps: list[str] = Field(description="List of steps to complete the task")
        estimated_hours: float = Field(description="Estimated hours to complete")
        difficulty: str = Field(description="easy, medium, or hard")

    parser = JsonOutputParser(pydantic_object=TaskBreakdown)

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a project planner. {format_instructions}"),
        ("human", "Break down this task: {task}"),
    ])

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    chain = prompt | llm | parser

    result = chain.invoke({
        "task": "Build a REST API with authentication",
        "format_instructions": parser.get_format_instructions(),
    })
    print(f"Parsed output: {result}")
    print(f"Type: {type(result)}")  # dict


# =============================================================================
# 7. MEMORY (Conversation history management)
# =============================================================================
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory

def memory_example():
    """Add memory to a chain so it remembers conversation history.
    Like storing session data in Express -- req.session."""

    llm = ChatOpenAI(model="gpt-4o-mini")

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful assistant."),
        MessagesPlaceholder(variable_name="history"),
        ("human", "{input}"),
    ])

    chain = prompt | llm | StrOutputParser()

    # Store for conversation histories (in-memory, like Express session)
    store = {}

    def get_session_history(session_id: str):
        if session_id not in store:
            store[session_id] = ChatMessageHistory()
        return store[session_id]

    # Wrap chain with memory
    chain_with_memory = RunnableWithMessageHistory(
        chain,
        get_session_history,
        input_messages_key="input",
        history_messages_key="history",
    )

    # First message -- config specifies which session
    config = {"configurable": {"session_id": "user-123"}}

    r1 = chain_with_memory.invoke({"input": "My name is Alice."}, config=config)
    print(f"Response 1: {r1}")

    r2 = chain_with_memory.invoke({"input": "What's my name?"}, config=config)
    print(f"Response 2: {r2}")  # should remember "Alice"

    # Different session -- separate memory
    config2 = {"configurable": {"session_id": "user-456"}}
    r3 = chain_with_memory.invoke({"input": "What's my name?"}, config=config2)
    print(f"Response 3 (new session): {r3}")  # won't know the name


# =============================================================================
# PRACTICE EXERCISES
# =============================================================================
if __name__ == "__main__":
    print("=" * 60)
    print("LANGCHAIN BASICS -- EXAMPLES")
    print("=" * 60)

    if not os.environ.get("OPENAI_API_KEY"):
        print("No OPENAI_API_KEY found. Showing structure only.\n")
        print("Key concepts covered:")
        print("  1. LLM Wrappers -- unified interface for any model")
        print("  2. Prompt Templates -- reusable, parameterized prompts")
        print("  3. Chains (LCEL) -- composable pipelines with | operator")
        print("  4. Output Parsers -- structured data from LLM output")
        print("  5. Memory -- conversation history management")
    else:
        print("\n--- LLM Wrappers ---")
        llm_wrapper_examples()

        print("\n--- Prompt Templates ---")
        prompt_template_basics()

        print("\n--- Basic Chain ---")
        basic_chain()

        print("\n--- Sequential Chain ---")
        sequential_chain()

        print("\n--- Memory ---")
        memory_example()

    print("\n--- Practice Challenges ---")
    print("1. Build a chain that takes a topic and generates a blog outline, then expands each section")
    print("2. Create a code conversion chain: JS input -> Python output -> test generation")
    print("3. Build a chatbot with memory that remembers user preferences across turns")
    print("4. Create a parallel chain that translates text into 3 languages simultaneously")
