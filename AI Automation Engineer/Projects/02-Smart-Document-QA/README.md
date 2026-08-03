# Smart Document Q&A System

A RAG (Retrieval Augmented Generation) system that lets you ask natural language questions about your documents. Load PDFs, text files, or Markdown -- the AI finds relevant content and generates accurate answers with source citations.

## Architecture

```
                    +-------------------+
                    |   User Question   |
                    +--------+----------+
                             |
                    +--------v----------+
                    |  Generate Query   |
                    |    Embedding      |
                    +--------+----------+
                             |
                    +--------v----------+
                    |  Similarity Search |
                    |    (ChromaDB)     |
                    +--------+----------+
                             |
                    +--------v----------+
                    | Top K Relevant    |
                    |    Chunks         |
                    +--------+----------+
                             |
                    +--------v----------+
                    | Build RAG Prompt  |
                    | (Question+Context)|
                    +--------+----------+
                             |
                    +--------v----------+
                    |  LLM Generation   |
                    |   (OpenAI GPT)    |
                    +--------+----------+
                             |
                    +--------v----------+
                    | Answer + Sources  |
                    +-------------------+
```

**Ingestion Pipeline:**

```
Documents (PDF/TXT/MD)
    -> Load & Parse
    -> Chunk (500 chars, 50 overlap)
    -> Generate Embeddings (OpenAI)
    -> Store in ChromaDB
```

## Features

- **Multi-format Support**: Load .txt, .md, .pdf, .py, .js files
- **Smart Chunking**: Sentence-aware splitting with configurable overlap
- **Vector Search**: Semantic similarity search via ChromaDB
- **Source Citations**: Every answer includes source references
- **Confidence Scores**: Know how reliable the answer is
- **Conversation History**: Track past questions
- **Interactive CLI**: Easy-to-use terminal interface
- **Demo Mode**: Works out of the box with sample documents

## Setup

### 1. Install Dependencies

```bash
pip install openai chromadb langchain langchain-openai python-dotenv PyPDF2 rich
```

### 2. Create Environment File

```bash
# .env
OPENAI_API_KEY=sk-your-openai-api-key-here
```

### 3. Add Documents (Optional)

Create a `documents/` folder and add your files:

```
documents/
  report.pdf
  notes.txt
  guide.md
```

### 4. Run

```bash
# Demo mode with sample documents
python main.py

# Interactive mode (uncomment cli.run() in main.py)
python main.py
```

## How to Run

**Demo Mode** (default): Loads 3 sample documents about ML, Python best practices, and RAG architecture, then runs example queries.

**Interactive Mode**: Uncomment `cli.run()` at the bottom. You can:
- Load sample documents or your own directory
- Ask unlimited questions
- View conversation history
- Check vector store stats

## Learning Objectives

1. **RAG Pattern**: The most important pattern in production AI -- retrieval + generation
2. **Text Chunking**: Why and how to split documents for embeddings
3. **Vector Embeddings**: Converting text to numbers for similarity search
4. **ChromaDB**: Using a vector database (the AI equivalent of MongoDB)
5. **Prompt Engineering**: Building context-aware prompts with retrieved data
6. **LangChain Basics**: See the LangChain equivalent in the source code

## Customization

- **Chunk size**: Adjust `chunk_size` in `TextChunker` (smaller = more precise, larger = more context)
- **Number of results**: Change `n_context` in `answer_question()` for more/fewer sources
- **Model**: Switch from `gpt-4o-mini` to `gpt-4o` for better answers
- **Embedding model**: Change to `text-embedding-3-large` for better retrieval

## Next Steps

- Connect to a real ChromaDB persistent store
- Add PDF loading with PyPDF2
- Implement the LangChain version (see `LANGCHAIN_IMPLEMENTATION` in source)
- Add web scraping to ingest URLs
- Build a FastAPI wrapper to serve this as an API
