"""
Module 3, Lesson 2: RAG (Retrieval-Augmented Generation) Fundamentals
======================================================================
RAG lets you give an LLM access to YOUR data -- documents, databases,
websites -- without fine-tuning. Think of it as giving the AI a
searchable knowledge base, like adding a search engine to your Express app.

Setup:
    pip install langchain langchain-openai langchain-community
    pip install chromadb faiss-cpu
    pip install pypdf unstructured beautifulsoup4
"""

import os
from typing import Optional

# =============================================================================
# 1. DOCUMENT LOADERS (Get data from any source)
# =============================================================================
# Like reading data from different sources in Express (files, DBs, APIs).
# LangChain has loaders for 100+ sources.

from langchain_community.document_loaders import (
    TextLoader,
    PyPDFLoader,
    WebBaseLoader,
    DirectoryLoader,
)
from langchain_core.documents import Document


def load_text_file():
    """Load a plain text file."""
    # Create a sample file for demo
    sample_text = (
        "Python was created by Guido van Rossum in 1991.\n"
        "It emphasizes code readability and simplicity.\n"
        "Python supports multiple programming paradigms.\n"
        "It is widely used in AI, web development, and automation.\n"
    )
    with open("sample_doc.txt", "w") as f:
        f.write(sample_text)

    loader = TextLoader("sample_doc.txt")
    documents = loader.load()
    # Each document has: page_content (text) + metadata (source, etc.)
    for doc in documents:
        print(f"Content: {doc.page_content[:100]}...")
        print(f"Metadata: {doc.metadata}")
    return documents


def load_pdf():
    """Load a PDF file -- each page becomes a separate document.
    Great for loading technical docs, research papers, etc."""
    # loader = PyPDFLoader("path/to/document.pdf")
    # documents = loader.load()  # list of Document objects, one per page
    # print(f"Loaded {len(documents)} pages")
    print("PDF loading: PyPDFLoader('file.pdf').load()")
    print("Each page becomes a Document with page_content + metadata")


def load_web_page():
    """Scrape web pages into documents.
    Like using cheerio/puppeteer in Node, but integrated with LangChain."""
    # loader = WebBaseLoader("https://docs.python.org/3/tutorial/")
    # documents = loader.load()
    print("Web loading: WebBaseLoader('url').load()")
    print("Fetches page, extracts text, returns as Document")


def load_directory():
    """Load all files from a directory -- batch processing.
    Like fs.readdir() + processing each file."""
    # loader = DirectoryLoader("./docs/", glob="**/*.txt", loader_cls=TextLoader)
    # documents = loader.load()
    print("Directory loading: DirectoryLoader('./docs/', glob='**/*.txt').load()")


def create_manual_documents():
    """Create documents from any data source (like MongoDB query results)."""
    # Imagine these came from your MongoDB database
    mongo_results = [
        {"title": "Python Basics", "content": "Python is a versatile language...", "category": "tutorial"},
        {"title": "FastAPI Guide", "content": "FastAPI is a modern web framework...", "category": "tutorial"},
        {"title": "LangChain RAG", "content": "RAG combines retrieval with generation...", "category": "ai"},
    ]

    documents = [
        Document(
            page_content=doc["content"],
            metadata={"title": doc["title"], "category": doc["category"]},
        )
        for doc in mongo_results
    ]
    print(f"Created {len(documents)} documents from data")
    return documents


# =============================================================================
# 2. TEXT SPLITTERS (Chunk documents for processing)
# =============================================================================
# LLMs have context limits. You can't feed a 500-page PDF in one go.
# Splitters break documents into overlapping chunks for embedding.

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
    CharacterTextSplitter,
)


def splitting_example():
    """Split documents into chunks for embedding and retrieval."""
    # This is the most common and recommended splitter
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=200,          # max characters per chunk
        chunk_overlap=50,        # overlap between chunks (preserves context)
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],  # tries these in order
    )

    long_text = (
        "Python is a high-level programming language. "
        "It was created by Guido van Rossum and first released in 1991. "
        "Python's design philosophy emphasizes code readability. "
        "It supports multiple programming paradigms including procedural, "
        "object-oriented, and functional programming.\n\n"
        "Python is widely used in artificial intelligence and machine learning. "
        "Libraries like TensorFlow, PyTorch, and scikit-learn make it "
        "the go-to language for AI development. "
        "Python is also popular for web development with frameworks "
        "like Django and FastAPI."
    )

    chunks = splitter.split_text(long_text)
    print(f"Split into {len(chunks)} chunks:")
    for i, chunk in enumerate(chunks):
        print(f"  Chunk {i}: ({len(chunk)} chars) {chunk[:80]}...")

    # Split Document objects (preserves metadata)
    docs = [Document(page_content=long_text, metadata={"source": "demo"})]
    split_docs = splitter.split_documents(docs)
    print(f"\nSplit documents: {len(split_docs)} chunks, each with metadata")
    return split_docs


# =============================================================================
# 3. EMBEDDINGS (Convert text to vectors for similarity search)
# =============================================================================
# Embeddings turn text into numbers (vectors) that capture meaning.
# Similar texts have similar vectors. This is how semantic search works.
# Think of it like creating an index in MongoDB, but for meaning.

from langchain_openai import OpenAIEmbeddings


def embeddings_example():
    """Create embeddings -- the foundation of semantic search."""
    embeddings_model = OpenAIEmbeddings(model="text-embedding-3-small")

    # Embed a single text
    vector = embeddings_model.embed_query("What is Python?")
    print(f"Vector dimensions: {len(vector)}")   # 1536 dimensions
    print(f"First 5 values: {vector[:5]}")        # tiny floating point numbers

    # Embed multiple texts at once (batch -- more efficient)
    texts = [
        "Python is a programming language",
        "JavaScript runs in the browser",
        "Machine learning uses neural networks",
    ]
    vectors = embeddings_model.embed_documents(texts)
    print(f"Embedded {len(vectors)} texts, each with {len(vectors[0])} dimensions")

    return embeddings_model


# =============================================================================
# 4. VECTOR STORES (Store and search embeddings)
# =============================================================================
# Vector stores are like MongoDB but for embeddings.
# Instead of querying by fields, you query by meaning/similarity.

# --- ChromaDB (Easy to start, stores on disk) ---
from langchain_community.vectorstores import Chroma

# --- FAISS (Facebook's library, very fast, in-memory) ---
from langchain_community.vectorstores import FAISS


def vector_store_chroma():
    """ChromaDB -- the 'MongoDB' of vector databases.
    Easy setup, persistent storage, great for development."""
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    # Create documents
    docs = [
        Document(page_content="Python is great for AI and automation", metadata={"topic": "python"}),
        Document(page_content="JavaScript excels at web development", metadata={"topic": "javascript"}),
        Document(page_content="LangChain simplifies building AI apps", metadata={"topic": "langchain"}),
        Document(page_content="React is a popular frontend framework", metadata={"topic": "javascript"}),
        Document(page_content="FastAPI is a modern Python web framework", metadata={"topic": "python"}),
    ]

    # Create vector store from documents
    vectorstore = Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        # persist_directory="./chroma_db",  # uncomment to persist to disk
    )

    # Similarity search -- find docs most relevant to a query
    results = vectorstore.similarity_search("What can I use for building APIs?", k=2)
    print("ChromaDB search results:")
    for doc in results:
        print(f"  [{doc.metadata['topic']}] {doc.page_content}")

    # Search with scores (lower = more similar for L2 distance)
    results_with_scores = vectorstore.similarity_search_with_score("AI automation", k=2)
    for doc, score in results_with_scores:
        print(f"  Score {score:.4f}: {doc.page_content}")

    return vectorstore


def vector_store_faiss():
    """FAISS -- fast in-memory vector search by Facebook.
    Great for large datasets where speed matters."""
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    texts = [
        "Python decorators modify function behavior",
        "Async await handles concurrent operations",
        "REST APIs use HTTP methods for CRUD operations",
        "Vector databases store high-dimensional embeddings",
        "Prompt engineering optimizes AI model outputs",
    ]
    metadatas = [{"id": i} for i in range(len(texts))]

    # Create FAISS index from texts
    vectorstore = FAISS.from_texts(texts, embeddings, metadatas=metadatas)

    # Search
    results = vectorstore.similarity_search("How do I handle async code?", k=2)
    print("FAISS search results:")
    for doc in results:
        print(f"  {doc.page_content}")

    # Save/load index (persist for later use)
    # vectorstore.save_local("faiss_index")
    # loaded_store = FAISS.load_local("faiss_index", embeddings)

    return vectorstore


# =============================================================================
# 5. RETRIEVAL CHAINS (Connect retriever to LLM)
# =============================================================================
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import ChatOpenAI


def retrieval_chain_example():
    """Connect a vector store to an LLM -- the core RAG pattern.
    User asks a question -> retrieve relevant docs -> LLM answers using docs."""
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    # Build knowledge base
    knowledge = [
        Document(page_content="Our API rate limit is 100 requests per minute per user."),
        Document(page_content="Authentication uses JWT tokens with 24-hour expiry."),
        Document(page_content="The /users endpoint supports GET, POST, PUT, DELETE."),
        Document(page_content="Pagination uses cursor-based pagination with 'next_cursor' field."),
        Document(page_content="Error responses follow RFC 7807 Problem Details format."),
        Document(page_content="WebSocket connections are available at ws://api.example.com/live."),
    ]

    vectorstore = Chroma.from_documents(knowledge, embeddings)
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

    # RAG prompt template
    prompt = ChatPromptTemplate.from_messages([
        ("system",
         "Answer the question based only on the following context. "
         "If the context doesn't contain the answer, say 'I don't have that information.'\n\n"
         "Context:\n{context}"),
        ("human", "{question}"),
    ])

    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)

    # Build the RAG chain using LCEL
    rag_chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    # Ask questions -- the LLM answers using retrieved context
    questions = [
        "What is the API rate limit?",
        "How does authentication work?",
        "What HTTP methods does the users endpoint support?",
    ]
    for q in questions:
        answer = rag_chain.invoke(q)
        print(f"Q: {q}\nA: {answer}\n")


# =============================================================================
# 6. FULL RAG PIPELINE (End-to-end example)
# =============================================================================

class SimpleRAGPipeline:
    """Complete RAG pipeline you can reuse.
    Like building a search-powered API endpoint in Express."""

    def __init__(self, model: str = "gpt-4o-mini"):
        self.embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        self.llm = ChatOpenAI(model=model, temperature=0)
        self.vectorstore = None
        self.chain = None

    def ingest(self, documents: list[Document], chunk_size: int = 500):
        """Load and index documents -- like seeding a database."""
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size, chunk_overlap=100
        )
        split_docs = splitter.split_documents(documents)
        print(f"Split into {len(split_docs)} chunks")

        self.vectorstore = Chroma.from_documents(split_docs, self.embeddings)
        self._build_chain()
        print("RAG pipeline ready!")

    def _build_chain(self):
        retriever = self.vectorstore.as_retriever(search_kwargs={"k": 4})

        prompt = ChatPromptTemplate.from_messages([
            ("system",
             "You are a helpful assistant. Answer using ONLY the provided context. "
             "Cite which parts of the context support your answer.\n\n"
             "Context:\n{context}"),
            ("human", "{question}"),
        ])

        def format_docs(docs):
            return "\n---\n".join(
                f"[Source: {d.metadata.get('source', 'unknown')}]\n{d.page_content}"
                for d in docs
            )

        self.chain = (
            {"context": retriever | format_docs, "question": RunnablePassthrough()}
            | prompt
            | self.llm
            | StrOutputParser()
        )

    def ask(self, question: str) -> str:
        if not self.chain:
            return "Pipeline not initialized. Call ingest() first."
        return self.chain.invoke(question)

    def search(self, query: str, k: int = 3) -> list[Document]:
        """Search without LLM -- just retrieve relevant documents."""
        if not self.vectorstore:
            return []
        return self.vectorstore.similarity_search(query, k=k)


# =============================================================================
# PRACTICE EXERCISES
# =============================================================================
if __name__ == "__main__":
    print("=" * 60)
    print("RAG FUNDAMENTALS -- EXAMPLES")
    print("=" * 60)

    # These work without API key
    print("\n--- Document Loading ---")
    docs = load_text_file()
    manual_docs = create_manual_documents()

    print("\n--- Text Splitting ---")
    split_docs = splitting_example()

    # Cleanup
    if os.path.exists("sample_doc.txt"):
        os.remove("sample_doc.txt")

    if not os.environ.get("OPENAI_API_KEY"):
        print("\nNo OPENAI_API_KEY found. Set it to run embedding/search examples.")
        print("\nRAG pipeline steps:")
        print("  1. Load documents (TextLoader, PyPDFLoader, WebBaseLoader)")
        print("  2. Split into chunks (RecursiveCharacterTextSplitter)")
        print("  3. Create embeddings (OpenAIEmbeddings)")
        print("  4. Store in vector DB (Chroma, FAISS)")
        print("  5. Build retrieval chain (retriever | prompt | LLM)")
        print("  6. Query: user question -> retrieve docs -> LLM answers")
    else:
        print("\n--- Vector Store (Chroma) ---")
        vector_store_chroma()

        print("\n--- Vector Store (FAISS) ---")
        vector_store_faiss()

        print("\n--- RAG Chain ---")
        retrieval_chain_example()

        print("\n--- Full Pipeline ---")
        rag = SimpleRAGPipeline()
        docs_to_ingest = [
            Document(page_content="Python 3.12 introduced better error messages.", metadata={"source": "changelog"}),
            Document(page_content="The match statement was added in Python 3.10.", metadata={"source": "changelog"}),
            Document(page_content="F-strings support = for debugging in 3.8+.", metadata={"source": "tips"}),
        ]
        rag.ingest(docs_to_ingest)
        print(rag.ask("What was added in Python 3.10?"))

    print("\n--- Practice Challenges ---")
    print("1. Build a RAG pipeline that ingests your project's README files")
    print("2. Create a Q&A bot over a PDF document (e.g., API documentation)")
    print("3. Compare Chroma vs FAISS search results on the same dataset")
    print("4. Add metadata filtering to only search specific document categories")
