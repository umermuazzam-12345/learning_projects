"""
Module 06 - Lesson 03: Advanced Agent Patterns
================================================
Beyond basic agents: delegation, human-in-the-loop, planning,
self-reflection, error recovery, and evaluation.

These patterns make agents production-ready. Think of this as going
from a basic Express app to a production Node.js service with error
handling, monitoring, circuit breakers, and graceful degradation.

Prerequisites: pip install openai
"""

import json
import time
from datetime import datetime
from typing import Any, Callable, Optional
from dataclasses import dataclass, field
from enum import Enum

# =============================================================================
# 1. AGENT DELEGATION - Agents calling other agents
# =============================================================================

class AgentRole(Enum):
    RESEARCHER = "researcher"
    WRITER = "writer"
    REVIEWER = "reviewer"
    COORDINATOR = "coordinator"


@dataclass
class AgentMessage:
    """Message passed between agents. Like inter-service messages."""
    from_agent: str
    to_agent: str
    content: str
    message_type: str = "request"  # request, response, feedback
    metadata: dict = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())


class DelegatingAgent:
    """
    An agent that can delegate tasks to other agents.
    Like a microservice that calls other services.
    """

    def __init__(self, name: str, role: AgentRole, capabilities: list[str]):
        self.name = name
        self.role = role
        self.capabilities = capabilities
        self.message_log: list[AgentMessage] = []
        self.delegates: dict[str, "DelegatingAgent"] = {}

    def register_delegate(self, agent: "DelegatingAgent"):
        """Register another agent this one can delegate to."""
        self.delegates[agent.name] = agent

    def can_handle(self, task_type: str) -> bool:
        return task_type in self.capabilities

    def delegate(self, task: str, task_type: str) -> str:
        """Find the right agent and delegate the task."""
        # First check if we can handle it ourselves
        if self.can_handle(task_type):
            return self.process(task)

        # Find a delegate who can handle it
        for name, agent in self.delegates.items():
            if agent.can_handle(task_type):
                msg = AgentMessage(
                    from_agent=self.name, to_agent=name,
                    content=task, message_type="request",
                    metadata={"task_type": task_type},
                )
                self.message_log.append(msg)
                print(f"  [{self.name}] Delegating '{task_type}' to [{name}]")

                result = agent.process(task)

                response = AgentMessage(
                    from_agent=name, to_agent=self.name,
                    content=result, message_type="response",
                )
                self.message_log.append(response)
                return result

        return f"No agent available for task type: {task_type}"

    def process(self, task: str) -> str:
        """Process a task. Override in subclasses or replace with LLM call."""
        print(f"  [{self.name}] Processing: {task[:60]}...")
        return f"[{self.name}] Result for: {task[:40]}..."


def delegation_demo():
    """Demonstrate agent delegation pattern."""
    print("\n--- Agent Delegation ---")

    coordinator = DelegatingAgent("Coordinator", AgentRole.COORDINATOR, ["planning", "routing"])
    researcher = DelegatingAgent("Researcher", AgentRole.RESEARCHER, ["research", "data_gathering"])
    writer = DelegatingAgent("Writer", AgentRole.WRITER, ["writing", "summarization"])
    reviewer = DelegatingAgent("Reviewer", AgentRole.REVIEWER, ["review", "quality_check"])

    coordinator.register_delegate(researcher)
    coordinator.register_delegate(writer)
    coordinator.register_delegate(reviewer)

    # Coordinator delegates based on task type
    result1 = coordinator.delegate("Find info about AI agents", "research")
    result2 = coordinator.delegate("Write a blog post about AI", "writing")
    result3 = coordinator.delegate("Review the draft for errors", "review")

    print(f"\nMessage log: {len(coordinator.message_log)} messages exchanged")
    for msg in coordinator.message_log:
        print(f"  {msg.from_agent} -> {msg.to_agent}: {msg.message_type}")


# =============================================================================
# 2. HUMAN-IN-THE-LOOP - Agents that ask for human approval
# =============================================================================

class HumanApproval(Enum):
    APPROVED = "approved"
    REJECTED = "rejected"
    MODIFIED = "modified"


@dataclass
class ApprovalRequest:
    action: str
    description: str
    risk_level: str  # "low", "medium", "high"
    data: Any = None


class HumanInTheLoopAgent:
    """
    Agent that pauses for human approval on high-risk actions.
    Like a GitHub PR approval workflow - some changes need review.
    """

    def __init__(self, name: str, auto_approve_threshold: str = "low"):
        self.name = name
        self.auto_approve_threshold = auto_approve_threshold
        self.approval_log: list[dict] = []
        # Map risk levels to numeric values for comparison
        self._risk_levels = {"low": 1, "medium": 2, "high": 3}

    def needs_approval(self, risk_level: str) -> bool:
        threshold = self._risk_levels.get(self.auto_approve_threshold, 1)
        risk = self._risk_levels.get(risk_level, 3)
        return risk > threshold

    def request_approval(self, request: ApprovalRequest) -> HumanApproval:
        """
        In production, this would:
        - Send a Slack message
        - Create a ticket
        - Send an email
        - Wait for webhook callback
        """
        print(f"\n  [APPROVAL REQUIRED] {request.action}")
        print(f"  Risk: {request.risk_level}")
        print(f"  Description: {request.description}")

        # Simulate human response (in production, wait for real input)
        # response = input("  Approve? (y/n/m): ")
        response = "y"  # Auto-approve for demo
        print(f"  Human response: approved (simulated)")

        approval = HumanApproval.APPROVED
        self.approval_log.append({
            "action": request.action,
            "risk": request.risk_level,
            "decision": approval.value,
            "timestamp": datetime.utcnow().isoformat(),
        })
        return approval

    def execute_action(self, action: str, description: str, risk: str, func: Callable) -> Any:
        """Execute an action, requesting approval if needed."""
        if self.needs_approval(risk):
            approval = self.request_approval(ApprovalRequest(
                action=action, description=description, risk_level=risk,
            ))
            if approval == HumanApproval.REJECTED:
                print(f"  Action rejected: {action}")
                return None
        else:
            print(f"  [AUTO-APPROVED] {action} (risk: {risk})")

        return func()


def human_in_the_loop_demo():
    """Demonstrate human-in-the-loop pattern."""
    print("\n--- Human-in-the-Loop ---")

    agent = HumanInTheLoopAgent("DeployBot", auto_approve_threshold="low")

    # Low risk - auto-approved
    agent.execute_action(
        "Read database", "Read-only query to fetch user stats",
        "low", lambda: print("  -> Executed: database read")
    )

    # Medium risk - needs approval
    agent.execute_action(
        "Send bulk email", "Send newsletter to 10,000 subscribers",
        "medium", lambda: print("  -> Executed: bulk email sent")
    )

    # High risk - definitely needs approval
    agent.execute_action(
        "Delete production data", "Remove all records older than 2 years",
        "high", lambda: print("  -> Executed: data deleted")
    )

    print(f"\nApproval log: {json.dumps(agent.approval_log, indent=2)}")


# =============================================================================
# 3. PLANNING AGENT - Think before you act
# =============================================================================

@dataclass
class Plan:
    goal: str
    steps: list[dict]
    estimated_steps: int
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())


class PlanningAgent:
    """
    Agent that creates a plan before executing.
    Like project planning: break down the task, estimate effort,
    then execute step by step.
    """

    def __init__(self, name: str):
        self.name = name
        self.current_plan: Optional[Plan] = None

    def create_plan(self, goal: str) -> Plan:
        """
        Create an execution plan. In production, the LLM generates this.
        Think of it as the LLM writing its own todo list.
        """
        # In production, call LLM:
        # prompt = f"Create a step-by-step plan to: {goal}"
        # response = llm.complete(prompt)
        # steps = parse_plan(response)

        plan_templates = {
            "research": [
                {"step": 1, "action": "define_scope", "description": "Define research scope and key questions"},
                {"step": 2, "action": "gather_data", "description": "Search for relevant sources and data"},
                {"step": 3, "action": "analyze", "description": "Analyze findings and identify patterns"},
                {"step": 4, "action": "synthesize", "description": "Synthesize results into key takeaways"},
                {"step": 5, "action": "report", "description": "Create structured report"},
            ],
            "default": [
                {"step": 1, "action": "understand", "description": "Understand the task requirements"},
                {"step": 2, "action": "execute", "description": "Execute the main task"},
                {"step": 3, "action": "verify", "description": "Verify the results"},
            ],
        }

        template = "research" if "research" in goal.lower() else "default"
        steps = plan_templates[template]

        self.current_plan = Plan(goal=goal, steps=steps, estimated_steps=len(steps))
        return self.current_plan

    def execute_plan(self, plan: Plan) -> list[dict]:
        """Execute each step in the plan."""
        results = []
        print(f"\nExecuting plan: {plan.goal}")
        print(f"Steps: {plan.estimated_steps}")

        for step_info in plan.steps:
            print(f"\n  Step {step_info['step']}: {step_info['description']}")
            result = {"step": step_info["step"], "action": step_info["action"], "status": "completed"}

            # Can re-plan mid-execution if needed
            if step_info["action"] == "analyze" and not results:
                print("    -> No data to analyze, adjusting plan...")
                result["status"] = "skipped"
                result["reason"] = "No input data"

            results.append(result)
            print(f"    -> Status: {result['status']}")

        return results

    def run(self, goal: str) -> dict:
        """Plan, then execute."""
        plan = self.create_plan(goal)
        print(f"\nPlan created with {plan.estimated_steps} steps:")
        for s in plan.steps:
            print(f"  {s['step']}. [{s['action']}] {s['description']}")

        results = self.execute_plan(plan)
        return {"goal": goal, "plan_steps": plan.estimated_steps, "results": results}


# =============================================================================
# 4. SELF-REFLECTION - Agent that reviews its own output
# =============================================================================

class SelfReflectingAgent:
    """
    Agent that generates output, then critiques and improves it.
    Like TDD: write code, run tests, fix failures, repeat.
    """

    def __init__(self, name: str, max_reflections: int = 3, quality_threshold: float = 0.8):
        self.name = name
        self.max_reflections = max_reflections
        self.quality_threshold = quality_threshold
        self.reflection_history: list[dict] = []

    def generate(self, task: str) -> str:
        """Generate initial output. Replace with real LLM call."""
        return f"Initial draft for: {task}. This covers the main points but could be more detailed."

    def reflect(self, output: str, task: str) -> dict:
        """
        Critique the output. In production, use a different LLM prompt
        or even a different model for evaluation.
        """
        # Mock reflection (replace with LLM call)
        issues = []
        score = 0.6  # Start low to demonstrate improvement

        if len(output) < 100:
            issues.append("Output is too short - needs more detail")
            score -= 0.1
        if "example" not in output.lower():
            issues.append("Missing concrete examples")
            score -= 0.1
        if "conclusion" not in output.lower():
            issues.append("Missing conclusion")
            score -= 0.1

        # Score improves with each reflection (simulating improvement)
        reflection_count = len(self.reflection_history)
        score = min(0.95, score + (reflection_count * 0.15))

        return {"score": round(score, 2), "issues": issues, "suggestion": "Add more detail and examples."}

    def improve(self, output: str, reflection: dict) -> str:
        """Improve output based on reflection feedback."""
        improved = output
        if "examples" in str(reflection["issues"]).lower():
            improved += " For example, consider a real-world automation pipeline."
        if "conclusion" in str(reflection["issues"]).lower():
            improved += " In conclusion, these patterns are essential for production agents."
        if "short" in str(reflection["issues"]).lower():
            improved += " Additionally, this approach scales well and handles edge cases gracefully."
        return improved

    def run(self, task: str) -> dict:
        """Generate, reflect, improve loop."""
        print(f"\n[{self.name}] Task: {task}")

        output = self.generate(task)
        print(f"  Initial output ({len(output)} chars)")

        for i in range(self.max_reflections):
            reflection = self.reflect(output, task)
            self.reflection_history.append({
                "iteration": i + 1, "score": reflection["score"], "issues": reflection["issues"],
            })

            print(f"  Reflection {i+1}: score={reflection['score']}, issues={len(reflection['issues'])}")

            if reflection["score"] >= self.quality_threshold:
                print(f"  Quality threshold met ({reflection['score']} >= {self.quality_threshold})")
                break

            output = self.improve(output, reflection)
            print(f"  Improved output ({len(output)} chars)")

        return {
            "final_output": output,
            "final_score": self.reflection_history[-1]["score"],
            "iterations": len(self.reflection_history),
            "history": self.reflection_history,
        }


# =============================================================================
# 5. ERROR RECOVERY - Graceful degradation
# =============================================================================

class ResilientAgent:
    """
    Agent with circuit breaker pattern and fallback strategies.
    Like a Node.js service with circuit breakers (opossum library).
    """

    def __init__(self, name: str, max_failures: int = 3, reset_timeout: float = 30.0):
        self.name = name
        self.max_failures = max_failures
        self.reset_timeout = reset_timeout
        self.failure_count = 0
        self.circuit_open = False
        self.last_failure_time: Optional[float] = None
        self.fallback_strategies: list[Callable] = []
        self.error_log: list[dict] = []

    def add_fallback(self, strategy: Callable):
        self.fallback_strategies.append(strategy)

    def _check_circuit(self) -> bool:
        if not self.circuit_open:
            return True
        if self.last_failure_time and (time.time() - self.last_failure_time) > self.reset_timeout:
            print(f"  [{self.name}] Circuit reset - trying again")
            self.circuit_open = False
            self.failure_count = 0
            return True
        return False

    def execute(self, func: Callable, *args, **kwargs) -> Any:
        """Execute with circuit breaker and fallback."""

        if not self._check_circuit():
            print(f"  [{self.name}] Circuit OPEN - using fallback")
            return self._use_fallback(*args, **kwargs)

        try:
            result = func(*args, **kwargs)
            self.failure_count = 0  # Reset on success
            return result
        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = time.time()
            self.error_log.append({
                "error": str(e), "count": self.failure_count,
                "timestamp": datetime.utcnow().isoformat(),
            })

            print(f"  [{self.name}] Error ({self.failure_count}/{self.max_failures}): {e}")

            if self.failure_count >= self.max_failures:
                self.circuit_open = True
                print(f"  [{self.name}] Circuit OPENED - too many failures")

            return self._use_fallback(*args, **kwargs)

    def _use_fallback(self, *args, **kwargs) -> Any:
        for i, strategy in enumerate(self.fallback_strategies):
            try:
                print(f"  [{self.name}] Trying fallback strategy {i+1}")
                return strategy(*args, **kwargs)
            except Exception:
                continue
        return {"error": "All strategies failed", "agent": self.name}


def error_recovery_demo():
    """Demonstrate error recovery patterns."""
    print("\n--- Error Recovery ---")

    agent = ResilientAgent("APIAgent", max_failures=2, reset_timeout=5.0)

    call_count = 0

    def flaky_api_call():
        nonlocal call_count
        call_count += 1
        if call_count <= 3:
            raise ConnectionError(f"API timeout (call #{call_count})")
        return {"status": "ok", "data": "real response"}

    def cached_fallback():
        return {"status": "cached", "data": "cached response from 5 min ago"}

    def default_fallback():
        return {"status": "default", "data": "generic default response"}

    agent.add_fallback(cached_fallback)
    agent.add_fallback(default_fallback)

    # First calls will fail and trigger fallbacks
    for i in range(5):
        print(f"\nCall {i+1}:")
        result = agent.execute(flaky_api_call)
        print(f"  Result: {result}")

    print(f"\nError log: {len(agent.error_log)} errors recorded")


# =============================================================================
# 6. AGENT EVALUATION - Measuring agent quality
# =============================================================================

@dataclass
class EvalCase:
    input_text: str
    expected_output: str
    tags: list[str] = field(default_factory=list)


class AgentEvaluator:
    """
    Evaluate agent performance systematically.
    Like unit tests for your agents.
    """

    def __init__(self):
        self.test_cases: list[EvalCase] = []
        self.results: list[dict] = []

    def add_case(self, input_text: str, expected: str, tags: list[str] = None):
        self.test_cases.append(EvalCase(input_text, expected, tags or []))

    def evaluate(self, agent_func: Callable[[str], str]) -> dict:
        """Run all test cases and compute metrics."""
        self.results = []

        for case in self.test_cases:
            start = time.time()
            actual = agent_func(case.input_text)
            duration = time.time() - start

            # Simple similarity check (in production, use LLM-as-judge)
            expected_words = set(case.expected_output.lower().split())
            actual_words = set(actual.lower().split())
            overlap = len(expected_words & actual_words)
            precision = overlap / len(actual_words) if actual_words else 0
            recall = overlap / len(expected_words) if expected_words else 0
            f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0

            self.results.append({
                "input": case.input_text[:50],
                "expected": case.expected_output[:50],
                "actual": actual[:50],
                "f1_score": round(f1, 3),
                "duration_ms": round(duration * 1000, 1),
                "tags": case.tags,
            })

        # Compute aggregate metrics
        scores = [r["f1_score"] for r in self.results]
        durations = [r["duration_ms"] for r in self.results]
        pass_count = sum(1 for s in scores if s > 0.5)

        summary = {
            "total_cases": len(self.results),
            "pass_rate": f"{pass_count}/{len(self.results)}",
            "avg_f1": round(sum(scores) / len(scores), 3) if scores else 0,
            "avg_duration_ms": round(sum(durations) / len(durations), 1) if durations else 0,
            "min_f1": round(min(scores), 3) if scores else 0,
            "max_f1": round(max(scores), 3) if scores else 0,
        }
        return summary

    def print_report(self, summary: dict):
        print("\nEvaluation Report:")
        print(f"  Cases: {summary['total_cases']}")
        print(f"  Pass rate: {summary['pass_rate']}")
        print(f"  Avg F1: {summary['avg_f1']}")
        print(f"  Avg latency: {summary['avg_duration_ms']}ms")
        print(f"  F1 range: {summary['min_f1']} - {summary['max_f1']}")


def evaluation_demo():
    """Demonstrate agent evaluation."""
    print("\n--- Agent Evaluation ---")

    evaluator = AgentEvaluator()
    evaluator.add_case(
        "What is Python?",
        "Python is a programming language used for automation and AI",
        ["basic"],
    )
    evaluator.add_case(
        "Explain web scraping",
        "Web scraping is extracting data from websites using tools like BeautifulSoup",
        ["technical"],
    )
    evaluator.add_case(
        "What are AI agents?",
        "AI agents are autonomous systems that use LLMs to make decisions and take actions",
        ["ai"],
    )

    # Mock agent function
    def simple_agent(query: str) -> str:
        responses = {
            "python": "Python is a versatile programming language popular for AI and automation tasks",
            "scraping": "Web scraping means extracting data from websites programmatically",
            "agents": "AI agents are systems that use language models to autonomously take actions",
        }
        for key, response in responses.items():
            if key in query.lower():
                return response
        return "I don't have information about that topic."

    summary = evaluator.evaluate(simple_agent)
    evaluator.print_report(summary)


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("ADVANCED AGENT PATTERNS")
    print("=" * 60)

    delegation_demo()
    human_in_the_loop_demo()

    print("\n--- Planning Agent ---")
    planner = PlanningAgent("Planner")
    result = planner.run("Research best practices for AI agent deployment")
    print(f"\nPlan result: {result['plan_steps']} steps, {len(result['results'])} executed")

    print("\n--- Self-Reflection ---")
    reflector = SelfReflectingAgent("Reflector", max_reflections=3, quality_threshold=0.8)
    result = reflector.run("Write about the benefits of AI automation")
    print(f"\nFinal score: {result['final_score']} after {result['iterations']} iterations")

    error_recovery_demo()
    evaluation_demo()

    # =========================================================================
    # PRACTICE EXERCISES
    # =========================================================================
    print("\n" + "=" * 60)
    print("PRACTICE EXERCISES")
    print("=" * 60)
    print("""
    1. Build a delegation system where a coordinator agent routes
       customer support queries to specialist agents (billing,
       technical, general). Test with 10 different query types.

    2. Implement a real human-in-the-loop system using Slack webhooks
       or email. Agent pauses, sends notification, waits for response.

    3. Create a planning agent that writes Python code: first it
       plans the functions needed, then implements each one, then
       writes tests. Use self-reflection to improve code quality.

    4. Build an error recovery system for a web scraping agent:
       handle rate limits, CAPTCHAs, and site structure changes.
       Implement 3 fallback strategies for each failure mode.

    5. Create an evaluation suite for your agents from Lessons 01-02.
       Define 20+ test cases, run evaluations, generate a report.
       Track scores over time as you improve your agents.
    """)
