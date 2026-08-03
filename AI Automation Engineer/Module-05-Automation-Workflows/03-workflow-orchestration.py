"""
Module 05 - Lesson 03: Workflow Orchestration
===============================================
Build multi-step AI workflows with proper error handling, retries,
logging, and configuration. Think of this as building robust
backend services - same principles from your Node/Express work.

Prerequisites: pip install openai tenacity python-dotenv
"""

import os
import json
import time
import logging
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field
from typing import Any, Callable

# =============================================================================
# 1. CONFIGURATION MANAGEMENT - Like dotenv + config in Node
# =============================================================================

def setup_config():
    """
    Environment variables + config files. Same as dotenv in Node.
    pip install python-dotenv
    """
    from dotenv import load_dotenv

    # Load .env file (create one with your keys)
    load_dotenv()  # Like require('dotenv').config()

    # Access env vars - same as process.env.OPENAI_API_KEY
    config = {
        "openai_api_key": os.getenv("OPENAI_API_KEY", "sk-demo-key"),
        "database_url": os.getenv("DATABASE_URL", "sqlite:///workflow.db"),
        "log_level": os.getenv("LOG_LEVEL", "INFO"),
        "max_retries": int(os.getenv("MAX_RETRIES", "3")),
        "batch_size": int(os.getenv("BATCH_SIZE", "10")),
    }
    return config


# =============================================================================
# 2. LOGGING - Like winston/pino in Node
# =============================================================================

def setup_logging(log_level: str = "INFO") -> logging.Logger:
    """
    Python's built-in logging > console.log for production.
    Like winston in Node but built into the standard library.
    """
    logger = logging.getLogger("workflow")
    logger.setLevel(getattr(logging, log_level))

    if not logger.handlers:
        # Console handler - like winston console transport
        console = logging.StreamHandler()
        console.setFormatter(logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            datefmt="%H:%M:%S",
        ))
        logger.addHandler(console)

        # File handler - like winston file transport
        file_handler = logging.FileHandler("workflow.log")
        file_handler.setFormatter(logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
        ))
        logger.addHandler(file_handler)

    return logger


logger = setup_logging()


# =============================================================================
# 3. RETRY LOGIC - Like axios-retry or async-retry in Node
# =============================================================================

def retry_with_backoff(
    func: Callable,
    max_retries: int = 3,
    base_delay: float = 1.0,
    backoff_factor: float = 2.0,
    exceptions: tuple = (Exception,),
):
    """
    Retry with exponential backoff. Essential for API calls.
    Like async-retry in Node: retry(fn, { retries: 3, factor: 2 })
    """
    for attempt in range(1, max_retries + 1):
        try:
            return func()
        except exceptions as e:
            if attempt == max_retries:
                logger.error(f"Failed after {max_retries} attempts: {e}")
                raise
            delay = base_delay * (backoff_factor ** (attempt - 1))
            logger.warning(f"Attempt {attempt} failed: {e}. Retrying in {delay:.1f}s...")
            time.sleep(delay)


# Using the tenacity library (more powerful, like p-retry)
def tenacity_retry_example():
    """
    tenacity is the go-to retry library for Python.
    pip install tenacity
    """
    from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((ConnectionError, TimeoutError)),
        before_sleep=lambda state: logger.info(f"Retrying... attempt {state.attempt_number}"),
    )
    def call_external_api():
        """This will auto-retry on connection/timeout errors."""
        # response = requests.get("https://api.example.com/data", timeout=5)
        # return response.json()
        return {"status": "ok"}

    return call_external_api()


# =============================================================================
# 4. WORKFLOW STEP ABSTRACTION
# =============================================================================

@dataclass
class StepResult:
    """Result of a workflow step."""
    step_name: str
    success: bool
    data: Any = None
    error: str = None
    duration_ms: float = 0
    metadata: dict = field(default_factory=dict)


class WorkflowStep:
    """
    A single step in a multi-step workflow.
    Like Express middleware - each step processes and passes data forward.
    """
    def __init__(self, name: str, func: Callable, retries: int = 2):
        self.name = name
        self.func = func
        self.retries = retries

    def execute(self, input_data: Any) -> StepResult:
        start = time.time()
        try:
            result = retry_with_backoff(
                lambda: self.func(input_data),
                max_retries=self.retries,
            )
            duration = (time.time() - start) * 1000
            logger.info(f"Step '{self.name}' completed in {duration:.0f}ms")
            return StepResult(
                step_name=self.name, success=True, data=result, duration_ms=duration
            )
        except Exception as e:
            duration = (time.time() - start) * 1000
            logger.error(f"Step '{self.name}' failed: {e}")
            return StepResult(
                step_name=self.name, success=False, error=str(e), duration_ms=duration
            )


# =============================================================================
# 5. WORKFLOW ENGINE - Orchestrating multi-step pipelines
# =============================================================================

class Workflow:
    """
    Multi-step workflow engine. Think of it as a pipeline of Express
    middleware functions, each transforming the data for the next step.
    """
    def __init__(self, name: str):
        self.name = name
        self.steps: list[WorkflowStep] = []
        self.results: list[StepResult] = []
        self.on_error: str = "stop"  # "stop" or "continue"

    def add_step(self, name: str, func: Callable, retries: int = 2) -> "Workflow":
        self.steps.append(WorkflowStep(name, func, retries))
        return self  # Chainable, like Express app.use().use()

    def run(self, initial_data: Any = None) -> list[StepResult]:
        """Run all steps sequentially, passing output to next step."""
        logger.info(f"Starting workflow: {self.name}")
        start = time.time()
        self.results = []
        current_data = initial_data

        for step in self.steps:
            logger.info(f"Running step: {step.name}")
            result = step.execute(current_data)
            self.results.append(result)

            if not result.success:
                if self.on_error == "stop":
                    logger.error(f"Workflow stopped at step: {step.name}")
                    break
                logger.warning(f"Step failed but continuing: {step.name}")
            else:
                current_data = result.data

        total_time = (time.time() - start) * 1000
        success_count = sum(1 for r in self.results if r.success)
        logger.info(
            f"Workflow '{self.name}' completed: {success_count}/{len(self.results)} "
            f"steps succeeded in {total_time:.0f}ms"
        )
        return self.results

    def get_summary(self) -> dict:
        return {
            "workflow": self.name,
            "steps": [
                {
                    "name": r.step_name,
                    "success": r.success,
                    "duration_ms": round(r.duration_ms, 1),
                    "error": r.error,
                }
                for r in self.results
            ],
            "total_duration_ms": round(sum(r.duration_ms for r in self.results), 1),
            "success": all(r.success for r in self.results),
        }


# =============================================================================
# 6. CHAINING API CALLS - Real-world workflow example
# =============================================================================

def document_processing_pipeline():
    """
    Real-world example: Process a batch of documents through AI.
    Fetch -> Validate -> AI Process -> Store -> Notify
    """
    # Step 1: Fetch raw data
    def fetch_documents(config: dict) -> list[dict]:
        logger.info(f"Fetching documents (batch_size={config.get('batch_size', 5)})")
        # In production: requests.get(api_url) or database query
        return [
            {"id": 1, "title": "Q4 Report", "text": "Revenue increased by 23% in Q4 2025..."},
            {"id": 2, "title": "Product Update", "text": "New feature: AI-powered search launched..."},
            {"id": 3, "title": "Team Memo", "text": "Engineering team grew to 50 members..."},
        ]

    # Step 2: Validate and clean
    def validate_documents(docs: list[dict]) -> list[dict]:
        valid = []
        for doc in docs:
            if doc.get("text") and len(doc["text"]) > 10:
                doc["text"] = doc["text"].strip()
                doc["word_count"] = len(doc["text"].split())
                valid.append(doc)
            else:
                logger.warning(f"Skipping invalid doc: {doc.get('id')}")
        logger.info(f"Validated {len(valid)}/{len(docs)} documents")
        return valid

    # Step 3: AI processing (mock)
    def ai_process(docs: list[dict]) -> list[dict]:
        for doc in docs:
            # Replace with real OpenAI/Anthropic call
            doc["summary"] = f"AI Summary of '{doc['title']}': {doc['text'][:40]}..."
            doc["sentiment"] = "positive"
            doc["processed_at"] = datetime.utcnow().isoformat()
        logger.info(f"AI-processed {len(docs)} documents")
        return docs

    # Step 4: Store results
    def store_results(docs: list[dict]) -> dict:
        output_path = Path("workflow_output.json")
        with open(output_path, "w") as f:
            json.dump(docs, f, indent=2)
        logger.info(f"Stored {len(docs)} results to {output_path}")
        return {"stored": len(docs), "path": str(output_path)}

    # Step 5: Generate report
    def generate_report(store_info: dict) -> dict:
        report = {
            "timestamp": datetime.utcnow().isoformat(),
            "documents_processed": store_info["stored"],
            "output_file": store_info["path"],
            "status": "complete",
        }
        logger.info(f"Report: {json.dumps(report)}")
        return report

    # Build and run the workflow
    workflow = Workflow("Document Processing Pipeline")
    workflow.add_step("fetch", fetch_documents, retries=3)
    workflow.add_step("validate", validate_documents, retries=1)
    workflow.add_step("ai_process", ai_process, retries=3)
    workflow.add_step("store", store_results, retries=2)
    workflow.add_step("report", generate_report, retries=1)

    results = workflow.run(initial_data={"batch_size": 10})

    print("\nWorkflow Summary:")
    print(json.dumps(workflow.get_summary(), indent=2))
    return results


# =============================================================================
# 7. PARALLEL WORKFLOW BRANCHES
# =============================================================================

def parallel_workflow_demo():
    """
    Run independent steps in parallel. Like Promise.all() in JavaScript.
    """
    from concurrent.futures import ThreadPoolExecutor, as_completed

    def summarize_doc(doc: dict) -> dict:
        time.sleep(0.5)  # Simulate AI call
        return {**doc, "summary": f"Summary of {doc['title']}"}

    documents = [
        {"id": i, "title": f"Document {i}", "text": f"Content for doc {i}..."}
        for i in range(1, 6)
    ]

    # Sequential: like for...of with await
    start = time.time()
    sequential_results = [summarize_doc(d) for d in documents]
    seq_time = time.time() - start
    print(f"Sequential: {seq_time:.2f}s")

    # Parallel: like Promise.all([docs.map(d => summarize(d))])
    start = time.time()
    parallel_results = []
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = {executor.submit(summarize_doc, doc): doc for doc in documents}
        for future in as_completed(futures):
            parallel_results.append(future.result())
    par_time = time.time() - start
    print(f"Parallel: {par_time:.2f}s ({seq_time/par_time:.1f}x speedup)")


# =============================================================================
# 8. ERROR RECOVERY PATTERNS
# =============================================================================

class CheckpointWorkflow(Workflow):
    """Workflow with checkpointing - resume from where it failed."""

    def __init__(self, name: str, checkpoint_file: str = "checkpoint.json"):
        super().__init__(name)
        self.checkpoint_file = checkpoint_file

    def save_checkpoint(self, step_index: int, data: Any):
        checkpoint = {"step_index": step_index, "data": data, "timestamp": datetime.utcnow().isoformat()}
        with open(self.checkpoint_file, "w") as f:
            json.dump(checkpoint, f, default=str)
        logger.info(f"Checkpoint saved at step {step_index}")

    def load_checkpoint(self) -> tuple[int, Any] | None:
        if not Path(self.checkpoint_file).exists():
            return None
        with open(self.checkpoint_file) as f:
            cp = json.load(f)
        logger.info(f"Resuming from step {cp['step_index']}")
        return cp["step_index"], cp["data"]

    def run(self, initial_data: Any = None) -> list[StepResult]:
        checkpoint = self.load_checkpoint()
        start_step = 0
        current_data = initial_data

        if checkpoint:
            start_step, current_data = checkpoint
            start_step += 1  # Start from the NEXT step

        self.results = []
        for i, step in enumerate(self.steps):
            if i < start_step:
                logger.info(f"Skipping completed step: {step.name}")
                continue

            result = step.execute(current_data)
            self.results.append(result)

            if result.success:
                current_data = result.data
                self.save_checkpoint(i, current_data)
            else:
                logger.error(f"Failed at step {step.name}. Resume later with same input.")
                break

        # Cleanup checkpoint on success
        if all(r.success for r in self.results):
            Path(self.checkpoint_file).unlink(missing_ok=True)

        return self.results


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("WORKFLOW ORCHESTRATION")
    print("=" * 60)

    print("\n--- Document Processing Pipeline ---")
    document_processing_pipeline()

    print("\n--- Parallel Workflow ---")
    parallel_workflow_demo()

    print("\n--- Retry Example ---")
    result = retry_with_backoff(lambda: {"status": "ok"}, max_retries=3)
    print(f"Result: {result}")

    # Cleanup
    for f in ["workflow_output.json", "checkpoint.json", "workflow.log"]:
        Path(f).unlink(missing_ok=True)

    # =========================================================================
    # PRACTICE EXERCISES
    # =========================================================================
    print("\n" + "=" * 60)
    print("PRACTICE EXERCISES")
    print("=" * 60)
    print("""
    1. Build a content pipeline: scrape 10 articles -> summarize each
       with AI -> store in SQLite -> generate HTML report. Use the
       Workflow class with proper error handling.

    2. Add email notifications to the pipeline: send an email on
       success with the report, send an alert email on failure.

    3. Implement the CheckpointWorkflow: create a 5-step pipeline that
       fails on step 3. Fix the issue and resume from checkpoint.

    4. Build a parallel processing pipeline that processes 20 documents
       through AI concurrently (max 5 at a time). Compare to sequential.

    5. Create a config-driven workflow: define steps in a YAML file,
       load and execute them dynamically. Like a mini Airflow.
    """)
