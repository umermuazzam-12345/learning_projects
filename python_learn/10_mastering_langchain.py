# ============================================
# MASTERING LANGCHAIN — Deep Dive
# ============================================

# Chapter 09 gave you the overview. This chapter makes you DANGEROUS.
# We go deep into LCEL, advanced RAG, LangGraph agents, structured
# output, streaming, callbacks, and real-world patterns.

# Run: python 10_mastering_langchain.py
# Install: pip install langchain langchain-openai langchain-community langgraph chromadb

# Prerequisites: Chapter 09 (GenAI Ecosystem)


# ================================================
# PART 1: LCEL — LangChain Expression Language
# ================================================

# LCEL is LangChain's pipe syntax for composing chains.
# Think of it like RxJS pipes or Express middleware — but for LLM workflows.
# Everything in LCEL is a "Runnable" — an object with .invoke(), .stream(), .batch()

# ---- The Runnable Interface ----
"""
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

llm = ChatOpenAI(model="gpt-4o", temperature=0)

# Every Runnable has these methods:
# .invoke(input)        → single call (like await fetch())
# .stream(input)        → yields chunks (like EventSource/SSE)
# .batch([inputs])      → parallel calls (like Promise.all())
# .ainvoke(input)       → async version (like fetch() without await)
# .astream(input)       → async streaming

prompt = ChatPromptTemplate.from_template("Explain {concept} in one sentence.")
chain = prompt | llm | StrOutputParser()

# invoke — single call
result = chain.invoke({"concept": "recursion"})
print(result)

# batch — process multiple inputs in parallel (like Promise.all)
results = chain.batch([
    {"concept": "recursion"},
    {"concept": "closures"},
    {"concept": "generators"}
])
for r in results:
    print(r)

# stream — get tokens as they arrive
for chunk in chain.stream({"concept": "async/await"}):
    print(chunk, end="", flush=True)
print()
"""


# ---- RunnableLambda — Custom Functions in Chains ----
"""
from langchain_core.runnables import RunnableLambda

# Wrap any function to make it a Runnable (like Express middleware)
def word_count(text: str) -> dict:
    return {"text": text, "word_count": len(text.split())}

def shout(data: dict) -> str:
    return f"{data['text'].upper()} ({data['word_count']} words)"

# Chain: prompt → llm → parse → count words → shout
chain = (
    ChatPromptTemplate.from_template("Write a one-liner about {topic}")
    | llm
    | StrOutputParser()
    | RunnableLambda(word_count)
    | RunnableLambda(shout)
)

print(chain.invoke({"topic": "Python"}))
# "PYTHON IS A VERSATILE LANGUAGE! (6 words)"
"""


# ---- RunnablePassthrough & RunnableParallel ----
"""
from langchain_core.runnables import RunnablePassthrough, RunnableParallel

# RunnablePassthrough — forwards input unchanged (like identity middleware)
# RunnableParallel  — runs multiple chains at once (like Promise.all)

# Example: Generate a joke AND a fact about the same topic simultaneously
joke_chain = (
    ChatPromptTemplate.from_template("Tell a short joke about {topic}")
    | llm | StrOutputParser()
)

fact_chain = (
    ChatPromptTemplate.from_template("Tell one fun fact about {topic}")
    | llm | StrOutputParser()
)

# Run both in parallel — input goes to both chains
parallel_chain = RunnableParallel(
    joke=joke_chain,
    fact=fact_chain,
    original_topic=RunnablePassthrough()  # Pass input through unchanged
)

result = parallel_chain.invoke({"topic": "JavaScript"})
print(result["joke"])
print(result["fact"])
print(result["original_topic"])  # {"topic": "JavaScript"}
"""


# ---- RunnableBranch — Conditional Routing ----
"""
from langchain_core.runnables import RunnableBranch

# Route to different chains based on input (like Express router)
classify_chain = (
    ChatPromptTemplate.from_template(
        "Classify this as 'technical' or 'casual': {input}"
    )
    | llm | StrOutputParser()
)

technical_chain = (
    ChatPromptTemplate.from_template(
        "Give a detailed technical answer to: {input}"
    )
    | llm | StrOutputParser()
)

casual_chain = (
    ChatPromptTemplate.from_template(
        "Give a friendly casual answer to: {input}"
    )
    | llm | StrOutputParser()
)

# Branch based on classification
branch = RunnableBranch(
    (lambda x: "technical" in x["classification"].lower(), technical_chain),
    casual_chain  # Default fallback
)

# Full chain: classify → route → answer
full_chain = (
    RunnableParallel(
        classification=classify_chain,
        input=lambda x: x["input"]
    )
    | branch
)

print(full_chain.invoke({"input": "How does garbage collection work?"}))
"""


# ---- Binding & Configuring Runnables ----
"""
# .bind() — attach fixed kwargs (like .bind() in JS or partial application)
llm_with_stop = llm.bind(stop=["\n"])  # Stop generating at newline
llm_json = llm.bind(response_format={"type": "json_object"})  # Force JSON

# .with_config() — set runtime config (metadata, tags for tracing)
chain = prompt | llm.with_config(tags=["production"], metadata={"version": "2"})

# .with_retry() — auto-retry on failure (like axios-retry)
reliable_llm = llm.with_retry(stop_after_attempt=3)

# .with_fallbacks() — fallback to another model if one fails
from langchain_openai import ChatOpenAI
primary = ChatOpenAI(model="gpt-4o")
backup = ChatOpenAI(model="gpt-4o-mini")
resilient_llm = primary.with_fallbacks([backup])
"""


# ================================================
# PART 2: STRUCTURED OUTPUT — From Text to Data
# ================================================

# LLMs return text. You need structured data. Here's how.

# ---- Method 1: Pydantic + .with_structured_output() (Best Way) ----
"""
from pydantic import BaseModel, Field
from typing import List, Optional

# Define your schema (like a TypeScript interface or Zod schema)
class CodeReview(BaseModel):
    file_name: str = Field(description="Name of the file reviewed")
    issues: List[str] = Field(description="List of issues found")
    score: int = Field(description="Quality score 1-10")
    suggestion: Optional[str] = Field(default=None, description="Top suggestion")

# .with_structured_output() forces the LLM to return your Pydantic model
structured_llm = llm.with_structured_output(CodeReview)

result = structured_llm.invoke("Review this code: def add(a,b): return a+b")
print(result.file_name)    # str
print(result.issues)       # List[str]
print(result.score)        # int
print(type(result))        # <class 'CodeReview'>

# This works because LangChain uses function calling / tool use under the hood
# The LLM is forced to output valid JSON matching your schema
"""

# ---- Method 2: JsonOutputParser ----
"""
from langchain_core.output_parsers import JsonOutputParser

class Movie(BaseModel):
    title: str
    year: int
    genre: str

parser = JsonOutputParser(pydantic_object=Movie)

chain = (
    ChatPromptTemplate.from_template(
        "Return info about the movie {name}. {format_instructions}"
    ).partial(format_instructions=parser.get_format_instructions())
    | llm
    | parser
)

movie = chain.invoke({"name": "The Matrix"})
print(movie)  # {'title': 'The Matrix', 'year': 1999, 'genre': 'Sci-Fi'}
"""

# ---- Method 3: Enum / Literal for Classification ----
"""
from typing import Literal

class Sentiment(BaseModel):
    sentiment: Literal["positive", "negative", "neutral"]
    confidence: float = Field(ge=0, le=1)

classifier = llm.with_structured_output(Sentiment)
result = classifier.invoke("I absolutely love this product!")
print(result.sentiment)    # "positive"
print(result.confidence)   # 0.95
"""


# ================================================
# PART 3: ADVANCED RAG PATTERNS
# ================================================

# Chapter 09 covered basic RAG. Here's the production-grade stuff.

# ---- Multi-Query Retrieval ----
# Problem: User's question might not match stored chunks well
# Solution: Generate multiple query variations, retrieve for each
"""
from langchain.retrievers.multi_query import MultiQueryRetriever

# This generates 3 different phrasings of the user's question
# then retrieves for all of them — better recall
retriever = MultiQueryRetriever.from_llm(
    retriever=vectorstore.as_retriever(),
    llm=llm
)

# User asks: "How do I handle errors?"
# LLM generates:
#   1. "What are error handling patterns?"
#   2. "How to use try/except in Python?"
#   3. "Best practices for exception management?"
# Retrieves docs for ALL three — catches more relevant chunks
docs = retriever.invoke("How do I handle errors?")
"""

# ---- Contextual Compression ----
# Problem: Retrieved chunks contain irrelevant text
# Solution: Compress/filter chunks to only the relevant parts
"""
from langchain.retrievers.document_compressors import LLMChainExtractor
from langchain.retrievers import ContextualCompressionRetriever

# The LLM reads each chunk and extracts ONLY the relevant parts
compressor = LLMChainExtractor.from_llm(llm)
compressed_retriever = ContextualCompressionRetriever(
    base_compressor=compressor,
    base_retriever=vectorstore.as_retriever()
)

# Chunks come back trimmed to just the useful sentences
docs = compressed_retriever.invoke("What is dependency injection?")
"""

# ---- Self-Query Retrieval ----
# Problem: "Find articles about Python written after 2023"
# Solution: LLM extracts the filter conditions automatically
"""
from langchain.retrievers.self_query.base import SelfQueryRetriever
from langchain.chains.query_constructor.schema import AttributeInfo

metadata_fields = [
    AttributeInfo(name="author", description="Author of the document", type="string"),
    AttributeInfo(name="year", description="Year published", type="integer"),
    AttributeInfo(name="topic", description="Main topic", type="string"),
]

self_query_retriever = SelfQueryRetriever.from_llm(
    llm=llm,
    vectorstore=vectorstore,
    document_contents="Technical articles about programming",
    metadata_field_info=metadata_fields
)

# LLM parses: query="Python", filter=year > 2023
docs = self_query_retriever.invoke("Find articles about Python written after 2023")
"""

# ---- Parent Document Retrieval ----
# Problem: Small chunks = good matching but missing context
# Solution: Match on small chunks, return the full parent document
"""
from langchain.retrievers import ParentDocumentRetriever
from langchain.storage import InMemoryStore
from langchain.text_splitter import RecursiveCharacterTextSplitter

# Small chunks for matching, big chunks for context
child_splitter = RecursiveCharacterTextSplitter(chunk_size=200)
parent_splitter = RecursiveCharacterTextSplitter(chunk_size=1000)

store = InMemoryStore()  # Stores parent docs

parent_retriever = ParentDocumentRetriever(
    vectorstore=vectorstore,
    docstore=store,
    child_splitter=child_splitter,
    parent_splitter=parent_splitter,
)

# Adds docs — splits into small AND big chunks
parent_retriever.add_documents(documents)

# Searches small chunks, returns big parent chunks
docs = parent_retriever.invoke("What is polymorphism?")
"""

# ---- Hybrid Search (Vector + Keyword) ----
# Problem: Vector search misses exact keyword matches
# Solution: Combine vector similarity with BM25 keyword search
"""
from langchain.retrievers import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever

# BM25 = traditional keyword matching (like Elasticsearch)
bm25_retriever = BM25Retriever.from_documents(documents)
bm25_retriever.k = 3

# Vector retriever
vector_retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

# Combine both — uses Reciprocal Rank Fusion to merge results
hybrid_retriever = EnsembleRetriever(
    retrievers=[bm25_retriever, vector_retriever],
    weights=[0.4, 0.6]  # 40% keyword, 60% semantic
)

docs = hybrid_retriever.invoke("Python asyncio event loop")
"""


# ================================================
# PART 4: TOOL CALLING — LLMs That Take Actions
# ================================================

# Modern LLMs natively support "tool calling" (function calling).
# The LLM doesn't run code — it tells YOU which function to call and with what args.
# Think of it like: LLM is the router, your functions are the handlers.

# ---- Defining Tools with @tool ----
"""
from langchain_core.tools import tool

@tool
def get_stock_price(ticker: str) -> str:
    '''Get the current stock price for a ticker symbol.'''
    # In production, call a real API
    prices = {"AAPL": 175.50, "GOOGL": 140.25, "MSFT": 380.00}
    price = prices.get(ticker.upper(), None)
    if price:
        return f"${price}"
    return f"Ticker {ticker} not found"

@tool
def search_database(query: str, limit: int = 5) -> str:
    '''Search the internal database for documents matching the query.'''
    return f"Found {limit} results for '{query}'"

# Check tool schema (this is what the LLM sees)
print(get_stock_price.name)        # "get_stock_price"
print(get_stock_price.description) # "Get the current stock price..."
print(get_stock_price.args_schema.schema())  # JSON Schema of params
"""

# ---- Binding Tools to LLMs ----
"""
# Give the LLM access to tools (like registering routes)
llm_with_tools = llm.bind_tools([get_stock_price, search_database])

# The LLM decides whether to call a tool
response = llm_with_tools.invoke("What's Apple's stock price?")

# Check if the LLM wants to call a tool
print(response.tool_calls)
# [{'name': 'get_stock_price', 'args': {'ticker': 'AAPL'}, 'id': 'call_abc123'}]

# The LLM doesn't execute the tool — YOU do!
# It's like the LLM is the client sending a request, you're the server
"""

# ---- Tool Calling Loop (Manual) ----
"""
from langchain_core.messages import HumanMessage, ToolMessage

messages = [HumanMessage("What's Apple's stock price?")]
response = llm_with_tools.invoke(messages)
messages.append(response)

# If the LLM wants to use tools, execute them
if response.tool_calls:
    for call in response.tool_calls:
        # Dispatch to the right function (like a switch/case)
        tool_map = {
            "get_stock_price": get_stock_price,
            "search_database": search_database,
        }
        tool_fn = tool_map[call["name"]]
        result = tool_fn.invoke(call["args"])

        # Send the result back to the LLM
        messages.append(ToolMessage(
            content=str(result),
            tool_call_id=call["id"]
        ))

    # LLM generates final answer using the tool results
    final = llm_with_tools.invoke(messages)
    print(final.content)  # "Apple's stock price is $175.50"
"""

# ---- Pydantic Tools (Structured Input) ----
"""
from pydantic import BaseModel, Field

class SendEmail(BaseModel):
    '''Send an email to a recipient.'''
    to: str = Field(description="Recipient email address")
    subject: str = Field(description="Email subject line")
    body: str = Field(description="Email body content")

class CreateTask(BaseModel):
    '''Create a new task in the project tracker.'''
    title: str
    priority: str = Field(description="low, medium, or high")
    assignee: str = Field(description="Username to assign to")

# Pydantic models work as tools too
llm_with_tools = llm.bind_tools([SendEmail, CreateTask])
response = llm_with_tools.invoke("Email john@example.com about the meeting tomorrow")
print(response.tool_calls)
# [{'name': 'SendEmail', 'args': {'to': 'john@example.com', 'subject': '...', 'body': '...'}}]
"""


# ================================================
# PART 5: LANGGRAPH — Stateful AI Agents
# ================================================

# LangGraph = state machines for LLM workflows
# Think of it like React useReducer + a graph of steps
# LangChain chains are linear pipelines. LangGraph adds loops and decisions.

# ---- Why LangGraph Over Chains? ----
# Chains:  input → step1 → step2 → step3 → output  (linear, no loops)
# Graph:   input → step1 → decision → step2 ──→ output
#                              ↓       ↑
#                           step3 ─────┘        (loops, branches!)

# ---- Basic LangGraph Agent ----
"""
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage
import operator

# Step 1: Define state (like React useState / useReducer)
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], operator.add]  # append-only list

# Step 2: Define nodes (like route handlers)
def call_model(state: AgentState):
    '''Node that calls the LLM'''
    response = llm_with_tools.invoke(state["messages"])
    return {"messages": [response]}

def should_continue(state: AgentState):
    '''Edge that decides: tool call or done?'''
    last_message = state["messages"][-1]
    if last_message.tool_calls:
        return "tools"      # Go to tool node
    return END              # We're done

# Step 3: Build the graph
graph = StateGraph(AgentState)

# Add nodes
graph.add_node("agent", call_model)
graph.add_node("tools", ToolNode([get_stock_price, search_database]))

# Add edges (the wiring)
graph.add_edge(START, "agent")                          # Start → agent
graph.add_conditional_edges("agent", should_continue)    # agent → tools OR end
graph.add_edge("tools", "agent")                         # tools → back to agent (LOOP!)

# Compile (like app.listen() — makes it runnable)
app = graph.compile()

# Run it!
result = app.invoke({
    "messages": [HumanMessage("What's Apple's stock price and search for 'Q4 earnings'?")]
})

# The agent will:
# 1. Call LLM → decides to use both tools
# 2. Execute get_stock_price("AAPL") and search_database("Q4 earnings")
# 3. Send results back to LLM
# 4. LLM generates final answer
for msg in result["messages"]:
    print(f"{msg.type}: {msg.content[:100]}")
"""

# ---- LangGraph with Checkpointing (Persistence) ----
"""
from langgraph.checkpoint.memory import MemorySaver

# Add memory — the graph remembers state across invocations (like sessions)
memory = MemorySaver()
app = graph.compile(checkpointer=memory)

# Thread 1 — first conversation
config = {"configurable": {"thread_id": "user_42"}}
result1 = app.invoke(
    {"messages": [HumanMessage("My name is Pera")]},
    config=config
)

# Thread 1 — continues the conversation (remembers context!)
result2 = app.invoke(
    {"messages": [HumanMessage("What's my name?")]},
    config=config
)
# "Your name is Pera!"

# Thread 2 — completely separate conversation
config2 = {"configurable": {"thread_id": "user_99"}}
result3 = app.invoke(
    {"messages": [HumanMessage("What's my name?")]},
    config=config2
)
# "I don't know your name"
"""

# ---- Human-in-the-Loop ----
"""
from langgraph.graph import StateGraph, START, END

# Sometimes the agent should PAUSE and ask a human
# Like a confirmation dialog before sending an email

graph = StateGraph(AgentState)
graph.add_node("agent", call_model)
graph.add_node("tools", ToolNode(tools))

# interrupt_before pauses the graph BEFORE running tools
app = graph.compile(
    checkpointer=memory,
    interrupt_before=["tools"]  # Pause before executing any tool
)

# Run — it will stop before calling tools
result = app.invoke(
    {"messages": [HumanMessage("Send an email to the CEO")]},
    config={"configurable": {"thread_id": "review_1"}}
)

# At this point, the graph is PAUSED
# You can inspect what tool the agent wants to call:
print(result["messages"][-1].tool_calls)  # Show the pending tool call

# Human approves → resume execution
result = app.invoke(None, config={"configurable": {"thread_id": "review_1"}})
# Now it executes the tool and continues
"""

# ---- Multi-Agent with LangGraph ----
"""
# Multiple specialized agents working together
# Like microservices — each agent handles one domain

def researcher(state: AgentState):
    '''Researches the topic'''
    research_llm = llm.bind_tools([search_database])
    response = research_llm.invoke([
        SystemMessage("You are a researcher. Find relevant information."),
        *state["messages"]
    ])
    return {"messages": [response]}

def writer(state: AgentState):
    '''Writes content based on research'''
    response = llm.invoke([
        SystemMessage("You are a writer. Use the research to write a clear answer."),
        *state["messages"]
    ])
    return {"messages": [response]}

def reviewer(state: AgentState):
    '''Reviews and improves the writing'''
    response = llm.invoke([
        SystemMessage("You are an editor. Improve clarity and fix errors."),
        *state["messages"]
    ])
    return {"messages": [response]}

# Wire them together
graph = StateGraph(AgentState)
graph.add_node("researcher", researcher)
graph.add_node("writer", writer)
graph.add_node("reviewer", reviewer)

graph.add_edge(START, "researcher")
graph.add_edge("researcher", "writer")
graph.add_edge("writer", "reviewer")
graph.add_edge("reviewer", END)

pipeline = graph.compile()
"""


# ================================================
# PART 6: STREAMING — Real-Time AI Responses
# ================================================

# Users expect ChatGPT-like streaming. Here's how.

# ---- Token-by-Token Streaming ----
"""
chain = (
    ChatPromptTemplate.from_template("Write a paragraph about {topic}")
    | llm
    | StrOutputParser()
)

# .stream() yields tokens as they're generated
for chunk in chain.stream({"topic": "Python generators"}):
    print(chunk, end="", flush=True)
print()
"""

# ---- Streaming Events (for complex chains) ----
"""
# .astream_events() gives you events from EVERY step in the chain
# Like Express middleware logging — see what's happening at each stage

async for event in chain.astream_events(
    {"topic": "Python"},
    version="v2"
):
    kind = event["event"]
    if kind == "on_chat_model_stream":
        # Token from LLM
        print(event["data"]["chunk"].content, end="")
    elif kind == "on_chain_start":
        print(f"\n--- Chain started: {event['name']} ---")
    elif kind == "on_tool_end":
        print(f"\n--- Tool result: {event['data']} ---")
"""

# ---- Streaming with FastAPI (Production Pattern) ----
"""
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
# pip install fastapi uvicorn

app = FastAPI()

async def generate_stream(question: str):
    async for chunk in chain.astream({"topic": question}):
        yield f"data: {chunk}\n\n"  # SSE format (same as Node.js!)

@app.get("/stream")
async def stream_endpoint(q: str = "Python"):
    return StreamingResponse(
        generate_stream(q),
        media_type="text/event-stream"
    )

# Run: uvicorn app:app --reload
# Client: EventSource("/stream?q=Python")  ← same JS you already know!
"""


# ================================================
# PART 7: CALLBACKS — Monitoring & Debugging
# ================================================

# Callbacks hook into chain execution — like Express middleware for logging

"""
from langchain_core.callbacks import BaseCallbackHandler

class LoggingHandler(BaseCallbackHandler):
    '''Custom callback — logs every step (like morgan in Express)'''

    def on_llm_start(self, serialized, prompts, **kwargs):
        print(f"[LLM] Starting with {len(prompts)} prompts")

    def on_llm_end(self, response, **kwargs):
        tokens = response.llm_output.get("token_usage", {})
        print(f"[LLM] Done. Tokens: {tokens}")

    def on_tool_start(self, serialized, input_str, **kwargs):
        print(f"[TOOL] Calling: {serialized['name']} with {input_str}")

    def on_tool_end(self, output, **kwargs):
        print(f"[TOOL] Result: {output[:100]}")

    def on_chain_error(self, error, **kwargs):
        print(f"[ERROR] {error}")

# Attach to any chain
chain.invoke(
    {"topic": "Python"},
    config={"callbacks": [LoggingHandler()]}
)
"""

# ---- Token Counting Callback ----
"""
from langchain_community.callbacks import get_openai_callback

with get_openai_callback() as cb:
    result1 = chain.invoke({"topic": "Python"})
    result2 = chain.invoke({"topic": "JavaScript"})

print(f"Total tokens: {cb.total_tokens}")
print(f"Prompt tokens: {cb.prompt_tokens}")
print(f"Completion tokens: {cb.completion_tokens}")
print(f"Total cost: ${cb.total_cost:.4f}")
# Great for tracking API spend!
"""


# ================================================
# PART 8: REAL-WORLD PATTERNS & RECIPES
# ================================================

# ---- Pattern 1: Chatbot with RAG + Memory + Streaming ----
"""
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnablePassthrough
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.chat_history import InMemoryChatMessageHistory

# Components
retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
sessions = {}

def get_session(session_id):
    if session_id not in sessions:
        sessions[session_id] = InMemoryChatMessageHistory()
    return sessions[session_id]

# RAG prompt with chat history
prompt = ChatPromptTemplate.from_messages([
    ("system", "Answer using the context below. If unsure, say so.\n\nContext: {context}"),
    MessagesPlaceholder("history"),
    ("human", "{input}")
])

# Build chain
chain = (
    RunnablePassthrough.assign(
        context=lambda x: retriever.invoke(x["input"])
    )
    | prompt
    | llm
    | StrOutputParser()
)

chatbot = RunnableWithMessageHistory(
    chain,
    get_session,
    input_messages_key="input",
    history_messages_key="history"
)

# Use it
config = {"configurable": {"session_id": "user_1"}}
for chunk in chatbot.stream({"input": "What is RAG?"}, config=config):
    print(chunk, end="")
"""

# ---- Pattern 2: Map-Reduce Over Documents ----
"""
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Summarize each document independently, then combine
# Like Array.map() then Array.reduce()

# MAP: Summarize each chunk
map_prompt = ChatPromptTemplate.from_template(
    "Summarize this text in 2 sentences:\n\n{text}"
)
map_chain = map_prompt | llm | StrOutputParser()

# REDUCE: Combine all summaries
reduce_prompt = ChatPromptTemplate.from_template(
    "Combine these summaries into one coherent summary:\n\n{summaries}"
)
reduce_chain = reduce_prompt | llm | StrOutputParser()

# Execute
documents = ["Long doc 1...", "Long doc 2...", "Long doc 3..."]
summaries = map_chain.batch([{"text": doc} for doc in documents])
final_summary = reduce_chain.invoke({"summaries": "\n".join(summaries)})
print(final_summary)
"""

# ---- Pattern 3: Retry with Different Prompts ----
"""
from langchain_core.runnables import RunnableLambda

def validate_output(output: str) -> str:
    '''Validate LLM output — retry with stricter prompt if bad'''
    if len(output) < 10:
        raise ValueError("Response too short, retrying...")
    return output

chain_with_retry = (
    ChatPromptTemplate.from_template("Answer concisely: {question}")
    | llm
    | StrOutputParser()
    | RunnableLambda(validate_output)
).with_retry(stop_after_attempt=3)
"""

# ---- Pattern 4: Dynamic Tool Selection ----
"""
# Give different tools based on user role / context
# Like role-based middleware in Express

def get_tools_for_role(role: str):
    base_tools = [search_database]
    if role == "admin":
        base_tools.extend([delete_record, modify_config])
    if role == "analyst":
        base_tools.extend([run_query, export_data])
    return base_tools

# Build agent dynamically
user_role = "admin"
tools = get_tools_for_role(user_role)
agent_llm = llm.bind_tools(tools)
"""


# ================================================
# PART 9: DEBUGGING & BEST PRACTICES
# ================================================

print("""
=== LangChain Debugging Tips ===

1. Enable verbose logging:
   import langchain
   langchain.debug = True        # Prints ALL intermediate steps
   langchain.verbose = True      # Prints key steps only

2. Use LangSmith for production tracing:
   # Set env vars:
   LANGCHAIN_TRACING_V2=true
   LANGCHAIN_API_KEY=ls_...
   # Every chain run gets logged with inputs/outputs/latency

3. Common gotchas:
   - LCEL chains are LAZY — nothing runs until .invoke()
   - .batch() is parallel by default (configurable with max_concurrency)
   - Pydantic v1 vs v2: LangChain uses v2 now (import from pydantic, not langchain_core.pydantic_v1)
   - Always handle tool errors — LLMs can hallucinate tool names
   - Token limits: use tiktoken to count BEFORE sending to LLM
""")


# ================================================
# PART 10: LANGCHAIN vs ALTERNATIVES CHEAT SHEET
# ================================================

print("""
+--------------------+------------------------------------------+-------------------------------------+
| Feature            | LangChain                                | Alternative                         |
+--------------------+------------------------------------------+-------------------------------------+
| RAG                | LangChain + ChromaDB                     | LlamaIndex (simpler for RAG-only)   |
| Agents             | LangGraph (stateful, production-ready)   | CrewAI (multi-agent, simpler API)   |
| Structured Output  | .with_structured_output() + Pydantic     | Instructor library (lighter)        |
| Orchestration      | LCEL chains / LangGraph                  | Raw Python (for simple flows)       |
| Tracing            | LangSmith                                | Phoenix / Weights & Biases          |
| Serving            | LangServe                                | FastAPI + custom code               |
+--------------------+------------------------------------------+-------------------------------------+

When to use LangChain:
  - Building complex multi-step AI workflows
  - Need RAG + agents + memory + streaming together
  - Want a unified API across different LLM providers
  - Production apps that need tracing/monitoring (LangSmith)

When to skip LangChain:
  - Simple single LLM call → use openai/anthropic SDK directly
  - RAG-only app → LlamaIndex might be simpler
  - You want full control → raw Python + API calls
""")


# ================================================
# PART 11: YOUR LEARNING PATH
# ================================================

print("""
--- Your LangChain Mastery Roadmap ---

  Completed:
    01. Python Basics
    02. OOP & Classes
    03. Modules & Imports
    04. File I/O
    05. Async Python
    06. Decorators & Generators
    07. NumPy
    08. Pandas
    09. GenAI Ecosystem (intro)
    10. Mastering LangChain       <-- You are here!

  What to build next:
    1. RAG Chatbot         → ChromaDB + LangChain + Streamlit
    2. AI Agent            → LangGraph + tool calling + persistence
    3. Multi-Agent System  → LangGraph multi-agent pipeline
    4. Production API      → FastAPI + streaming + LangSmith tracing
""")

print("Done! You now have production-level LangChain knowledge.")
