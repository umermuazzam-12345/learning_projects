# ============================================
# GENERATIVE AI & LLM ECOSYSTEM IN PYTHON
# ============================================
# Using GROQ (free tier) — runs Llama, Mixtral, Gemma models
#
# Setup:
#   pip install langchain langchain-groq langchain-community python-dotenv chromadb
#
# Run:  python 09_genai_ecosystem.py
#
# HOW TO USE: Each exercise is wrapped in triple quotes (""").
# Uncomment ONE exercise at a time, run, then re-comment it.
# This avoids hitting Groq's free tier rate limits.


# import os
import json

from dotenv import load_dotenv
load_dotenv()  # Reads GROQ_API_KEY from .env

# # Verify key is loaded
# if not os.getenv("GROQ_API_KEY"):
#     print("ERROR: GROQ_API_KEY not found in .env file!")
#     exit()
# print("GROQ_API_KEY loaded successfully!\n")


# ================================================
# PART 1: CALLING GROQ API DIRECTLY
# ================================================

# Groq is OpenAI-compatible — same API format, just a different base URL
# Think of it like: same Express routes, different server

# ---- Exercise 1: Your First LLM Call ----
# """
# from groq import Groq

# client = Groq()  # Reads GROQ_API_KEY from env automatically

# response = client.chat.completions.create(
#     model="llama-3.3-70b-versatile",   # Free model on Groq!
#     messages=[
#         {"role": "system", "content": "You are a helpful assistant."},
#         {"role": "user", "content": "What is Python? Answer in 2 sentences."}
#     ],
#     temperature=0.7,   # Creativity (0 = deterministic, 1 = creative)
#     max_tokens=200
# )

# print(json.dumps(response.model_dump(), indent=2))
# print(response.choices[0].message.content)
# print(f"\\nTokens used: {response.usage.total_tokens}")
# print(f"Model: {response.model}")
# """

# ---- Exercise 2: Streaming (real-time token output, like ChatGPT) ----
 
# from groq import Groq

# client = Groq()

# stream = client.chat.completions.create(
#     model="llama-3.3-70b-versatile",
#     messages=[{"role": "user", "content": "Write a short poem about coding"}],
#     stream=True  # Returns chunks like SSE (Server-Sent Events)
# )

# print("Streaming response:")
# for chunk in stream:
#     content = chunk.choices[0].delta.content
#     if content:
#         print(content, end="", flush=True,)  # Print token by token!
# print()
 

# ---- Exercise 3: Multi-turn Conversation ----

# from groq import Groq

# client = Groq()

# # Conversation history — like chat sessions in Express
# messages = [
#     {"role": "system", "content": "You are a Python tutor. Keep answers short."},
# ]

# questions = [
#     "What is a list in Python?",
#     "How is it different from a tuple?",
#     "Give me a one-line example of each"
# ]

# for question in questions:
#     messages.append({"role": "user", "content": question})

#     response = client.chat.completions.create(
#         model="llama-3.3-70b-versatile",
#         messages=messages,
#         max_tokens=200
#     )

#     answer = response.choices[0].message.content
#     messages.append({"role": "assistant", "content": answer})

#     print(f"Q: {question}")
#     print(f"A: {answer}\\n")



# ================================================
# PART 2: LANGCHAIN + GROQ — The Express.js of GenAI
# ================================================

# LangChain wraps LLM providers into a uniform interface
# Switching from OpenAI to Groq = changing ONE line

# ---- Exercise 4: Basic LangChain with Groq ----

# from langchain_groq import ChatGroq
# from langchain_core.messages import HumanMessage, SystemMessage

# # Create LLM instance (like creating an API client)
# llm = ChatGroq(
#     model="llama-3.3-70b-versatile",
#     temperature=0.7
# )

# # Simple call with message objects
# messages = [
#     SystemMessage(content="You are a JavaScript-to-Python translator."),
#     HumanMessage(content="How do I write array.map() in Python?")
# ]
# response = llm.invoke(messages)
# print("Response:", response.content)


# ---- Exercise 5: Prompt Templates (like template literals on steroids) ----

# from langchain_groq import ChatGroq
# from langchain_core.prompts import ChatPromptTemplate
# from langchain_core.output_parsers import StrOutputParser

# llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.7)

# # Reusable prompt template (like a route handler template)
# prompt = ChatPromptTemplate.from_messages([
#     ("system", "You are an expert in {topic}. Explain things simply in 2-3 sentences."),
#     ("human", "{question}")
# ])

# # LCEL chain: prompt → llm → parse to string
# # The | pipe is like Express middleware chaining
# chain = prompt | llm | StrOutputParser()

# # Use it — variables get filled in (like req.params)
# result = chain.invoke({
#     "topic": "Python",
#     "question": "What are decorators?"
# })
# print("Decorators:", result)
# print()

# # Reuse with different inputs!
# result2 = chain.invoke({
#     "topic": "Web Development",
#     "question": "What is REST?"
# })
# print("REST:", result2)


# ---- Exercise 6: Chains — Pipe Multiple Steps ----

# from langchain_groq import ChatGroq
# from langchain_core.prompts import ChatPromptTemplate
# from langchain_core.output_parsers import StrOutputParser
# from langchain_core.runnables import RunnableLambda

# llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.7)

# # Step 1: Generate a concept explanation
# explain_prompt = ChatPromptTemplate.from_template(
#     "Explain {concept} in one simple sentence."
# )

# # Step 2: Create an analogy from the explanation
# analogy_prompt = ChatPromptTemplate.from_template(
#     "Create a real-world analogy for this: {explanation}"
# )

# # Chain them: concept → explain → analogy
# # Like: app.use(explain).use(makeAnalogy)
# chain = (
#     explain_prompt
#     | llm
#     | StrOutputParser()
#     | RunnableLambda(lambda text: {"explanation": text})  # Reshape output
#     | analogy_prompt
#     | llm
#     | StrOutputParser()
# )

# result = chain.invoke({"concept": "API rate limiting"})
# print("Analogy for API rate limiting:")
# print(result)

# ---- Exercise 7: Output Parsers — Get Structured Data from LLM ----

# from langchain_groq import ChatGroq
# from langchain_core.prompts import ChatPromptTemplate
# from langchain_core.output_parsers import JsonOutputParser
# from pydantic import BaseModel, Field

# llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

# # Define expected output shape (like a TypeScript interface or Zod schema)
# class MovieReview(BaseModel):
#     title: str = Field(description="Movie title")
#     rating: int = Field(description="Rating from 1 to 10")
#     summary: str = Field(description="One sentence summary")
#     recommend: bool = Field(description="Would you recommend it?")

# parser = JsonOutputParser(pydantic_object=MovieReview)

# prompt = ChatPromptTemplate.from_messages([
#     ("system", "You are a movie critic. Always respond in valid JSON. {format_instructions}"),
#     ("human", "Review the movie: {movie}")
# ])

# chain = prompt | llm | parser

# result = chain.invoke({
#     "movie": "Inception",
#     "format_instructions": parser.get_format_instructions()
# })

# print(type(result))  # <class 'dict'> — structured data, not raw text!
# print(f"Title: {result['title']}")
# print(f"Rating: {result['rating']}/10")
# print(f"Summary: {result['summary']}")
# print(f"Recommend: {result['recommend']}")


# ---- Exercise 8: Parallel Chains (like Promise.all) ----

# from langchain_groq import ChatGroq
# from langchain_core.prompts import ChatPromptTemplate
# from langchain_core.output_parsers import StrOutputParser
# from langchain_core.runnables import RunnableParallel

# llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.8)

# # Three different chains that process the same input
# joke_chain = (
#     ChatPromptTemplate.from_template("Tell a one-liner joke about {topic}")
#     | llm | StrOutputParser()
# )
# fact_chain = (
#     ChatPromptTemplate.from_template("Tell one surprising fact about {topic}")
#     | llm | StrOutputParser()
# )
# haiku_chain = (
#     ChatPromptTemplate.from_template("Write a haiku about {topic}")
#     | llm | StrOutputParser()
# )

# # Run all three in parallel — like Promise.all([joke, fact, haiku])
# parallel = RunnableParallel(joke=joke_chain, fact=fact_chain, haiku=haiku_chain)

# result = parallel.invoke({"topic": "Python programming"})
# print("JOKE:", result["joke"])
# print("\\nFACT:", result["fact"])
# print("\\nHAIKU:", result["haiku"])



# ================================================
# PART 3: RAG — Retrieval Augmented Generation
# ================================================

# RAG = Give the LLM YOUR data (docs, notes, code)
# Like connecting your Express API to a database

# Pipeline: Load docs → Split → Embed → Store → Retrieve → Answer

# ---- Exercise 9: Build a Mini RAG System ----

# from langchain_groq import ChatGroq
# from langchain_core.prompts import ChatPromptTemplate
# from langchain_core.output_parsers import StrOutputParser
# from langchain_core.runnables import RunnablePassthrough
# from langchain_community.vectorstores import Chroma
# from langchain_community.embeddings import HuggingFaceEmbeddings
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_core.documents import Document

# llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

# # --- Step 1: Create some documents (normally you'd load from files) ---
# documents = [
#     Document(page_content="Python was created by Guido van Rossum in 1991. It emphasizes code readability and simplicity."),
#     Document(page_content="JavaScript was created by Brendan Eich in 1995 for Netscape Navigator. It runs in browsers and on servers via Node.js."),
#     Document(page_content="TypeScript is a superset of JavaScript created by Microsoft in 2012. It adds static typing to JavaScript."),
#     Document(page_content="Express.js is a minimal Node.js web framework. It handles routing, middleware, and HTTP requests."),
#     Document(page_content="FastAPI is a modern Python web framework. It's like Express.js but for Python, with automatic API docs."),
#     Document(page_content="React is a JavaScript library for building UIs. It uses components and virtual DOM for efficient rendering."),
#     Document(page_content="LangChain is a Python framework for building AI applications. It connects LLMs with data, tools, and memory."),
# ]

# # --- Step 2: Split into chunks ---
# splitter = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=20)
# chunks = splitter.split_documents(documents)
# print(f"Split into {len(chunks)} chunks")

# # --- Step 3: Create embeddings & vector store ---
# # HuggingFaceEmbeddings runs locally — no API key needed!
# embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# vectorstore = Chroma.from_documents(
#     documents=chunks,
#     embedding=embeddings,
#     # No persist_directory = in-memory only
# )

# # --- Step 4: Test similarity search ---
# print("\\n--- Similarity Search Test ---")
# results = vectorstore.similarity_search("What is the Python equivalent of Express?", k=2)
# for doc in results:
#     print(f"  > {doc.page_content[:80]}...")

# # --- Step 5: Build RAG chain ---
# retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

# def format_docs(docs):
#     return "\\n".join(doc.page_content for doc in docs)

# rag_prompt = ChatPromptTemplate.from_template('''
# Answer based ONLY on the context below. If the context doesn't contain the answer, say "I don't know."

# Context:
# {context}

# Question: {question}

# Answer:
# ''')

# rag_chain = (
#     {"context": retriever | format_docs, "question": RunnablePassthrough()}
#     | rag_prompt
#     | llm
#     | StrOutputParser()
# )

# # --- Step 6: Ask questions! ---
# print("\\n--- RAG Q&A ---")
# questions = [
#     "What is the Python equivalent of Express.js?",
#     "Who created Python?",
#     "What is LangChain used for?",
#     "What is Kubernetes?"  # Not in our docs — should say "I don't know"
# ]

# for q in questions:
#     answer = rag_chain.invoke(q)
#     print(f"Q: {q}")
#     print(f"A: {answer}\\n")



# ================================================
# PART 4: AGENTS — LLMs That Use Tools
# ================================================

# Agents = LLM + Tools + Decision Making
# The LLM decides WHICH tool to call (like an AI-powered Express router)

# ---- Exercise 10: Build a Tool-Using Agent ----

# from langchain_groq import ChatGroq
# from langchain_core.tools import tool
# from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
# import json, math

# llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

# # --- Define tools (like Express route handlers) ---

# @tool
# def calculator(expression: str) -> str:
#     '''Evaluate a math expression safely. Example: "2 + 3 * 4"'''
#     allowed = set("0123456789+-*/.() ")
#     if all(c in allowed for c in expression):
#         return str(eval(expression))
#     return "Error: Invalid expression"

# @tool
# def word_count(text: str) -> str:
#     '''Count words, characters, and sentences in text.'''
#     words = len(text.split())
#     chars = len(text)
#     sentences = text.count('.') + text.count('!') + text.count('?')
#     return f"Words: {words}, Characters: {chars}, Sentences: {sentences}"

# @tool
# def convert_temperature(value: float, from_unit: str) -> str:
#     '''Convert temperature. from_unit should be "celsius" or "fahrenheit".'''
#     if from_unit.lower() == "celsius":
#         result = (value * 9/5) + 32
#         return f"{value}°C = {result:.1f}°F"
#     elif from_unit.lower() == "fahrenheit":
#         result = (value - 32) * 5/9
#         return f"{value}°F = {result:.1f}°C"
#     return "Error: Use 'celsius' or 'fahrenheit'"

# # --- Give tools to the LLM ---
# tools = [calculator, word_count, convert_temperature]
# tool_map = {t.name: t for t in tools}

# llm_with_tools = llm.bind_tools(tools)

# # --- The Agent Loop: ask → call tools → get final answer ---
# def run_agent(question: str):
#     print(f"\\nQ: {question}")
#     messages = [
#         SystemMessage(content="You are a helpful assistant. ONLY use the tools provided. If no tool is needed, answer directly."),
#         HumanMessage(content=question)
#     ]

#     # Step 1: LLM decides what to do
#     response = llm_with_tools.invoke(messages)
#     messages.append(response)

#     # Step 2: If LLM wants to use tools, execute them
#     while response.tool_calls:
#         for call in response.tool_calls:
#             # Guard against hallucinated tool names
#             if call["name"] not in tool_map:
#                 result = f"Error: tool '{call['name']}' does not exist. Available: {list(tool_map.keys())}"
#             else:
#                 tool_fn = tool_map[call["name"]]
#                 result = tool_fn.invoke(call["args"])
#             print(f"  [Tool: {call['name']}({call['args']}) → {result}]")
#             messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))

#         # Step 3: Send tool results back to LLM
#         response = llm_with_tools.invoke(messages)
#         messages.append(response)

#     print(f"A: {response.content}")

# # --- Try it! The LLM picks the right tool automatically ---
# run_agent("What is 245 * 38 + 17?")
# run_agent("Convert 100 degrees fahrenheit to celsius")
# run_agent("Count the words in: The quick brown fox jumps over the lazy dog")
# run_agent("What is the capital of France?")  # No tool needed — LLM answers directly



# ================================================
# PART 5: MEMORY & CHAT HISTORY
# ================================================

# Give your chatbot memory — like sessions in Express

# ---- Exercise 11: Chatbot That Remembers ----

# from langchain_groq import ChatGroq
# from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
# from langchain_core.output_parsers import StrOutputParser
# from langchain_core.chat_history import InMemoryChatMessageHistory
# from langchain_core.runnables.history import RunnableWithMessageHistory

# llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.7)

# # Session store (like express-session with a memory store)
# store = {}

# def get_session(session_id: str):
#     if session_id not in store:
#         store[session_id] = InMemoryChatMessageHistory()
#     return store[session_id]

# # Prompt with chat history placeholder
# prompt = ChatPromptTemplate.from_messages([
#     ("system", "You are a friendly assistant. Keep answers short (1-2 sentences)."),
#     MessagesPlaceholder(variable_name="history"),
#     ("human", "{input}")
# ])

# chain = prompt | llm | StrOutputParser()

# chatbot = RunnableWithMessageHistory(
#     chain,
#     get_session,
#     input_messages_key="input",
#     history_messages_key="history"
# )

# # Simulate a conversation — the bot remembers context!
# config = {"configurable": {"session_id": "user_pera"}}

# messages = [
#     "My name is Pera and I'm learning Python.",
#     "What's my name?",
#     "I already know JavaScript and MERN stack.",
#     "Based on what I know, what Python framework should I learn for web APIs?",
#     "Summarize what you know about me."
# ]

# for msg in messages:
#     response = chatbot.invoke({"input": msg}, config=config)
#     print(f"You:  {msg}")
#     print(f"Bot:  {response}\\n")



# ================================================
# PART 6: STREAMING WITH LANGCHAIN
# ================================================

# ---- Exercise 12: Stream Responses Token by Token ----

# from langchain_groq import ChatGroq
# from langchain_core.prompts import ChatPromptTemplate
# from langchain_core.output_parsers import StrOutputParser

# llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.7)

# chain = (
#     ChatPromptTemplate.from_template("Write a 4-line poem about {topic}")
#     | llm
#     | StrOutputParser()
# )

# # .stream() yields tokens one at a time (like SSE in the browser)
# print("Streaming poem about coding:")
# for chunk in chain.stream({"topic": "coding at 2am"}):
#     print(chunk, end="", flush=True)
# print("\\n")

# # .batch() processes multiple inputs in parallel (like Promise.all)
# print("Batch processing 3 topics:")
# results = chain.batch([
#     {"topic": "coffee"},
#     {"topic": "bugs"},
#     {"topic": "git merge conflicts"}
# ])
# for i, r in enumerate(results):
#     print(f"\\n--- Poem {i+1} ---")
#     print(r)



# ================================================
# PART 7: AVAILABLE GROQ MODELS (FREE TIER)
# ================================================

# print("""
# === Groq Free Tier Models ===

# +------------------------------+-------+---------------------------------------------+
# | Model                        | Speed | Best For                                    |
# +------------------------------+-------+---------------------------------------------+
# | llama-3.3-70b-versatile      | Fast  | General purpose, best quality (recommended) |
# | llama-3.1-8b-instant         | Ultra | Simple tasks, fastest response              |
# | gemma2-9b-it                 | Fast  | Google's model, good for instruction tasks  |
# | mixtral-8x7b-32768           | Fast  | Large context window (32k tokens)           |
# +------------------------------+-------+---------------------------------------------+

# Free tier limits (per day):
#   - 30 requests/min, 14,400 requests/day
#   - Varies by model — check console.groq.com

# Tip: Use llama-3.1-8b-instant for practice (fastest, lowest token usage)
#      Use llama-3.3-70b-versatile for quality output
# """)


# ================================================
# PART 8: WHAT YOU LEARNED + NEXT STEPS
# ================================================

# print("""
# --- Chapter 09: GenAI Ecosystem Summary ---

#   Exercise 1:  Direct Groq API call
#   Exercise 2:  Streaming responses
#   Exercise 3:  Multi-turn conversations
#   Exercise 4:  LangChain + Groq basics
#   Exercise 5:  Prompt templates + LCEL chains
#   Exercise 6:  Multi-step chains (explain → analogy)
#   Exercise 7:  Structured output (JSON parsing with Pydantic)
#   Exercise 8:  Parallel chains (Promise.all for LLMs)
#   Exercise 9:  RAG — search your own documents
#   Exercise 10: Agents — LLM picks and uses tools
#   Exercise 11: Chat memory — bot remembers context
#   Exercise 12: Streaming + batch processing

#   HOW TO PRACTICE:
#     1. Uncomment ONE exercise at a time
#     2. Run: python 09_genai_ecosystem.py
#     3. Read the output, tweak the inputs, run again
#     4. Re-comment it, move to the next exercise

#   Your progress:
#     01. Python Basics
#     02. OOP & Classes
#     03. Modules & Imports
#     04. File I/O
#     05. Async Python
#     06. Decorators & Generators
#     07. NumPy
#     08. Pandas
#     09. GenAI Ecosystem       <-- You are here!
#     10. Mastering LangChain   <-- Next!
# """)
