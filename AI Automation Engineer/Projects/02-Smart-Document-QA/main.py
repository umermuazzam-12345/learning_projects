"""
Project 02: Smart Document Q&A System (RAG)
=============================================

A RAG-based document Q&A system that:
1. Loads text files and PDFs
2. Chunks them into manageable pieces
3. Creates embeddings and stores in ChromaDB
4. Lets you query documents with natural language

This is the #1 most practical AI project for developers.
It's what powers: ChatGPT file uploads, Notion AI, customer support bots.

Requirements (save as requirements.txt):
    openai==1.52.0
    chromadb==0.5.12
    langchain==0.3.4
    langchain-openai==0.2.4
    langchain-community==0.3.3
    python-dotenv==1.0.1
    PyPDF2==3.0.1        # PDF reading
    rich==13.9.2

Setup:
    1. pip install openai chromadb langchain langchain-openai python-dotenv PyPDF2
    2. Create .env with: OPENAI_API_KEY=sk-your-key-here
    3. Put some .txt or .pdf files in a 'documents' folder
    4. python main.py
"""

import os
import json
import hashlib
import math
from datetime import datetime
from pathlib import Path
from typing import Optional

# Uncomment when packages are installed:
# from openai import OpenAI
# import chromadb
# from dotenv import load_dotenv
# load_dotenv()


# =============================================================================
# SECTION 1: DOCUMENT LOADER
# =============================================================================

class DocumentLoader:
    """
    Load documents from files.

    Like reading files with fs.readFileSync() in Node,
    but handles multiple formats (txt, pdf, md).
    """

    @staticmethod
    def load_text_file(filepath: str) -> dict:
        """Load a plain text file."""
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        return {
            "content": content,
            "source": filepath,
            "type": "text",
            "size": len(content),
        }

    @staticmethod
    def load_pdf_file(filepath: str) -> dict:
        """
        Load a PDF file.

        Real implementation:
            from PyPDF2 import PdfReader
            reader = PdfReader(filepath)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\\n"
        """
        # Mock PDF loading for demo
        return {
            "content": f"[PDF content from {os.path.basename(filepath)}]",
            "source": filepath,
            "type": "pdf",
            "size": 0,
        }

    @staticmethod
    def load_directory(dir_path: str) -> list[dict]:
        """Load all supported files from a directory."""
        documents = []
        supported_extensions = {".txt", ".md", ".pdf", ".py", ".js", ".json"}

        if not os.path.isdir(dir_path):
            print(f"  Directory not found: {dir_path}")
            return documents

        for filepath in Path(dir_path).rglob("*"):
            if filepath.suffix.lower() in supported_extensions:
                try:
                    if filepath.suffix.lower() == ".pdf":
                        doc = DocumentLoader.load_pdf_file(str(filepath))
                    else:
                        doc = DocumentLoader.load_text_file(str(filepath))
                    documents.append(doc)
                    print(f"  Loaded: {filepath.name} ({doc['size']} chars)")
                except Exception as e:
                    print(f"  Error loading {filepath}: {e}")

        return documents


# =============================================================================
# SECTION 2: TEXT CHUNKER
# =============================================================================

class TextChunker:
    """
    Split documents into chunks for embedding.

    Why chunk?
    - Embeddings represent fixed-size text better than entire documents
    - Smaller chunks = more precise retrieval
    - Overlap ensures we don't lose context at boundaries

    Like pagination in your React app, but for text content.
    """

    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.chunk_size = chunk_size        # Characters per chunk
        self.chunk_overlap = chunk_overlap  # Overlap between chunks

    def chunk_text(self, text: str, metadata: dict = None) -> list[dict]:
        """
        Split text into overlapping chunks.

        Example:
        "ABCDEFGHIJ" with chunk_size=4, overlap=1:
        -> ["ABCD", "DEFG", "GHIJ"]
        """
        metadata = metadata or {}
        chunks = []

        if len(text) <= self.chunk_size:
            chunks.append({
                "text": text.strip(),
                "metadata": {**metadata, "chunk_index": 0, "total_chunks": 1},
            })
            return chunks

        start = 0
        chunk_index = 0

        while start < len(text):
            end = start + self.chunk_size

            # Try to break at sentence or paragraph boundary
            if end < len(text):
                # Look for natural break points
                for break_char in ["\n\n", "\n", ". ", "! ", "? "]:
                    break_pos = text[start:end].rfind(break_char)
                    if break_pos > self.chunk_size * 0.5:  # At least halfway through
                        end = start + break_pos + len(break_char)
                        break

            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append({
                    "text": chunk_text,
                    "metadata": {
                        **metadata,
                        "chunk_index": chunk_index,
                        "char_start": start,
                        "char_end": end,
                    },
                })
                chunk_index += 1

            start = end - self.chunk_overlap

        # Update total_chunks in all metadata
        for chunk in chunks:
            chunk["metadata"]["total_chunks"] = len(chunks)

        return chunks

    def chunk_document(self, document: dict) -> list[dict]:
        """Chunk a loaded document."""
        return self.chunk_text(
            document["content"],
            metadata={
                "source": document.get("source", "unknown"),
                "type": document.get("type", "text"),
            },
        )


# =============================================================================
# SECTION 3: VECTOR STORE (ChromaDB)
# =============================================================================

class VectorStore:
    """
    Store and retrieve document chunks using vector embeddings.

    This wraps ChromaDB (or simulates it for demo).

    Real ChromaDB usage:
        client = chromadb.Client()  # or PersistentClient("./chroma_db")
        collection = client.get_or_create_collection("documents")
        collection.add(documents=[...], metadatas=[...], ids=[...])
        results = collection.query(query_texts=["..."], n_results=3)
    """

    def __init__(self, collection_name: str = "documents", persist_dir: str = "./chroma_db"):
        self.collection_name = collection_name
        self.persist_dir = persist_dir

        # Simulated store (replace with real ChromaDB)
        self.documents = []
        self.embeddings = []
        self.metadatas = []
        self.ids = []

        """
        Real implementation:
            self.client = chromadb.PersistentClient(path=persist_dir)
            self.collection = self.client.get_or_create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"},
            )
        """

    def _generate_embedding(self, text: str) -> list[float]:
        """
        Generate embedding for text.

        Real implementation (OpenAI):
            client = OpenAI()
            response = client.embeddings.create(
                input=text,
                model="text-embedding-3-small"
            )
            return response.data[0].embedding

        Real implementation (LangChain):
            from langchain_openai import OpenAIEmbeddings
            embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
            return embeddings.embed_query(text)
        """
        # Simplified mock embedding (16 dimensions instead of 1536)
        words = text.lower().split()
        emb = [0.0] * 16
        for word in words:
            h = int(hashlib.md5(word.encode()).hexdigest(), 16)
            for i in range(16):
                emb[i] += ((h >> (i * 8)) & 0xFF) / 255.0
        # Normalize
        mag = math.sqrt(sum(x**2 for x in emb))
        return [x / mag if mag > 0 else 0 for x in emb]

    def add_chunks(self, chunks: list[dict]) -> int:
        """
        Add document chunks to the vector store.

        Real ChromaDB:
            self.collection.add(
                documents=[c["text"] for c in chunks],
                metadatas=[c["metadata"] for c in chunks],
                ids=[f"chunk_{i}" for i in range(len(chunks))],
            )
        """
        added = 0
        for chunk in chunks:
            doc_id = f"chunk_{hashlib.md5(chunk['text'][:100].encode()).hexdigest()[:12]}"

            # Skip duplicates
            if doc_id in self.ids:
                continue

            embedding = self._generate_embedding(chunk["text"])

            self.documents.append(chunk["text"])
            self.embeddings.append(embedding)
            self.metadatas.append(chunk["metadata"])
            self.ids.append(doc_id)
            added += 1

        return added

    def query(
        self,
        query_text: str,
        n_results: int = 3,
        where: dict = None,
    ) -> dict:
        """
        Query the vector store for similar chunks.

        Real ChromaDB:
            results = self.collection.query(
                query_texts=[query_text],
                n_results=n_results,
                where=where,
            )
        """
        query_emb = self._generate_embedding(query_text)

        # Calculate similarities
        scores = []
        for i, doc_emb in enumerate(self.embeddings):
            # Apply metadata filter
            if where:
                meta = self.metadatas[i]
                if not all(meta.get(k) == v for k, v in where.items()):
                    continue

            # Cosine similarity
            dot = sum(a * b for a, b in zip(query_emb, doc_emb))
            scores.append((i, dot))

        scores.sort(key=lambda x: x[1], reverse=True)
        top = scores[:n_results]

        return {
            "ids": [[self.ids[i] for i, _ in top]],
            "documents": [[self.documents[i] for i, _ in top]],
            "metadatas": [[self.metadatas[i] for i, _ in top]],
            "distances": [[round(1 - score, 4) for _, score in top]],
        }

    def get_stats(self) -> dict:
        """Get store statistics."""
        return {
            "total_chunks": len(self.documents),
            "unique_sources": len(set(
                m.get("source", "unknown") for m in self.metadatas
            )),
            "collection": self.collection_name,
        }


# =============================================================================
# SECTION 4: QA ENGINE (RAG)
# =============================================================================

class QAEngine:
    """
    Question-Answering engine using RAG (Retrieval Augmented Generation).

    Flow:
    1. User asks a question
    2. Find relevant document chunks (retrieval)
    3. Build a prompt with the question + retrieved context
    4. Send to LLM to generate an answer (generation)
    5. Return answer with source citations
    """

    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
        self.model = "gpt-4o-mini"
        self.conversation_history = []

    def _build_rag_prompt(self, question: str, context_chunks: list[str]) -> list[dict]:
        """
        Build the RAG prompt with retrieved context.

        This is the core of RAG: stuffing relevant documents into the prompt.
        """
        context = "\n\n---\n\n".join(
            f"[Source {i+1}]: {chunk}" for i, chunk in enumerate(context_chunks)
        )

        messages = [
            {
                "role": "system",
                "content": """You are a helpful document Q&A assistant. Answer questions based ONLY on the provided context.

Rules:
- If the context contains the answer, provide it with citations like [Source 1].
- If the context does NOT contain enough info, say "I don't have enough information in the loaded documents to answer this."
- Never make up information that's not in the context.
- Be concise but thorough.
- If multiple sources agree, mention that for credibility.""",
            },
            {
                "role": "user",
                "content": f"""Context from documents:

{context}

---

Question: {question}

Answer (cite sources):""",
            },
        ]

        return messages

    def answer_question(self, question: str, n_context: int = 3) -> dict:
        """
        Answer a question using RAG.

        Real implementation:
            # 1. Retrieve
            results = self.vector_store.query(question, n_results=n_context)

            # 2. Build prompt
            messages = self._build_rag_prompt(question, results["documents"][0])

            # 3. Generate
            client = OpenAI()
            response = client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.2,
            )
            answer = response.choices[0].message.content
        """
        # 1. Retrieve relevant chunks
        results = self.vector_store.query(question, n_results=n_context)
        context_chunks = results["documents"][0] if results["documents"][0] else []
        sources = results["metadatas"][0] if results["metadatas"][0] else []
        distances = results["distances"][0] if results["distances"][0] else []

        if not context_chunks:
            return {
                "question": question,
                "answer": "No relevant documents found. Please add documents first.",
                "sources": [],
                "confidence": 0,
            }

        # 2. Build RAG prompt
        messages = self._build_rag_prompt(question, context_chunks)

        # 3. Generate answer (mock for demo)
        # In production, this calls OpenAI
        answer = f"Based on the loaded documents, here is what I found about '{question}': "
        answer += f"The documents mention relevant information across {len(context_chunks)} sources. "
        if context_chunks:
            answer += f"Key content from Source 1: '{context_chunks[0][:150]}...' [Source 1]"

        # Track conversation
        self.conversation_history.append({
            "question": question,
            "answer": answer,
            "sources_used": len(context_chunks),
        })

        return {
            "question": question,
            "answer": answer,
            "sources": [
                {
                    "text": chunk[:200] + "..." if len(chunk) > 200 else chunk,
                    "metadata": meta,
                    "relevance_score": round(1 - dist, 4),
                }
                for chunk, meta, dist in zip(context_chunks, sources, distances)
            ],
            "confidence": round(1 - min(distances) if distances else 0, 4),
            "context_used": len(context_chunks),
        }

    def get_conversation_history(self) -> list[dict]:
        """Return the conversation history."""
        return self.conversation_history

    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []


# =============================================================================
# SECTION 5: SAMPLE DOCUMENTS (for demo)
# =============================================================================

SAMPLE_DOCUMENTS = [
    {
        "content": """Introduction to Machine Learning

Machine learning is a subset of artificial intelligence that focuses on building
systems that learn from data. Instead of being explicitly programmed, these systems
improve their performance through experience.

There are three main types of machine learning:

1. Supervised Learning: The model learns from labeled data. Examples include
   classification (spam detection) and regression (price prediction).

2. Unsupervised Learning: The model finds patterns in unlabeled data. Examples
   include clustering (customer segmentation) and dimensionality reduction.

3. Reinforcement Learning: The model learns through trial and error, receiving
   rewards for good actions. Used in game playing and robotics.

Popular machine learning libraries include scikit-learn for traditional ML,
TensorFlow and PyTorch for deep learning, and XGBoost for gradient boosting.""",
        "source": "ml-intro.txt",
        "type": "text",
        "size": 700,
    },
    {
        "content": """Python Best Practices for AI Development

When building AI applications in Python, follow these best practices:

Environment Management:
- Always use virtual environments (venv or conda)
- Pin your dependencies in requirements.txt
- Use python-dotenv for API keys and secrets

Code Organization:
- Separate data loading, processing, and model code
- Use dataclasses or Pydantic for data models
- Write type hints for better code documentation

Error Handling:
- Always handle API timeouts and rate limits
- Implement retry logic with exponential backoff
- Log errors with proper context for debugging

Testing:
- Test your prompts with diverse inputs
- Create evaluation datasets for measuring quality
- Use mock responses for unit testing AI calls

Performance:
- Cache embeddings and API responses
- Use async/await for non-blocking API calls
- Batch API requests when possible""",
        "source": "python-best-practices.txt",
        "type": "text",
        "size": 750,
    },
    {
        "content": """RAG Architecture Guide

Retrieval Augmented Generation (RAG) is a technique that enhances LLM responses
by providing relevant context from a knowledge base.

RAG Pipeline Steps:
1. Document Ingestion: Load and parse documents (PDF, text, web pages)
2. Chunking: Split documents into smaller pieces (200-1000 characters)
3. Embedding: Convert chunks to vector representations
4. Storage: Store vectors in a vector database (ChromaDB, Pinecone)
5. Retrieval: Find relevant chunks using similarity search
6. Generation: Use retrieved chunks as context for the LLM

Key Considerations:
- Chunk size affects retrieval precision (smaller = more precise)
- Overlap between chunks prevents losing context at boundaries
- Metadata filtering narrows search to relevant document subsets
- Hybrid search (vector + keyword) often outperforms vector-only search

Common Issues:
- Irrelevant retrieval: Improve chunking strategy or add metadata
- Missing context: Increase number of retrieved chunks
- Hallucination: Strengthen the system prompt to stay grounded
- Slow response: Cache frequent queries, use smaller embedding models""",
        "source": "rag-guide.txt",
        "type": "text",
        "size": 850,
    },
]


# =============================================================================
# SECTION 6: CLI INTERFACE
# =============================================================================

class DocumentQACLI:
    """Interactive CLI for the Document Q&A system."""

    def __init__(self):
        self.chunker = TextChunker(chunk_size=500, chunk_overlap=50)
        self.vector_store = VectorStore(collection_name="documents")
        self.qa_engine = QAEngine(self.vector_store)

    def ingest_sample_documents(self):
        """Load the sample documents for demo."""
        print("\nIngesting sample documents...")
        total_chunks = 0

        for doc in SAMPLE_DOCUMENTS:
            chunks = self.chunker.chunk_document(doc)
            added = self.vector_store.add_chunks(chunks)
            total_chunks += added
            print(f"  {doc['source']}: {added} chunks ({doc['size']} chars)")

        print(f"Total: {total_chunks} chunks in vector store")

    def ingest_directory(self, dir_path: str):
        """Load documents from a directory."""
        print(f"\nLoading documents from: {dir_path}")
        documents = DocumentLoader.load_directory(dir_path)

        if not documents:
            print("  No supported files found.")
            return

        total_chunks = 0
        for doc in documents:
            chunks = self.chunker.chunk_document(doc)
            added = self.vector_store.add_chunks(chunks)
            total_chunks += added

        print(f"Ingested {len(documents)} documents ({total_chunks} chunks)")

    def interactive_qa(self):
        """Interactive question-answering loop."""
        print("\n" + "=" * 60)
        print("  DOCUMENT Q&A")
        print("  Ask questions about your documents.")
        print("  Type 'quit' to exit, 'stats' for store info,")
        print("  'history' for past questions.")
        print("=" * 60)

        while True:
            print()
            question = input("Question: ").strip()

            if not question:
                continue
            if question.lower() == "quit":
                break
            if question.lower() == "stats":
                stats = self.vector_store.get_stats()
                print(f"  Chunks: {stats['total_chunks']}")
                print(f"  Sources: {stats['unique_sources']}")
                continue
            if question.lower() == "history":
                history = self.qa_engine.get_conversation_history()
                for i, entry in enumerate(history):
                    print(f"  Q{i+1}: {entry['question'][:60]}")
                continue

            # Answer the question
            print("  Searching documents...")
            result = self.qa_engine.answer_question(question, n_context=3)

            print(f"\n  Answer: {result['answer']}")
            print(f"  Confidence: {result['confidence']:.0%}")

            if result['sources']:
                print(f"\n  Sources ({len(result['sources'])}):")
                for i, src in enumerate(result['sources']):
                    source_file = src['metadata'].get('source', 'unknown')
                    score = src['relevance_score']
                    print(f"    [{i+1}] {source_file} (relevance: {score:.0%})")
                    print(f"        {src['text'][:100]}...")

    def run(self):
        """Main entry point."""
        print("=" * 60)
        print("  SMART DOCUMENT Q&A SYSTEM")
        print("  Powered by RAG + ChromaDB + OpenAI")
        print("=" * 60)

        print("\n--- Options ---")
        print("  1. Load sample documents (demo)")
        print("  2. Load from directory")
        print("  3. Start Q&A (after loading docs)")
        print("  0. Exit")

        while True:
            choice = input("\nChoose: ").strip()

            if choice == "1":
                self.ingest_sample_documents()
            elif choice == "2":
                dir_path = input("Directory path: ").strip()
                self.ingest_directory(dir_path)
            elif choice == "3":
                if self.vector_store.get_stats()["total_chunks"] == 0:
                    print("No documents loaded. Load documents first.")
                    continue
                self.interactive_qa()
            elif choice == "0":
                print("Goodbye!")
                break


# =============================================================================
# SECTION 7: LANGCHAIN IMPLEMENTATION (Reference)
# =============================================================================

LANGCHAIN_IMPLEMENTATION = '''
# Full LangChain implementation for reference.
# This replaces the manual implementation above with LangChain's abstractions.

from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
from langchain_community.document_loaders import (
    TextLoader,
    PyPDFLoader,
    DirectoryLoader,
)

# 1. Load documents
loader = DirectoryLoader("./documents", glob="**/*.txt", loader_cls=TextLoader)
documents = loader.load()

# 2. Chunk
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50,
    separators=["\\n\\n", "\\n", ". ", " ", ""],
)
chunks = splitter.split_documents(documents)

# 3. Create vector store
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory="./chroma_db",
)

# 4. Create QA chain
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",          # Stuff all context into one prompt
    retriever=vectorstore.as_retriever(search_kwargs={"k": 3}),
    return_source_documents=True,
)

# 5. Query
result = qa_chain.invoke({"query": "What is machine learning?"})
print(result["result"])
for doc in result["source_documents"]:
    print(f"  Source: {doc.metadata['source']}")
'''


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    cli = DocumentQACLI()

    # Demo mode: load samples and run some queries
    print("=" * 60)
    print("Smart Document Q&A - Demo Mode")
    print("=" * 60)

    # Load sample documents
    cli.ingest_sample_documents()

    # Run some example queries
    questions = [
        "What are the three types of machine learning?",
        "How should I manage Python environments for AI projects?",
        "What are the steps in a RAG pipeline?",
        "What is the recommended chunk size for documents?",
    ]

    print("\n--- Example Queries ---")
    for q in questions:
        print(f"\nQ: {q}")
        result = cli.qa_engine.answer_question(q)
        print(f"A: {result['answer'][:200]}")
        print(f"   Confidence: {result['confidence']:.0%} | Sources: {result['context_used']}")

    # Show stats
    print(f"\n--- Vector Store Stats ---")
    stats = cli.vector_store.get_stats()
    print(f"  Total chunks: {stats['total_chunks']}")
    print(f"  Unique sources: {stats['unique_sources']}")

    print("\n" + "=" * 60)
    print("To run interactive mode, uncomment: cli.run()")
    print("=" * 60)

    # Uncomment for interactive mode:
    # cli.run()
