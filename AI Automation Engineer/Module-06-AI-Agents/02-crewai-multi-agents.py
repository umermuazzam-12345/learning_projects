"""
Module 06 - Lesson 02: Multi-Agent Systems with CrewAI
=======================================================
CrewAI lets you define agents with roles and orchestrate them as a crew.
Think of it as microservices architecture but for AI agents - each agent
has a specific responsibility, and they collaborate to complete tasks.

Prerequisites: pip install crewai crewai-tools openai
"""

# =============================================================================
# 1. CREWAI CONCEPTS - The microservices analogy
# =============================================================================
#
# Express/MERN Analogy:
#   Agent    = A microservice with a specific responsibility
#   Task     = An API endpoint / job that needs to be done
#   Crew     = The orchestrator (like Kubernetes or a message queue)
#   Process  = Sequential (waterfall) or Hierarchical (manager delegates)
#
# CrewAI handles:
#   - Agent communication (like inter-service messaging)
#   - Task delegation and dependency management
#   - Output formatting and validation
# =============================================================================

from crewai import Agent, Task, Crew, Process

# For tools that agents can use
# from crewai_tools import SerperDevTool, WebsiteSearchTool, FileReadTool


# =============================================================================
# 2. DEFINING AGENTS - Each with a role, goal, and backstory
# =============================================================================

def create_research_crew():
    """
    Create a content research and writing crew.
    Real example: automated blog post creation pipeline.
    """

    # Agent 1: Researcher - like a data-fetching microservice
    researcher = Agent(
        role="Senior Research Analyst",
        goal="Find comprehensive, accurate information about the given topic",
        backstory=(
            "You are an expert research analyst with 10 years of experience. "
            "You excel at finding relevant data, statistics, and insights. "
            "You always verify information from multiple sources."
        ),
        verbose=True,
        allow_delegation=False,  # This agent works independently
        # tools=[SerperDevTool()],  # Uncomment with API key for real search
    )

    # Agent 2: Writer - like a content-generation service
    writer = Agent(
        role="Content Writer",
        goal="Write engaging, well-structured content based on research",
        backstory=(
            "You are a skilled technical writer who can explain complex "
            "topics in simple terms. You write for developer audiences "
            "and use practical examples."
        ),
        verbose=True,
        allow_delegation=False,
    )

    # Agent 3: Editor - like a validation/QA service
    editor = Agent(
        role="Senior Editor",
        goal="Review and improve content for clarity, accuracy, and engagement",
        backstory=(
            "You are a meticulous editor who ensures content is factually "
            "accurate, well-structured, and engaging. You check for "
            "technical accuracy and readability."
        ),
        verbose=True,
        allow_delegation=False,
    )

    return researcher, writer, editor


# =============================================================================
# 3. DEFINING TASKS - What each agent needs to do
# =============================================================================

def create_content_tasks(researcher, writer, editor, topic: str):
    """
    Tasks define what needs to be done and who does it.
    Like defining job queues with specific handlers.
    """

    # Task 1: Research
    research_task = Task(
        description=(
            f"Research the topic: '{topic}'\n"
            "Find key facts, statistics, trends, and expert opinions.\n"
            "Focus on practical applications and real-world examples.\n"
            "Provide at least 5 key findings with sources."
        ),
        expected_output=(
            "A structured research report with:\n"
            "- Executive summary\n"
            "- 5+ key findings with details\n"
            "- Relevant statistics\n"
            "- Practical applications"
        ),
        agent=researcher,
    )

    # Task 2: Write (depends on research)
    writing_task = Task(
        description=(
            "Using the research provided, write a comprehensive blog post.\n"
            "Target audience: software developers with 2+ years experience.\n"
            "Include code examples where relevant.\n"
            "Structure: intro, 3-5 main sections, conclusion.\n"
            "Length: 800-1200 words."
        ),
        expected_output=(
            "A complete blog post in markdown format with:\n"
            "- Compelling title\n"
            "- Introduction with hook\n"
            "- Well-structured sections\n"
            "- Code examples\n"
            "- Conclusion with call to action"
        ),
        agent=writer,
        context=[research_task],  # This task uses output from research_task
    )

    # Task 3: Edit (depends on writing)
    editing_task = Task(
        description=(
            "Review and improve the blog post.\n"
            "Check for:\n"
            "- Technical accuracy\n"
            "- Clear structure and flow\n"
            "- Grammar and readability\n"
            "- Code example correctness\n"
            "Provide the final polished version."
        ),
        expected_output=(
            "The final polished blog post, ready for publication, "
            "with any corrections applied and a brief editor's note "
            "listing changes made."
        ),
        agent=editor,
        context=[writing_task],
    )

    return research_task, writing_task, editing_task


# =============================================================================
# 4. CREW ORCHESTRATION - Sequential Process
# =============================================================================

def run_sequential_crew(topic: str):
    """
    Sequential process: Research -> Write -> Edit
    Like a waterfall pipeline: each step feeds the next.
    """
    researcher, writer, editor = create_research_crew()
    research_task, writing_task, editing_task = create_content_tasks(
        researcher, writer, editor, topic
    )

    # Create the crew
    crew = Crew(
        agents=[researcher, writer, editor],
        tasks=[research_task, writing_task, editing_task],
        process=Process.sequential,  # Tasks run in order
        verbose=True,
    )

    # Run the crew - this kicks off the entire pipeline
    print(f"\nStarting content crew for topic: {topic}")
    print("=" * 50)
    result = crew.kickoff()
    print(f"\n{'='*50}")
    print(f"Final output:\n{result}")
    return result


# =============================================================================
# 5. HIERARCHICAL PROCESS - Manager delegates to workers
# =============================================================================

def run_hierarchical_crew(topic: str):
    """
    Hierarchical: A manager agent decides which agent does what.
    Like a team lead assigning tickets in a sprint.
    """
    researcher, writer, editor = create_research_crew()

    # In hierarchical mode, CrewAI creates a manager agent automatically
    research_task = Task(
        description=f"Research '{topic}' and compile key findings.",
        expected_output="Research report with key findings and data.",
        agent=researcher,
    )

    writing_task = Task(
        description="Write a blog post based on the research findings.",
        expected_output="Complete blog post in markdown.",
        agent=writer,
    )

    crew = Crew(
        agents=[researcher, writer, editor],
        tasks=[research_task, writing_task],
        process=Process.hierarchical,  # Manager delegates
        verbose=True,
        # manager_llm="gpt-4o",  # The manager's brain
    )

    # result = crew.kickoff()
    print("Hierarchical crew configured (uncomment to run with real LLM)")
    return None


# =============================================================================
# 6. PRACTICAL EXAMPLE: Code Review Crew
# =============================================================================

def create_code_review_crew():
    """
    Real-world example: Automated code review pipeline.
    As a MERN dev, you'll appreciate this one.
    """

    security_reviewer = Agent(
        role="Security Analyst",
        goal="Find security vulnerabilities and suggest fixes",
        backstory=(
            "You are a cybersecurity expert specializing in web application "
            "security. You know OWASP Top 10, common Node.js/Python "
            "vulnerabilities, and secure coding practices."
        ),
        verbose=True,
    )

    performance_reviewer = Agent(
        role="Performance Engineer",
        goal="Identify performance bottlenecks and optimization opportunities",
        backstory=(
            "You are a performance optimization expert. You know database "
            "query optimization, caching strategies, async patterns, and "
            "how to make applications scale."
        ),
        verbose=True,
    )

    code_quality_reviewer = Agent(
        role="Senior Developer",
        goal="Review code quality, patterns, and maintainability",
        backstory=(
            "You are a senior full-stack developer with deep knowledge of "
            "clean code principles, design patterns, and best practices "
            "in both Python and JavaScript ecosystems."
        ),
        verbose=True,
    )

    # Sample code to review
    code_to_review = '''
def process_user_data(user_input):
    import sqlite3
    conn = sqlite3.connect("app.db")
    query = f"SELECT * FROM users WHERE name = '{user_input}'"  # SQL injection!
    result = conn.execute(query)
    data = result.fetchall()
    conn.close()
    return data

def get_all_items():
    items = []
    for i in range(10000):
        items.append(fetch_from_api(f"/items/{i}"))  # N+1 problem
    return items
    '''

    security_task = Task(
        description=f"Review this code for security issues:\n```python\n{code_to_review}\n```",
        expected_output="List of security vulnerabilities with severity and fixes.",
        agent=security_reviewer,
    )

    performance_task = Task(
        description=f"Review this code for performance issues:\n```python\n{code_to_review}\n```",
        expected_output="List of performance issues with optimization suggestions.",
        agent=performance_reviewer,
    )

    quality_task = Task(
        description=(
            "Compile the security and performance reviews into a unified "
            "code review report with prioritized action items."
        ),
        expected_output="Unified code review report with prioritized fixes.",
        agent=code_quality_reviewer,
        context=[security_task, performance_task],
    )

    crew = Crew(
        agents=[security_reviewer, performance_reviewer, code_quality_reviewer],
        tasks=[security_task, performance_task, quality_task],
        process=Process.sequential,
        verbose=True,
    )

    return crew


# =============================================================================
# 7. PRACTICAL EXAMPLE: Data Pipeline Crew
# =============================================================================

def create_data_pipeline_crew(data_source: str):
    """
    Multi-agent data processing: Extract -> Transform -> Analyze -> Report.
    Like ETL but with AI agents making smart decisions.
    """

    extractor = Agent(
        role="Data Extractor",
        goal="Extract and validate raw data from sources",
        backstory="Expert at web scraping, API calls, and data extraction.",
        verbose=True,
    )

    analyst = Agent(
        role="Data Analyst",
        goal="Analyze data patterns, trends, and anomalies",
        backstory="Statistical analyst who finds actionable insights in data.",
        verbose=True,
    )

    reporter = Agent(
        role="Report Generator",
        goal="Create clear, actionable reports from analysis results",
        backstory="Business analyst who writes reports for technical and non-technical audiences.",
        verbose=True,
    )

    extract_task = Task(
        description=f"Extract data from: {data_source}. Validate and clean the data.",
        expected_output="Clean, validated dataset with summary statistics.",
        agent=extractor,
    )

    analyze_task = Task(
        description="Analyze the extracted data for patterns, trends, and insights.",
        expected_output="Analysis report with key findings and visualizations.",
        agent=analyst,
        context=[extract_task],
    )

    report_task = Task(
        description="Generate a comprehensive report with recommendations.",
        expected_output="Executive report with findings, charts, and action items.",
        agent=reporter,
        context=[analyze_task],
    )

    crew = Crew(
        agents=[extractor, analyst, reporter],
        tasks=[extract_task, analyze_task, report_task],
        process=Process.sequential,
        verbose=True,
    )

    return crew


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("CREWAI MULTI-AGENT SYSTEMS")
    print("=" * 60)

    print("""
    CrewAI requires an LLM API key to run. Set your key:
        export OPENAI_API_KEY="sk-..."

    Then uncomment the crew.kickoff() calls below.

    The examples demonstrate:
    1. Content Creation Crew (Research -> Write -> Edit)
    2. Code Review Crew (Security + Performance + Quality)
    3. Data Pipeline Crew (Extract -> Analyze -> Report)
    """)

    print("\n--- Content Crew (Sequential) ---")
    print("Uncomment to run:")
    print('  run_sequential_crew("AI Agents in Production: Best Practices for 2026")')
    # run_sequential_crew("AI Agents in Production: Best Practices for 2026")

    print("\n--- Code Review Crew ---")
    print("Uncomment to run:")
    print("  crew = create_code_review_crew()")
    print("  result = crew.kickoff()")
    # crew = create_code_review_crew()
    # result = crew.kickoff()

    print("\n--- Data Pipeline Crew ---")
    print("Uncomment to run:")
    print('  crew = create_data_pipeline_crew("https://api.example.com/sales")')
    # crew = create_data_pipeline_crew("https://api.example.com/sales")
    # result = crew.kickoff()

    # =========================================================================
    # PRACTICE EXERCISES
    # =========================================================================
    print("\n" + "=" * 60)
    print("PRACTICE EXERCISES")
    print("=" * 60)
    print("""
    1. Build a "Full Stack Dev" crew: frontend agent, backend agent,
       DevOps agent. Give them a feature spec and let them design
       the implementation plan together.

    2. Create a customer support crew: classifier agent (routes
       tickets), resolver agent (answers questions), escalation
       agent (handles complex issues).

    3. Build a hiring crew: resume screener, technical assessor,
       culture fit evaluator. Feed it resume text and get a report.

    4. Add real tools to your crew: web search (SerperDevTool),
       file reading (FileReadTool), code execution. Watch agents
       actually browse the web and read files.

    5. Compare sequential vs hierarchical process for the same task.
       Measure quality of output and token usage for each approach.
    """)
