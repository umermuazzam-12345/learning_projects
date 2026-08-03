"""
Module 2, Lesson 2: Prompt Engineering
=======================================
Prompt engineering is how you control AI output quality.
Think of it like writing the perfect database query -- the better
your prompt, the better your results.

Setup: pip install openai
"""

import os
import json
from typing import Optional

from openai import OpenAI

client = OpenAI()


# =============================================================================
# 1. ZERO-SHOT PROMPTING (No examples, just instructions)
# =============================================================================

def zero_shot_classification():
    """Ask the model to do something with no examples.
    Works well for straightforward tasks."""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "Classify the sentiment of the user's text as POSITIVE, NEGATIVE, or NEUTRAL. Respond with only the label.",
            },
            {"role": "user", "content": "This product exceeded my expectations!"},
        ],
        temperature=0,  # deterministic for classification
    )
    print(f"Sentiment: {response.choices[0].message.content}")


def zero_shot_extraction():
    """Extract structured data from unstructured text."""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    "Extract the following from the user's text: "
                    "name, email, phone number. "
                    "Return as JSON with keys: name, email, phone. "
                    "Use null for missing fields."
                ),
            },
            {
                "role": "user",
                "content": "Hey, I'm Sarah Chen. Reach me at sarah@example.com or call 555-0123.",
            },
        ],
        temperature=0,
    )
    print(f"Extracted: {response.choices[0].message.content}")


# =============================================================================
# 2. FEW-SHOT PROMPTING (Provide examples to guide the model)
# =============================================================================

def few_shot_classification():
    """Give examples so the model understands the exact format you want.
    Like training by example -- similar to providing test cases."""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "Classify support tickets into categories.",
            },
            # Example 1
            {"role": "user", "content": "I can't log into my account"},
            {"role": "assistant", "content": "CATEGORY: Authentication"},
            # Example 2
            {"role": "user", "content": "My payment was charged twice"},
            {"role": "assistant", "content": "CATEGORY: Billing"},
            # Example 3
            {"role": "user", "content": "The dashboard is loading slowly"},
            {"role": "assistant", "content": "CATEGORY: Performance"},
            # Actual query
            {"role": "user", "content": "I need to change my email address"},
        ],
        temperature=0,
    )
    print(f"Classification: {response.choices[0].message.content}")


def few_shot_code_conversion():
    """Use few-shot to teach a specific conversion pattern."""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "Convert JavaScript Express routes to Python FastAPI endpoints.",
            },
            {"role": "user", "content": "app.get('/users', (req, res) => res.json(users))"},
            {"role": "assistant", "content": "@app.get('/users')\nasync def get_users():\n    return users"},
            {"role": "user", "content": "app.post('/users', (req, res) => { const user = req.body; users.push(user); res.status(201).json(user); })"},
            {"role": "assistant", "content": "@app.post('/users', status_code=201)\nasync def create_user(user: User):\n    users.append(user)\n    return user"},
            # Now convert this one:
            {"role": "user", "content": "app.delete('/users/:id', (req, res) => { const idx = users.findIndex(u => u.id === req.params.id); users.splice(idx, 1); res.status(204).send(); })"},
        ],
        temperature=0,
    )
    print(f"Converted:\n{response.choices[0].message.content}")


# =============================================================================
# 3. CHAIN-OF-THOUGHT (CoT) -- Make the model think step by step
# =============================================================================

def chain_of_thought():
    """CoT dramatically improves accuracy on complex reasoning tasks.
    The key phrase: 'Think step by step' or 'Let's work through this.'"""
    # Without CoT (often wrong on complex problems)
    prompt_basic = "What is 23 * 47 + 156 / 12 - 89?"

    # With CoT (much more reliable)
    prompt_cot = (
        "What is 23 * 47 + 156 / 12 - 89? "
        "Think step by step, showing each calculation."
    )

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt_cot}],
        temperature=0,
    )
    print(f"CoT result:\n{response.choices[0].message.content}")


def cot_code_review():
    """CoT for code analysis -- walk through the code logically."""
    code_to_review = """
def process_users(users):
    result = []
    for user in users:
        if user['age'] > 18:
            result.append(user['name'].upper())
    return result
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a senior Python developer doing a code review. "
                    "Analyze the code step by step:\n"
                    "1. What does this code do?\n"
                    "2. Are there any bugs or edge cases?\n"
                    "3. How can it be improved?\n"
                    "4. Provide the improved version."
                ),
            },
            {"role": "user", "content": f"Review this code:\n```python{code_to_review}```"},
        ],
    )
    print(f"Review:\n{response.choices[0].message.content}")


# =============================================================================
# 4. STRUCTURED OUTPUT (JSON Mode)
# =============================================================================

def json_mode_example():
    """Force the model to return valid JSON.
    Critical for automation -- you need parseable output, not prose."""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an API that returns JSON. Always respond with valid JSON.\n"
                    "Schema: {\"tasks\": [{\"title\": str, \"priority\": \"high\"|\"medium\"|\"low\", "
                    "\"estimated_hours\": number}]}"
                ),
            },
            {
                "role": "user",
                "content": "Break down this project: Build a REST API for a todo app with authentication",
            },
        ],
        response_format={"type": "json_object"},  # enforces valid JSON output
        temperature=0,
    )

    # Parse the JSON response directly
    tasks = json.loads(response.choices[0].message.content)
    print(json.dumps(tasks, indent=2))
    return tasks


def structured_extraction():
    """Extract structured data and parse it reliably."""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": """Extract job posting details as JSON with this exact schema:
{
    "title": "string",
    "company": "string",
    "location": "string",
    "salary_min": number or null,
    "salary_max": number or null,
    "skills": ["string"],
    "remote": boolean
}""",
            },
            {
                "role": "user",
                "content": (
                    "Senior Full Stack Developer at TechCorp, NYC (hybrid). "
                    "$150k-$200k. Must know React, Node.js, PostgreSQL, and AWS. "
                    "3 days in office."
                ),
            },
        ],
        response_format={"type": "json_object"},
        temperature=0,
    )
    result = json.loads(response.choices[0].message.content)
    print(json.dumps(result, indent=2))
    return result


# =============================================================================
# 5. SYSTEM PROMPTS FOR DIFFERENT TASKS
# =============================================================================

SYSTEM_PROMPTS = {
    "code_reviewer": (
        "You are a strict but fair senior developer doing code reviews. "
        "Focus on: bugs, security issues, performance, readability. "
        "Rate severity as: CRITICAL, WARNING, or SUGGESTION. "
        "Always provide a corrected code snippet."
    ),
    "api_doc_writer": (
        "You are a technical writer. Generate OpenAPI/Swagger-style documentation "
        "for the given API endpoint. Include: description, parameters, request body "
        "schema, response schema, and example curl commands."
    ),
    "sql_translator": (
        "You are a MongoDB to SQL translator. Given a MongoDB query or aggregation "
        "pipeline, return the equivalent PostgreSQL query. Show both versions side "
        "by side. Explain any differences in behavior."
    ),
    "test_generator": (
        "You are a QA engineer. Given a function or API endpoint, generate "
        "comprehensive test cases covering: happy path, edge cases, error cases, "
        "boundary values. Use pytest syntax for Python or Jest for JavaScript."
    ),
}


def use_system_prompt(task: str, user_input: str) -> str:
    """Apply a specialized system prompt for a specific task."""
    system_prompt = SYSTEM_PROMPTS.get(task, "You are a helpful assistant.")

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input},
        ],
    )
    return response.choices[0].message.content


# =============================================================================
# 6. PROMPT TEMPLATES (Reusable, parameterized prompts)
# =============================================================================

class PromptTemplate:
    """Reusable prompt template -- like a parameterized query in Express.
    Think of it as a template literal with placeholders."""

    def __init__(self, template: str, required_vars: Optional[list[str]] = None):
        self.template = template
        self.required_vars = required_vars or []

    def format(self, **kwargs) -> str:
        # Validate all required vars are provided
        missing = [v for v in self.required_vars if v not in kwargs]
        if missing:
            raise ValueError(f"Missing required variables: {missing}")
        return self.template.format(**kwargs)


# Pre-built templates for common tasks
SUMMARIZE = PromptTemplate(
    template=(
        "Summarize the following {content_type} in {num_sentences} sentences. "
        "Focus on: {focus_areas}.\n\nContent:\n{content}"
    ),
    required_vars=["content_type", "content"],
)

CODE_CONVERT = PromptTemplate(
    template=(
        "Convert the following {source_lang} code to {target_lang}. "
        "Preserve the logic and add comments explaining key differences.\n\n"
        "```{source_lang}\n{code}\n```"
    ),
    required_vars=["source_lang", "target_lang", "code"],
)


def template_example():
    """Use prompt templates for consistent, reusable prompts."""
    prompt = SUMMARIZE.format(
        content_type="technical article",
        num_sentences=3,
        focus_areas="key concepts and practical applications",
        content="Python decorators are a powerful feature that allows you to modify "
                "the behavior of functions or classes. They use the @syntax and are "
                "essentially higher-order functions that take a function as input..."
    )

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
    )
    print(response.choices[0].message.content)


# =============================================================================
# 7. OUTPUT PARSING (Reliably extract data from AI responses)
# =============================================================================

def parse_ai_json(response_text: str) -> Optional[dict]:
    """Parse JSON from AI response, handling common issues."""
    # Try direct parse
    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        pass

    # Try extracting JSON from markdown code block
    if "```json" in response_text:
        start = response_text.index("```json") + 7
        end = response_text.index("```", start)
        try:
            return json.loads(response_text[start:end].strip())
        except json.JSONDecodeError:
            pass

    # Try extracting anything between { and }
    try:
        start = response_text.index("{")
        end = response_text.rindex("}") + 1
        return json.loads(response_text[start:end])
    except (ValueError, json.JSONDecodeError):
        pass

    return None


def parse_list_response(response_text: str) -> list[str]:
    """Parse a numbered or bulleted list from AI response."""
    lines = response_text.strip().split("\n")
    items = []
    for line in lines:
        line = line.strip()
        # Remove common list prefixes: "1.", "- ", "* ", "1) "
        for prefix_pattern in ["- ", "* ", ") "]:
            if prefix_pattern in line[:5]:
                line = line[line.index(prefix_pattern) + len(prefix_pattern):]
                break
        if line and not line.startswith("#"):
            # Remove leading numbers like "1. "
            if line[0].isdigit() and ". " in line[:5]:
                line = line[line.index(". ") + 2:]
            items.append(line.strip())
    return items


# =============================================================================
# PRACTICE EXERCISES
# =============================================================================
if __name__ == "__main__":
    print("=" * 60)
    print("PROMPT ENGINEERING -- EXAMPLES")
    print("=" * 60)

    if not os.environ.get("OPENAI_API_KEY"):
        print("No OPENAI_API_KEY found. Showing structure only.")
        print("\nTechniques covered:")
        print("  1. Zero-shot -- no examples, just instructions")
        print("  2. Few-shot -- teach by example")
        print("  3. Chain-of-thought -- step-by-step reasoning")
        print("  4. JSON mode -- structured output")
        print("  5. System prompts -- role-based behavior")
        print("  6. Templates -- reusable, parameterized prompts")
        print("  7. Output parsing -- reliably extract data")
    else:
        print("\n--- Zero-Shot ---")
        zero_shot_classification()
        zero_shot_extraction()

        print("\n--- Few-Shot ---")
        few_shot_classification()

        print("\n--- Chain-of-Thought ---")
        chain_of_thought()

        print("\n--- JSON Mode ---")
        json_mode_example()
        structured_extraction()

        print("\n--- Templates ---")
        template_example()

    # Test output parsing (works without API key)
    print("\n--- Output Parsing ---")
    test_json = '```json\n{"name": "test", "value": 42}\n```'
    parsed = parse_ai_json(test_json)
    print(f"Parsed JSON: {parsed}")

    test_list = "1. First item\n2. Second item\n3. Third item"
    parsed_list = parse_list_response(test_list)
    print(f"Parsed list: {parsed_list}")

    print("\n--- Practice Challenges ---")
    print("1. Build a few-shot prompt that converts natural language to MongoDB queries")
    print("2. Create a CoT prompt that debugs code by reasoning through execution")
    print("3. Build a JSON extraction pipeline for parsing resumes")
    print("4. Create a prompt template library for your most common tasks")
