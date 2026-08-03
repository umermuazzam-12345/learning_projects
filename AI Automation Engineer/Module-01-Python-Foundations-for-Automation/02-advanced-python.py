"""
Module 1, Lesson 2: Advanced Python for MERN Developers
========================================================
Decorators, generators, async/await, OOP, type hints, and tooling.
These are the patterns you'll use daily in AI automation work.
"""

# =============================================================================
# 1. DECORATORS (No direct JS equivalent -- closest is higher-order functions)
# =============================================================================
# A decorator wraps a function to extend its behavior.
# Think of Express middleware: app.use(logger) -- decorators work similarly.

import time
import functools


def timer(func):
    """Decorator that logs how long a function takes to run."""
    @functools.wraps(func)  # preserves original function's name/docstring
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - start
        print(f"[TIMER] {func.__name__} took {elapsed:.4f}s")
        return result
    return wrapper


def retry(max_attempts=3, delay=1):
    """Decorator with arguments -- retries a function on failure.
    You'll use this pattern heavily with API calls."""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    print(f"Attempt {attempt}/{max_attempts} failed: {e}")
                    if attempt < max_attempts:
                        time.sleep(delay)
            raise Exception(f"{func.__name__} failed after {max_attempts} attempts")
        return wrapper
    return decorator


@timer
def slow_function():
    """Apply decorator with @ syntax -- clean and readable."""
    time.sleep(0.1)
    return "done"


@retry(max_attempts=3, delay=0.5)
def flaky_api_call():
    """Simulates an unreliable API."""
    import random
    if random.random() < 0.7:
        raise ConnectionError("API timeout")
    return {"status": "success"}


# =============================================================================
# 2. GENERATORS (Like JS generators, but used more often in Python)
# =============================================================================
# Generators produce values lazily -- perfect for large datasets.
# JS equivalent: function* gen() { yield 1; yield 2; }

def count_up(start=0, step=1):
    """Infinite generator -- impossible with a list."""
    current = start
    while True:
        yield current  # pauses here, resumes on next()
        current += step


def read_large_file(filepath):
    """Process huge files line by line without loading into memory.
    Critical for AI work: loading 10GB of training data."""
    with open(filepath, "r") as f:
        for line in f:
            yield line.strip()


# Generator expression (like list comprehension but lazy)
# List comp:  [x**2 for x in range(1_000_000)]  -- stores all in memory
# Generator:  (x**2 for x in range(1_000_000))  -- computes on demand
squares_gen = (x ** 2 for x in range(1_000_000))
first_five = [next(squares_gen) for _ in range(5)]  # [0, 1, 4, 9, 16]


# =============================================================================
# 3. CONTEXT MANAGERS (The 'with' statement)
# =============================================================================
# You've seen: with open("file.txt") as f: ...
# Context managers handle setup/teardown automatically (like try/finally).
# JS equivalent: none built-in, but similar to using a cleanup pattern.

class DatabaseConnection:
    """Custom context manager using __enter__/__exit__."""
    def __init__(self, connection_string):
        self.connection_string = connection_string
        self.connected = False

    def __enter__(self):
        print(f"Connecting to {self.connection_string}...")
        self.connected = True
        return self  # this is what 'as db' receives

    def __exit__(self, exc_type, exc_val, exc_tb):
        print("Closing connection...")
        self.connected = False
        return False  # don't suppress exceptions


# Simpler way using contextlib
from contextlib import contextmanager

@contextmanager
def api_session(base_url):
    """Context manager using a generator -- much cleaner."""
    print(f"Opening session to {base_url}")
    session = {"base_url": base_url, "active": True}
    try:
        yield session  # everything before yield is __enter__
    finally:
        session["active"] = False  # everything after yield is __exit__
        print("Session closed")


# =============================================================================
# 4. ASYNC/AWAIT (Very similar to JS -- you'll feel at home)
# =============================================================================
import asyncio

# JS:  async function fetchData() { const res = await fetch(url); }
# Python: async def fetch_data(): res = await aiohttp.get(url)

async def fetch_user(user_id: int) -> dict:
    """Simulates an async API call."""
    await asyncio.sleep(0.1)  # like: await new Promise(r => setTimeout(r, 100))
    return {"id": user_id, "name": f"User_{user_id}"}


async def fetch_all_users(user_ids: list[int]) -> list[dict]:
    """Run multiple async calls concurrently.
    JS equivalent: await Promise.all(ids.map(id => fetchUser(id)))"""
    tasks = [fetch_user(uid) for uid in user_ids]
    return await asyncio.gather(*tasks)  # like Promise.all()


async def async_main():
    """Key difference from JS: Python needs an explicit event loop.
    JS runs async automatically; Python uses asyncio.run()."""
    users = await fetch_all_users([1, 2, 3, 4, 5])
    for user in users:
        print(f"  Fetched: {user}")


# =============================================================================
# 5. CLASSES & OOP
# =============================================================================
# JS classes and Python classes are very similar.
# Main difference: Python uses 'self' explicitly (JS uses 'this' implicitly).

class AIAgent:
    """Base class for an AI agent.
    JS equivalent:
        class AIAgent {
            constructor(name, model) { this.name = name; this.model = model; }
        }
    """
    # Class variable (shared by all instances -- like static in JS)
    agent_count = 0

    def __init__(self, name: str, model: str = "gpt-4"):
        # Instance variables (self = this)
        self.name = name
        self.model = model
        self.history: list[dict] = []
        AIAgent.agent_count += 1

    def add_message(self, role: str, content: str) -> None:
        self.history.append({"role": role, "content": content})

    def get_context_length(self) -> int:
        return sum(len(m["content"]) for m in self.history)

    def __repr__(self) -> str:
        """Like JS toString() -- controls how the object prints."""
        return f"AIAgent(name='{self.name}', model='{self.model}')"

    @staticmethod
    def supported_models() -> list[str]:
        """No access to self/cls. Like a utility function in the class namespace."""
        return ["gpt-4", "gpt-3.5-turbo", "claude-3-opus"]

    @classmethod
    def create_default(cls) -> "AIAgent":
        """Factory method -- creates instance using the class itself."""
        return cls(name="default-agent", model="gpt-4")


# Inheritance -- same concept as JS extends
class SpecializedAgent(AIAgent):
    """JS: class SpecializedAgent extends AIAgent { ... }"""

    def __init__(self, name: str, model: str, specialty: str):
        super().__init__(name, model)  # JS: super(name, model)
        self.specialty = specialty

    def describe(self) -> str:
        return f"{self.name} specializes in {self.specialty} using {self.model}"


# =============================================================================
# 6. TYPE HINTS (Like TypeScript for Python)
# =============================================================================
# Python type hints don't enforce at runtime (like JSDoc, not TypeScript).
# But tools like mypy can check them statically.

from typing import Optional, Union

def process_response(
    text: str,
    max_tokens: int = 100,
    temperature: float = 0.7,
    stop_sequences: Optional[list[str]] = None,
) -> dict[str, Union[str, int]]:
    """Fully typed function signature.
    TypeScript equivalent:
        function processResponse(
            text: string,
            maxTokens: number = 100,
            temperature: number = 0.7,
            stopSequences?: string[]
        ): { text: string; tokens: number }
    """
    tokens_used = min(len(text.split()), max_tokens)
    return {"text": text[:tokens_used * 5], "tokens": tokens_used}


# TypedDict for structured data (like TS interfaces)
from typing import TypedDict

class ChatMessage(TypedDict):
    role: str
    content: str

class APIResponse(TypedDict):
    id: str
    choices: list[dict]
    usage: dict


# =============================================================================
# 7. VIRTUAL ENVIRONMENTS & PACKAGES
# =============================================================================
# This section is informational -- run these commands in your terminal.

VENV_AND_PACKAGES = """
# --- Virtual Environments (like node_modules isolation) ---
# JS: package.json + node_modules keep deps per-project
# Python: venv does the same thing

# Create a virtual environment:
python -m venv .venv

# Activate it:
# Windows:   .venv\\Scripts\\activate
# Mac/Linux: source .venv/bin/activate

# Your prompt changes to show (.venv) -- you're now isolated.

# --- pip (like npm) ---
pip install requests          # npm install axios
pip install openai langchain  # install multiple
pip install "openai>=1.0"     # version constraint

# Save dependencies (like package.json but manual):
pip freeze > requirements.txt    # npm: package-lock.json

# Install from requirements:
pip install -r requirements.txt  # npm install

# --- pyproject.toml (modern Python -- like package.json) ---
# Newer projects use pyproject.toml instead of requirements.txt.
# Tools: poetry, pdm, or hatch manage this for you.

# Poetry (closest to npm experience):
# pip install poetry
# poetry init              # npm init
# poetry add requests      # npm install requests
# poetry install           # npm install
"""


# =============================================================================
# PRACTICE EXERCISES
# =============================================================================
if __name__ == "__main__":
    print("=" * 60)
    print("ADVANCED PYTHON -- RUNNING EXAMPLES")
    print("=" * 60)

    # Demo: Decorators
    print("\n--- Decorators ---")
    result = slow_function()
    print(f"Result: {result}")

    # Demo: Generators
    print("\n--- Generators ---")
    counter = count_up(start=10, step=5)
    print(f"Generator values: {[next(counter) for _ in range(5)]}")
    print(f"Lazy squares: {first_five}")

    # Demo: Context Manager
    print("\n--- Context Manager ---")
    with DatabaseConnection("mongodb://localhost:27017") as db:
        print(f"Connected: {db.connected}")
    # Connection auto-closed here

    with api_session("https://api.openai.com") as session:
        print(f"Session active: {session['active']}")

    # Demo: Async
    print("\n--- Async/Await ---")
    asyncio.run(async_main())

    # Demo: Classes
    print("\n--- Classes ---")
    agent = AIAgent("CodeHelper", "gpt-4")
    agent.add_message("user", "Write a Python function")
    agent.add_message("assistant", "def hello(): return 'world'")
    print(f"Agent: {agent}")
    print(f"Context length: {agent.get_context_length()} chars")
    print(f"Total agents created: {AIAgent.agent_count}")

    specialist = SpecializedAgent("DataBot", "claude-3-opus", "data analysis")
    print(specialist.describe())

    # Demo: Type hints
    print("\n--- Type Hints ---")
    resp = process_response("Hello world this is a test", max_tokens=3)
    print(f"Processed: {resp}")

    # Exercise 1: Create a @cache decorator that memoizes function results
    # (Hint: use a dict to store previous call results)

    # Exercise 2: Create a generator that yields Fibonacci numbers

    # Exercise 3: Create a context manager that times a block of code
    # Usage: with timer_block("my operation"): ... some code ...

    # Exercise 4: Create a class hierarchy: Tool -> SearchTool, CalculatorTool
    # Each tool should have a .run(input) method

    print("\nAll demos complete! Try the exercises above.")
