"""
Module 08 - Lesson 01: Fine-Tuning Basics
==========================================

Fine-tuning = training a model on YOUR specific data so it behaves
exactly the way you want, without needing long prompts.

Think of it like this (MERN analogy):
- Prompt Engineering = configuring middleware at runtime
- Fine-Tuning = modifying the framework source code itself

When to fine-tune vs prompt engineer:
- Prompt first. Always. Fine-tuning is expensive and slow.
- Fine-tune ONLY when prompts can't achieve consistent results.

This lesson: preparing data, calling the fine-tuning API, evaluating.
"""

import os
import json
import time
import random
import csv
from datetime import datetime
from typing import Optional
from dataclasses import dataclass

# In production: pip install openai tiktoken
# import openai
# import tiktoken


# =============================================================================
# SECTION 1: WHEN TO FINE-TUNE vs PROMPT ENGINEER
# =============================================================================

DECISION_FRAMEWORK = """
Decision Framework: Fine-Tune or Prompt Engineer?
==================================================

USE PROMPT ENGINEERING WHEN:
  [x] Task can be described in natural language instructions
  [x] You have < 50 examples of desired behavior
  [x] Output format can be specified in the prompt
  [x] You need flexibility to change behavior quickly
  [x] Cost per API call is acceptable
  [x] Latency from long system prompts is OK

  Examples: General Q&A, basic classification, content generation,
            code generation, data extraction

USE FEW-SHOT PROMPTING WHEN:
  [x] Prompt engineering alone is inconsistent
  [x] You have 3-10 great examples of input/output pairs
  [x] Examples fit within the context window

  Examples: Specific formatting, domain-specific classification,
            consistent tone/style

USE FINE-TUNING WHEN:
  [x] You have 50-10,000+ high-quality examples
  [x] You need CONSISTENT output format/style every time
  [x] System prompt is very long (>500 tokens) and always the same
  [x] You need lower latency (shorter prompts = faster)
  [x] You need lower cost per call (fewer input tokens)
  [x] The task is very domain-specific

  Examples: Company-specific classification, medical/legal terminology,
            specific JSON output format, brand voice, code style

NEVER FINE-TUNE WHEN:
  [x] You haven't tried prompt engineering thoroughly
  [x] You have fewer than 50 examples
  [x] Your use case changes frequently
  [x] You need the model to use new/real-time information (use RAG instead)
"""


# =============================================================================
# SECTION 2: PREPARING TRAINING DATA
# =============================================================================

@dataclass
class TrainingExample:
    """One training example for fine-tuning."""
    system_prompt: str
    user_message: str
    assistant_response: str


def create_training_data_for_customer_support():
    """
    Example: Fine-tune a model for customer support classification.

    The model should categorize support tickets into:
    - billing, technical, feature_request, bug_report, general

    And respond in a specific format every time.
    """

    examples = [
        TrainingExample(
            system_prompt="You are a support ticket classifier. Classify the ticket and respond in JSON format with 'category', 'priority' (1-5), and 'suggested_action' fields.",
            user_message="I was charged twice for my subscription this month. Order #12345.",
            assistant_response=json.dumps({
                "category": "billing",
                "priority": 1,
                "suggested_action": "Initiate refund for duplicate charge, escalate to billing team",
                "confidence": 0.95,
            }),
        ),
        TrainingExample(
            system_prompt="You are a support ticket classifier. Classify the ticket and respond in JSON format with 'category', 'priority' (1-5), and 'suggested_action' fields.",
            user_message="The app crashes every time I try to upload a file larger than 10MB.",
            assistant_response=json.dumps({
                "category": "bug_report",
                "priority": 2,
                "suggested_action": "Log bug for file upload size handling, check server upload limits",
                "confidence": 0.92,
            }),
        ),
        TrainingExample(
            system_prompt="You are a support ticket classifier. Classify the ticket and respond in JSON format with 'category', 'priority' (1-5), and 'suggested_action' fields.",
            user_message="It would be great if you could add dark mode to the dashboard.",
            assistant_response=json.dumps({
                "category": "feature_request",
                "priority": 4,
                "suggested_action": "Add to feature backlog, tag as UI enhancement",
                "confidence": 0.98,
            }),
        ),
        TrainingExample(
            system_prompt="You are a support ticket classifier. Classify the ticket and respond in JSON format with 'category', 'priority' (1-5), and 'suggested_action' fields.",
            user_message="I can't log in to my account. I've tried resetting my password 3 times.",
            assistant_response=json.dumps({
                "category": "technical",
                "priority": 1,
                "suggested_action": "Check account lock status, verify email on file, assist with manual reset",
                "confidence": 0.90,
            }),
        ),
        TrainingExample(
            system_prompt="You are a support ticket classifier. Classify the ticket and respond in JSON format with 'category', 'priority' (1-5), and 'suggested_action' fields.",
            user_message="How do I export my data to CSV?",
            assistant_response=json.dumps({
                "category": "general",
                "priority": 5,
                "suggested_action": "Direct to documentation: Settings > Export > CSV format",
                "confidence": 0.88,
            }),
        ),
    ]

    return examples


def convert_to_openai_format(examples: list[TrainingExample]) -> list[dict]:
    """
    Convert training examples to OpenAI's JSONL format.

    OpenAI fine-tuning requires this specific format:
    {"messages": [
        {"role": "system", "content": "..."},
        {"role": "user", "content": "..."},
        {"role": "assistant", "content": "..."}
    ]}

    Each line in the file is one JSON object (JSONL format).
    """

    formatted = []
    for ex in examples:
        formatted.append({
            "messages": [
                {"role": "system", "content": ex.system_prompt},
                {"role": "user", "content": ex.user_message},
                {"role": "assistant", "content": ex.assistant_response},
            ]
        })
    return formatted


def save_training_file(examples: list[dict], filepath: str = "training_data.jsonl"):
    """
    Save training data as JSONL (JSON Lines) file.
    Each line is a separate JSON object -- NOT a JSON array.

    This is like NDJSON if you've used it in Node streaming.
    """

    with open(filepath, "w", encoding="utf-8") as f:
        for example in examples:
            f.write(json.dumps(example) + "\n")

    print(f"Saved {len(examples)} examples to {filepath}")
    return filepath


def validate_training_data(filepath: str) -> dict:
    """
    Validate training data before uploading to OpenAI.
    Catches common issues that would cause the fine-tuning job to fail.
    """

    issues = []
    warnings = []
    stats = {
        "total_examples": 0,
        "total_tokens_estimate": 0,
        "avg_messages_per_example": 0,
        "has_system_message": 0,
    }

    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()

    for i, line in enumerate(lines):
        line_num = i + 1

        # Check: valid JSON
        try:
            data = json.loads(line.strip())
        except json.JSONDecodeError:
            issues.append(f"Line {line_num}: Invalid JSON")
            continue

        stats["total_examples"] += 1

        # Check: has 'messages' key
        if "messages" not in data:
            issues.append(f"Line {line_num}: Missing 'messages' key")
            continue

        messages = data["messages"]

        # Check: messages is a list
        if not isinstance(messages, list):
            issues.append(f"Line {line_num}: 'messages' must be a list")
            continue

        # Check: at least 2 messages (user + assistant)
        if len(messages) < 2:
            issues.append(f"Line {line_num}: Need at least user + assistant messages")

        # Check: valid roles
        valid_roles = {"system", "user", "assistant"}
        for msg in messages:
            if msg.get("role") not in valid_roles:
                issues.append(f"Line {line_num}: Invalid role '{msg.get('role')}'")
            if not msg.get("content"):
                issues.append(f"Line {line_num}: Empty content for {msg.get('role')}")

        # Check: ends with assistant message
        if messages and messages[-1].get("role") != "assistant":
            issues.append(f"Line {line_num}: Last message must be from 'assistant'")

        # Check: has system message
        if any(m.get("role") == "system" for m in messages):
            stats["has_system_message"] += 1

        # Estimate tokens (rough: 1 token ~= 4 chars for English)
        total_chars = sum(len(m.get("content", "")) for m in messages)
        stats["total_tokens_estimate"] += total_chars // 4

        stats["avg_messages_per_example"] = (
            sum(len(json.loads(l).get("messages", [])) for l in lines if l.strip())
            / max(stats["total_examples"], 1)
        )

    # Warnings
    if stats["total_examples"] < 10:
        warnings.append(f"Only {stats['total_examples']} examples. OpenAI recommends at least 10, ideally 50+.")
    if stats["total_examples"] > 0 and stats["has_system_message"] < stats["total_examples"]:
        warnings.append("Not all examples have system messages. Consider adding for consistency.")

    # Cost estimate
    # Fine-tuning costs ~$0.008/1K tokens for gpt-4o-mini (as of late 2024)
    estimated_cost = (stats["total_tokens_estimate"] / 1000) * 0.008 * 3  # 3 epochs default
    stats["estimated_cost_usd"] = round(estimated_cost, 2)

    result = {
        "valid": len(issues) == 0,
        "issues": issues,
        "warnings": warnings,
        "stats": stats,
    }

    return result


# =============================================================================
# SECTION 3: GENERATING MORE TRAINING DATA
# =============================================================================

def generate_synthetic_training_data(
    category: str,
    num_examples: int = 20,
    system_prompt: str = "",
) -> list[TrainingExample]:
    """
    Use AI to generate MORE training data from a few examples.

    Strategy:
    1. Write 10-20 examples manually (gold standard)
    2. Use GPT-4 to generate 50-100 more variations
    3. Manually review & filter the generated ones
    4. Combine for your training set

    This function simulates that process.
    """

    # Templates for generating support ticket variations
    ticket_templates = {
        "billing": [
            "I was charged ${amount} but my plan is ${plan}",
            "My invoice shows an extra charge for {service}",
            "I cancelled last month but was still billed",
            "Can I get a refund for {reason}?",
            "Payment failed but my card is working fine",
            "I need to update my billing information",
            "Why was I upgraded without consent?",
            "Duplicate charge on {date}",
        ],
        "technical": [
            "App crashes when I {action}",
            "Getting error code {error_code} on {page}",
            "Can't connect to {service} since the update",
            "The {feature} is loading very slowly",
            "API returns 500 error on {endpoint}",
            "WebSocket connection keeps dropping",
            "Authentication tokens expire too quickly",
        ],
        "bug_report": [
            "The {feature} shows incorrect data",
            "Button on {page} doesn't respond",
            "Notifications are not being sent for {event}",
            "Search results are wrong for {query}",
            "PDF export has formatting issues",
            "Mobile app layout broken on {device}",
        ],
        "feature_request": [
            "Can you add support for {technology}?",
            "It would be helpful to have {feature}",
            "Please add {integration} integration",
            "We need bulk {action} functionality",
            "Dark mode for the {section} would be great",
            "Add keyboard shortcuts for {action}",
        ],
    }

    templates = ticket_templates.get(category, ticket_templates["billing"])
    examples = []

    # Fill in templates with random values
    fill_values = {
        "amount": ["$9.99", "$29.99", "$99.99", "$199.99"],
        "plan": ["Basic", "Pro", "Enterprise", "Starter"],
        "service": ["premium support", "extra storage", "API access"],
        "reason": ["unused days", "service outage", "wrong plan"],
        "date": ["January 15th", "last Friday", "Dec 1st"],
        "action": ["upload files", "save settings", "generate reports"],
        "error_code": ["E401", "E500", "ERR_CONN", "TIMEOUT"],
        "page": ["dashboard", "settings", "billing page", "profile"],
        "feature": ["chart widget", "export tool", "search bar"],
        "endpoint": ["/api/users", "/api/export", "/api/search"],
        "service": ["database", "email service", "file storage"],
        "event": ["new messages", "status changes", "mentions"],
        "query": ["special characters", "long strings", "emoji"],
        "device": ["iPhone 15", "Samsung Galaxy", "iPad"],
        "technology": ["GraphQL", "SSO", "OAuth2", "webhooks"],
        "integration": ["Slack", "Jira", "GitHub", "Notion"],
        "section": ["analytics dashboard", "admin panel", "editor"],
    }

    for i in range(min(num_examples, len(templates) * 3)):
        template = templates[i % len(templates)]

        # Replace placeholders
        text = template
        for key, values in fill_values.items():
            placeholder = "{" + key + "}"
            if placeholder in text:
                text = text.replace(placeholder, random.choice(values))

        priority = random.randint(1, 5) if category != "billing" else random.randint(1, 3)

        examples.append(TrainingExample(
            system_prompt=system_prompt or "Classify this support ticket.",
            user_message=text,
            assistant_response=json.dumps({
                "category": category,
                "priority": priority,
                "suggested_action": f"Route to {category} team",
                "confidence": round(random.uniform(0.8, 0.99), 2),
            }),
        ))

    return examples


# =============================================================================
# SECTION 4: OPENAI FINE-TUNING API
# =============================================================================

class FineTuningManager:
    """
    Manages the OpenAI fine-tuning workflow.

    Steps:
    1. Upload training file
    2. Create fine-tuning job
    3. Monitor progress
    4. Use the fine-tuned model
    """

    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        # In production: self.client = openai.OpenAI(api_key=self.api_key)
        self.client = None  # Mock for demo

    def upload_training_file(self, filepath: str) -> dict:
        """
        Step 1: Upload the JSONL training file to OpenAI.

        Real code:
            file = self.client.files.create(
                file=open(filepath, "rb"),
                purpose="fine-tune"
            )
            return file
        """
        print(f"Uploading {filepath} to OpenAI...")
        # Mock response
        return {
            "id": "file-abc123",
            "object": "file",
            "bytes": 12345,
            "filename": os.path.basename(filepath),
            "purpose": "fine-tune",
            "status": "processed",
        }

    def create_fine_tuning_job(
        self,
        training_file_id: str,
        model: str = "gpt-4o-mini-2024-07-18",
        n_epochs: int = 3,
        suffix: str = "my-custom-model",
        hyperparameters: dict = None,
    ) -> dict:
        """
        Step 2: Start the fine-tuning job.

        Real code:
            job = self.client.fine_tuning.jobs.create(
                training_file=training_file_id,
                model=model,
                suffix=suffix,
                hyperparameters={
                    "n_epochs": n_epochs,
                    "batch_size": "auto",
                    "learning_rate_multiplier": "auto",
                },
            )
            return job
        """
        print(f"Creating fine-tuning job...")
        print(f"  Model: {model}")
        print(f"  Training file: {training_file_id}")
        print(f"  Epochs: {n_epochs}")
        print(f"  Suffix: {suffix}")

        return {
            "id": "ftjob-abc123",
            "object": "fine_tuning.job",
            "model": model,
            "status": "validating_files",
            "training_file": training_file_id,
            "hyperparameters": {
                "n_epochs": n_epochs,
                "batch_size": "auto",
                "learning_rate_multiplier": "auto",
            },
            "suffix": suffix,
            "created_at": int(time.time()),
        }

    def monitor_job(self, job_id: str) -> dict:
        """
        Step 3: Monitor fine-tuning progress.

        Real code:
            job = self.client.fine_tuning.jobs.retrieve(job_id)

            # List events (like watching build logs)
            events = self.client.fine_tuning.jobs.list_events(job_id, limit=10)
            for event in events:
                print(f"  [{event.created_at}] {event.message}")

            return job
        """
        # Simulate progress
        stages = [
            ("validating_files", "Validating training file format..."),
            ("queued", "Job queued, waiting for GPU..."),
            ("running", "Training epoch 1/3... loss=0.45"),
            ("running", "Training epoch 2/3... loss=0.28"),
            ("running", "Training epoch 3/3... loss=0.15"),
            ("succeeded", "Fine-tuning complete! Model ready."),
        ]

        print(f"\nMonitoring job {job_id}:")
        for status, message in stages:
            print(f"  [{status}] {message}")

        return {
            "id": job_id,
            "status": "succeeded",
            "fine_tuned_model": "ft:gpt-4o-mini-2024-07-18:my-org:my-custom-model:abc123",
            "trained_tokens": 15000,
            "result_files": ["file-result-123"],
        }

    def use_fine_tuned_model(self, model_id: str, prompt: str) -> dict:
        """
        Step 4: Use your fine-tuned model.

        The ONLY difference from normal API usage is the model name.
        Instead of "gpt-4o-mini", you use "ft:gpt-4o-mini:my-org:suffix:id"

        Real code:
            response = self.client.chat.completions.create(
                model=model_id,  # Your fine-tuned model ID
                messages=[
                    {"role": "user", "content": prompt}
                ],
                # No system prompt needed! It's baked into the model.
                # This is the whole point -- shorter prompts, lower cost.
            )
            return response
        """
        print(f"\nUsing fine-tuned model: {model_id}")
        print(f"Input: {prompt}")

        # Mock response
        return {
            "model": model_id,
            "response": json.dumps({
                "category": "billing",
                "priority": 1,
                "suggested_action": "Process refund immediately",
                "confidence": 0.97,
            }),
            "usage": {
                "prompt_tokens": len(prompt.split()),
                "completion_tokens": 25,
                "total_tokens": len(prompt.split()) + 25,
            },
        }


# =============================================================================
# SECTION 5: EVALUATING FINE-TUNED MODELS
# =============================================================================

class ModelEvaluator:
    """
    Evaluate a fine-tuned model against a test set.

    Like unit testing but for AI models.
    You wouldn't deploy code without tests -- don't deploy models without eval.
    """

    def __init__(self):
        self.results = []

    def create_test_set(self) -> list[dict]:
        """
        Create a held-out test set.

        Rule of thumb:
        - 80% of your data for training
        - 10% for validation (OpenAI does this automatically)
        - 10% for YOUR evaluation (this test set)

        NEVER include test examples in training data!
        """
        test_cases = [
            {
                "input": "I was charged $50 instead of $25 for my monthly plan",
                "expected_category": "billing",
                "expected_priority_range": (1, 2),
            },
            {
                "input": "The export feature creates corrupted PDF files",
                "expected_category": "bug_report",
                "expected_priority_range": (1, 3),
            },
            {
                "input": "Can you add integration with Salesforce?",
                "expected_category": "feature_request",
                "expected_priority_range": (3, 5),
            },
            {
                "input": "Server returns 502 when uploading images over 5MB",
                "expected_category": "technical",
                "expected_priority_range": (1, 3),
            },
            {
                "input": "What are your business hours?",
                "expected_category": "general",
                "expected_priority_range": (4, 5),
            },
        ]
        return test_cases

    def evaluate_response(self, model_output: str, expected: dict) -> dict:
        """Evaluate a single model response against expected output."""
        try:
            output = json.loads(model_output)
        except json.JSONDecodeError:
            return {
                "pass": False,
                "reason": "Output is not valid JSON",
                "expected": expected,
                "got": model_output,
            }

        checks = {
            "valid_json": True,
            "correct_category": output.get("category") == expected["expected_category"],
            "has_priority": "priority" in output,
            "priority_in_range": (
                expected["expected_priority_range"][0]
                <= output.get("priority", 0)
                <= expected["expected_priority_range"][1]
            ),
            "has_suggested_action": bool(output.get("suggested_action")),
            "has_confidence": "confidence" in output,
        }

        passed = all(checks.values())

        return {
            "pass": passed,
            "checks": checks,
            "score": sum(checks.values()) / len(checks),
            "output": output,
        }

    def run_evaluation(self, test_cases: list[dict], model_name: str = "mock") -> dict:
        """
        Run full evaluation suite.

        Returns metrics similar to what you'd see in ML papers:
        accuracy, precision, recall (but simplified for our use case).
        """
        print(f"\nEvaluating model: {model_name}")
        print(f"Test cases: {len(test_cases)}")
        print("-" * 40)

        results = []
        correct = 0
        total = len(test_cases)

        for i, test in enumerate(test_cases):
            # In production, this would call the actual fine-tuned model
            # response = client.chat.completions.create(model=model_name, ...)

            # Mock: simulate model response
            mock_output = json.dumps({
                "category": test["expected_category"],  # Simulate correct prediction
                "priority": random.randint(*test["expected_priority_range"]),
                "suggested_action": f"Handle {test['expected_category']} issue",
                "confidence": round(random.uniform(0.8, 0.99), 2),
            })

            eval_result = self.evaluate_response(mock_output, test)
            results.append(eval_result)

            if eval_result["pass"]:
                correct += 1

            status = "PASS" if eval_result["pass"] else "FAIL"
            print(f"  Test {i+1}: [{status}] Score: {eval_result['score']:.2f} "
                  f"- {test['input'][:50]}...")

        accuracy = correct / total

        summary = {
            "model": model_name,
            "total_tests": total,
            "passed": correct,
            "failed": total - correct,
            "accuracy": round(accuracy, 4),
            "avg_score": round(
                sum(r["score"] for r in results) / len(results), 4
            ),
            "timestamp": datetime.now().isoformat(),
        }

        print(f"\n{'='*40}")
        print(f"Results: {correct}/{total} passed ({accuracy:.1%} accuracy)")
        print(f"Average score: {summary['avg_score']:.2%}")

        return summary


# =============================================================================
# SECTION 6: COST COMPARISON
# =============================================================================

def compare_costs(
    daily_requests: int = 1000,
    avg_prompt_tokens: int = 500,
    avg_completion_tokens: int = 200,
):
    """
    Compare costs: base model with long prompt vs fine-tuned model.

    Fine-tuning saves money when:
    - Your system prompt is very long (baked into the model instead)
    - You make many API calls per day
    """

    # Pricing (per 1M tokens, approximate as of late 2024)
    pricing = {
        "gpt-4o-mini (base)": {
            "input": 0.15,
            "output": 0.60,
        },
        "gpt-4o-mini (fine-tuned)": {
            "input": 0.30,   # 2x base input price
            "output": 1.20,  # 2x base output price
        },
        "gpt-4o (base)": {
            "input": 2.50,
            "output": 10.00,
        },
    }

    # With base model: long system prompt = more input tokens
    base_prompt_tokens = avg_prompt_tokens + 300  # +300 for system prompt
    # With fine-tuned: no system prompt needed
    ft_prompt_tokens = avg_prompt_tokens  # System behavior is baked in

    print(f"\nCost Comparison ({daily_requests} requests/day)")
    print(f"{'='*60}")

    for model_name, prices in pricing.items():
        if "fine-tuned" in model_name:
            prompt_tokens = ft_prompt_tokens
        else:
            prompt_tokens = base_prompt_tokens

        daily_input_cost = (prompt_tokens * daily_requests / 1_000_000) * prices["input"]
        daily_output_cost = (avg_completion_tokens * daily_requests / 1_000_000) * prices["output"]
        daily_total = daily_input_cost + daily_output_cost
        monthly_total = daily_total * 30

        print(f"\n{model_name}:")
        print(f"  Input tokens/request: {prompt_tokens}")
        print(f"  Daily cost:  ${daily_total:.2f}")
        print(f"  Monthly cost: ${monthly_total:.2f}")

    # Fine-tuning training cost
    training_tokens = 50000  # 50K tokens in training data
    epochs = 3
    training_cost = (training_tokens * epochs / 1_000_000) * 8.0  # $8/1M training tokens
    print(f"\nOne-time fine-tuning cost: ${training_cost:.2f}")
    print(f"(This is a one-time cost, amortized over all future requests)")


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Fine-Tuning Basics")
    print("=" * 60)

    # --- Decision framework ---
    print(DECISION_FRAMEWORK)

    # --- Step 1: Prepare training data ---
    print("\n--- Step 1: Prepare Training Data ---")
    examples = create_training_data_for_customer_support()
    print(f"Created {len(examples)} manual examples")

    # Generate more synthetic data
    for category in ["billing", "technical", "bug_report", "feature_request"]:
        synthetic = generate_synthetic_training_data(
            category=category,
            num_examples=10,
            system_prompt="Classify this support ticket and respond in JSON.",
        )
        examples.extend(synthetic)

    print(f"Total examples after augmentation: {len(examples)}")

    # Convert to OpenAI format
    formatted = convert_to_openai_format(examples)

    # Save to file
    filepath = "training_data_demo.jsonl"
    save_training_file(formatted, filepath)

    # Validate
    print("\n--- Step 2: Validate Training Data ---")
    validation = validate_training_data(filepath)
    print(json.dumps(validation, indent=2))

    # Clean up temp file
    os.remove(filepath)

    # --- Step 3: Fine-tuning workflow ---
    print("\n--- Step 3: Fine-Tuning Workflow ---")
    manager = FineTuningManager()

    # Upload file
    file_result = manager.upload_training_file("training_data.jsonl")
    print(f"File uploaded: {file_result['id']}")

    # Create job
    job = manager.create_fine_tuning_job(
        training_file_id=file_result["id"],
        model="gpt-4o-mini-2024-07-18",
        n_epochs=3,
        suffix="support-classifier",
    )
    print(f"Job created: {job['id']}")

    # Monitor
    result = manager.monitor_job(job["id"])
    model_id = result["fine_tuned_model"]
    print(f"Fine-tuned model: {model_id}")

    # Use it
    response = manager.use_fine_tuned_model(
        model_id=model_id,
        prompt="I was charged twice this month for my Premium plan.",
    )
    print(f"Response: {response['response']}")

    # --- Step 4: Evaluate ---
    print("\n--- Step 4: Evaluate Model ---")
    evaluator = ModelEvaluator()
    test_set = evaluator.create_test_set()
    eval_results = evaluator.run_evaluation(test_set, model_name=model_id)
    print(f"\nFinal evaluation: {json.dumps(eval_results, indent=2)}")

    # --- Cost comparison ---
    print("\n--- Cost Comparison ---")
    compare_costs(daily_requests=1000)

    print("\n" + "=" * 60)
    print("Key Takeaways:")
    print("=" * 60)
    print("""
    1. ALWAYS try prompt engineering first -- fine-tuning is a last resort
    2. You need 50+ high-quality examples (more is better)
    3. Data quality > data quantity
    4. Validate your JSONL before uploading
    5. Always keep a test set for evaluation
    6. Fine-tuned models cost ~2x per token but use fewer tokens
    7. The real savings come from eliminating long system prompts
    8. Re-evaluate regularly -- model behavior can drift
    """)
