"""
Module 08 - Lesson 02: Vector Databases Deep Dive
==================================================

Vector databases store EMBEDDINGS -- numerical representations of text.
They let you find "similar" content, which is the backbone of RAG.

MERN analogy:
- MongoDB stores documents as JSON -> Vector DB stores documents as numbers
- MongoDB text search: exact/fuzzy word matching
- Vector search: MEANING-based matching ("happy" finds "joyful", "elated")

MongoDB: db.articles.find({ $text: { $search: "machine learning" } })
Vector DB: collection.query(embedding_of("teach me about ML"), n_results=5)

This lesson covers:
1. How embeddings work
2. Pinecone vs Weaviate vs ChromaDB comparison
3. Similarity search algorithms
4. Hybrid search (combine vector + keyword)
5. Metadata filtering
6. Production RAG patterns
"""

import os
import json
import time
import math
import hashlib
from typing import Optional
from dataclasses import dataclass, field

# In production: pip install chromadb openai numpy pinecone-client
# import chromadb
# import openai
# import numpy as np


# =============================================================================
# SECTION 1: EMBEDDINGS THEORY
# =============================================================================

def explain_embeddings():
    """
    What are embeddings?

    An embedding turns text into a list of numbers (a "vector").
    Similar meanings -> similar numbers -> close in "vector space".

    Analogy: GPS coordinates.
    - "New York" -> [40.7, -74.0]
    - "Manhattan" -> [40.8, -73.9]  (close!)
    - "Tokyo" -> [35.7, 139.7]     (far away)

    Same idea, but with 1536 dimensions instead of 2.
    """

    # Simplified 3D embedding example
    # Real embeddings have 1536 dimensions (text-embedding-3-small)
    sample_embeddings = {
        "I love programming": [0.8, 0.2, 0.9],
        "Coding is my passion": [0.75, 0.25, 0.85],    # Similar meaning -> similar numbers
        "The weather is nice": [0.1, 0.9, 0.3],         # Different meaning -> different numbers
        "I enjoy writing code": [0.78, 0.22, 0.88],     # Similar to programming
        "It's sunny outside": [0.12, 0.88, 0.28],       # Similar to weather
    }

    print("=== Simplified Embeddings (3D) ===")
    for text, emb in sample_embeddings.items():
        print(f"  '{text}' -> {emb}")

    return sample_embeddings


def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    """
    Calculate cosine similarity between two vectors.
    This is HOW vector databases find similar content.

    Returns: -1 (opposite) to 1 (identical)

    Formula: cos(theta) = (A . B) / (|A| * |B|)

    You don't need to implement this yourself -- vector DBs do it.
    But understanding it helps debug similarity issues.
    """
    dot_product = sum(a * b for a, b in zip(vec_a, vec_b))
    magnitude_a = math.sqrt(sum(a ** 2 for a in vec_a))
    magnitude_b = math.sqrt(sum(b ** 2 for b in vec_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


def demo_similarity_search():
    """Demonstrate how vector similarity search works."""
    embeddings = explain_embeddings()

    query = "I love programming"
    query_vec = embeddings[query]

    print(f"\n=== Similarity Search ===")
    print(f"Query: '{query}'")
    print(f"Query vector: {query_vec}")
    print()

    results = []
    for text, vec in embeddings.items():
        if text == query:
            continue
        similarity = cosine_similarity(query_vec, vec)
        results.append((text, similarity))

    # Sort by similarity (highest first) -- this is what vector DBs do
    results.sort(key=lambda x: x[1], reverse=True)

    print("Results (most similar first):")
    for text, score in results:
        bar = "#" * int(score * 20)
        print(f"  {score:.4f} {bar} '{text}'")

    return results


# =============================================================================
# SECTION 2: VECTOR DATABASE COMPARISON
# =============================================================================

COMPARISON_TABLE = """
Vector Database Comparison
===========================

Feature          | ChromaDB        | Pinecone        | Weaviate
-----------------|-----------------|-----------------|------------------
Type             | Embedded/Client | Cloud-managed   | Self-hosted/Cloud
Setup            | pip install     | API key         | Docker/Cloud
Free Tier        | Unlimited local | 100K vectors    | Open source
Scaling          | Single machine  | Auto-scales     | Kubernetes
Best For         | Prototyping,    | Production,     | Production,
                 | small projects  | zero-ops        | full control
Persistence      | Local disk      | Cloud           | Multiple backends
Filtering        | Basic metadata  | Rich metadata   | GraphQL-like
Hosting          | Your server     | Pinecone cloud  | Self or cloud
Pricing          | Free (OSS)      | $0.33/1M reads  | Free (OSS)
Node.js SDK      | No              | Yes             | Yes
Python SDK       | Yes             | Yes             | Yes
Max Dimensions   | Any             | 20,000          | 65,535

Recommendation:
- Learning/Prototyping: ChromaDB (zero setup, runs locally)
- Production (no ops): Pinecone (managed, reliable, easy)
- Production (control): Weaviate (self-hosted, powerful queries)
"""


# =============================================================================
# SECTION 3: CHROMADB -- In-Depth
# =============================================================================

class ChromaDBDemo:
    """
    ChromaDB is the SQLite of vector databases.
    No server needed, just pip install and go.
    Perfect for learning and prototyping.
    """

    def __init__(self):
        # Simulated in-memory store
        self.collections = {}

    def create_collection(self, name: str) -> dict:
        """
        Like creating a MongoDB collection:
        db.createCollection('articles')

        ChromaDB equivalent:
        client = chromadb.Client()
        collection = client.create_collection("articles")
        """
        self.collections[name] = {
            "documents": [],
            "embeddings": [],
            "metadatas": [],
            "ids": [],
        }
        print(f"Created collection: {name}")
        return self.collections[name]

    def add_documents(
        self,
        collection_name: str,
        documents: list[str],
        metadatas: list[dict] = None,
        ids: list[str] = None,
    ):
        """
        Add documents to the collection.

        Real ChromaDB code:
            collection.add(
                documents=["doc1", "doc2"],
                metadatas=[{"source": "wiki"}, {"source": "blog"}],
                ids=["id1", "id2"],
            )

        ChromaDB auto-generates embeddings using its default model.
        Or you can provide your own embeddings.
        """
        coll = self.collections.get(collection_name)
        if not coll:
            raise ValueError(f"Collection {collection_name} not found")

        if not ids:
            ids = [f"doc_{hashlib.md5(d.encode()).hexdigest()[:8]}" for d in documents]
        if not metadatas:
            metadatas = [{}] * len(documents)

        # Simulate embedding generation (real: uses sentence-transformers)
        embeddings = []
        for doc in documents:
            # Fake embedding based on word hashes
            words = doc.lower().split()
            emb = [0.0] * 8  # Simplified 8-dim
            for word in words:
                h = int(hashlib.md5(word.encode()).hexdigest()[:8], 16)
                for i in range(8):
                    emb[i] += (h >> (i * 4) & 0xF) / 15.0
            # Normalize
            mag = math.sqrt(sum(x**2 for x in emb))
            emb = [x / mag if mag > 0 else 0 for x in emb]
            embeddings.append(emb)

        coll["documents"].extend(documents)
        coll["embeddings"].extend(embeddings)
        coll["metadatas"].extend(metadatas)
        coll["ids"].extend(ids)

        print(f"Added {len(documents)} documents to {collection_name}")

    def query(
        self,
        collection_name: str,
        query_text: str,
        n_results: int = 3,
        where: dict = None,
    ) -> dict:
        """
        Query the collection for similar documents.

        Real ChromaDB code:
            results = collection.query(
                query_texts=["What is machine learning?"],
                n_results=3,
                where={"source": "textbook"},        # Metadata filter
                where_document={"$contains": "neural"}, # Text filter
            )

        This is like MongoDB's find() but based on MEANING, not exact match.
        """
        coll = self.collections.get(collection_name)
        if not coll:
            raise ValueError(f"Collection {collection_name} not found")

        # Generate query embedding
        words = query_text.lower().split()
        query_emb = [0.0] * 8
        for word in words:
            h = int(hashlib.md5(word.encode()).hexdigest()[:8], 16)
            for i in range(8):
                query_emb[i] += (h >> (i * 4) & 0xF) / 15.0
        mag = math.sqrt(sum(x**2 for x in query_emb))
        query_emb = [x / mag if mag > 0 else 0 for x in query_emb]

        # Calculate similarity to all documents
        scores = []
        for i, doc_emb in enumerate(coll["embeddings"]):
            # Apply metadata filter
            if where:
                metadata = coll["metadatas"][i]
                match = all(metadata.get(k) == v for k, v in where.items())
                if not match:
                    continue

            similarity = cosine_similarity(query_emb, doc_emb)
            scores.append((i, similarity))

        # Sort by similarity
        scores.sort(key=lambda x: x[1], reverse=True)
        top_results = scores[:n_results]

        results = {
            "ids": [[coll["ids"][i] for i, _ in top_results]],
            "documents": [[coll["documents"][i] for i, _ in top_results]],
            "metadatas": [[coll["metadatas"][i] for i, _ in top_results]],
            "distances": [[round(1 - score, 4) for _, score in top_results]],
        }

        return results


# =============================================================================
# SECTION 4: PINECONE -- Production Vector DB
# =============================================================================

PINECONE_EXAMPLE = '''
# Pinecone -- Managed vector database (like MongoDB Atlas but for vectors)
# pip install pinecone-client openai

import pinecone
import openai

# Initialize (like connecting to MongoDB Atlas)
pc = pinecone.Pinecone(api_key=os.environ["PINECONE_API_KEY"])

# Create index (like creating a MongoDB collection with indexes)
pc.create_index(
    name="articles",
    dimension=1536,              # Must match your embedding model
    metric="cosine",             # cosine, euclidean, or dotproduct
    spec=pinecone.ServerlessSpec(
        cloud="aws",
        region="us-east-1",
    ),
)

index = pc.Index("articles")

# Generate embedding with OpenAI
client = openai.OpenAI()

def get_embedding(text: str) -> list[float]:
    """Get embedding vector from OpenAI."""
    response = client.embeddings.create(
        input=text,
        model="text-embedding-3-small",  # 1536 dimensions, $0.02/1M tokens
    )
    return response.data[0].embedding

# Upsert documents (like MongoDB insertMany)
documents = [
    {"id": "doc1", "text": "Python is great for AI", "source": "blog"},
    {"id": "doc2", "text": "JavaScript powers the web", "source": "tutorial"},
    {"id": "doc3", "text": "Machine learning with Python", "source": "book"},
]

vectors = []
for doc in documents:
    embedding = get_embedding(doc["text"])
    vectors.append({
        "id": doc["id"],
        "values": embedding,
        "metadata": {"text": doc["text"], "source": doc["source"]},
    })

index.upsert(vectors=vectors)

# Query (like MongoDB find but semantic)
query = "teach me about artificial intelligence"
query_embedding = get_embedding(query)

results = index.query(
    vector=query_embedding,
    top_k=3,                      # Like MongoDB limit(3)
    include_metadata=True,
    filter={"source": "book"},    # Metadata filter (like MongoDB query)
)

for match in results.matches:
    print(f"Score: {match.score:.4f} | {match.metadata['text']}")
'''


# =============================================================================
# SECTION 5: WEAVIATE -- Self-Hosted Power
# =============================================================================

WEAVIATE_EXAMPLE = '''
# Weaviate -- Self-hosted or cloud vector database
# pip install weaviate-client

import weaviate
import weaviate.classes as wvc

# Connect (self-hosted via Docker or Weaviate Cloud)
client = weaviate.connect_to_local()  # or connect_to_wcs() for cloud

# Create collection (schema-based, like Mongoose models)
articles = client.collections.create(
    name="Article",
    vectorizer_config=wvc.config.Configure.Vectorizer.text2vec_openai(),
    properties=[
        wvc.config.Property(name="title", data_type=wvc.config.DataType.TEXT),
        wvc.config.Property(name="content", data_type=wvc.config.DataType.TEXT),
        wvc.config.Property(name="category", data_type=wvc.config.DataType.TEXT),
    ],
)

# Insert (Weaviate auto-generates embeddings from text!)
articles = client.collections.get("Article")
articles.data.insert_many([
    {"title": "Intro to AI", "content": "AI is transforming...", "category": "tech"},
    {"title": "Web Dev 2024", "content": "React and Next.js...", "category": "web"},
])

# Query -- GraphQL-like syntax (feels familiar from Apollo/GraphQL in MERN)
response = articles.query.near_text(
    query="machine learning basics",
    limit=3,
    filters=wvc.query.Filter.by_property("category").equal("tech"),
    return_metadata=wvc.query.MetadataQuery(distance=True),
)

for obj in response.objects:
    print(f"{obj.properties['title']} (distance: {obj.metadata.distance:.4f})")

client.close()
'''


# =============================================================================
# SECTION 6: HYBRID SEARCH (Vector + Keyword)
# =============================================================================

class HybridSearchEngine:
    """
    Hybrid search combines:
    1. Vector search (semantic meaning) -- "finds conceptually similar"
    2. Keyword search (BM25/TF-IDF) -- "finds exact word matches"

    Why both?
    - Vector alone misses: specific names, IDs, exact phrases
    - Keyword alone misses: synonyms, paraphrasing, concepts

    Think of it like: MongoDB text search + vector search combined.
    """

    def __init__(self):
        self.documents = []

    def add_document(self, doc_id: str, text: str, metadata: dict = None):
        """Add a document to the search index."""
        # Pre-compute keyword index (simplified TF-IDF)
        words = text.lower().split()
        word_freq = {}
        for word in words:
            word = word.strip(".,!?;:'\"")
            word_freq[word] = word_freq.get(word, 0) + 1

        # Simulate embedding
        emb = [0.0] * 8
        for word in words:
            h = int(hashlib.md5(word.encode()).hexdigest()[:8], 16)
            for i in range(8):
                emb[i] += (h >> (i * 4) & 0xF) / 15.0
        mag = math.sqrt(sum(x**2 for x in emb))
        emb = [x / mag if mag > 0 else 0 for x in emb]

        self.documents.append({
            "id": doc_id,
            "text": text,
            "metadata": metadata or {},
            "word_freq": word_freq,
            "embedding": emb,
        })

    def keyword_search(self, query: str, top_k: int = 5) -> list[tuple]:
        """
        BM25-style keyword search.
        Like MongoDB $text search -- finds exact word matches.
        """
        query_words = set(query.lower().split())
        scores = []

        for doc in self.documents:
            score = 0
            for word in query_words:
                word = word.strip(".,!?;:'\"")
                score += doc["word_freq"].get(word, 0)
            scores.append((doc["id"], score, doc["text"]))

        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]

    def vector_search(self, query: str, top_k: int = 5) -> list[tuple]:
        """
        Semantic vector search.
        Finds conceptually similar documents, even without word overlap.
        """
        words = query.lower().split()
        query_emb = [0.0] * 8
        for word in words:
            h = int(hashlib.md5(word.encode()).hexdigest()[:8], 16)
            for i in range(8):
                query_emb[i] += (h >> (i * 4) & 0xF) / 15.0
        mag = math.sqrt(sum(x**2 for x in query_emb))
        query_emb = [x / mag if mag > 0 else 0 for x in query_emb]

        scores = []
        for doc in self.documents:
            similarity = cosine_similarity(query_emb, doc["embedding"])
            scores.append((doc["id"], similarity, doc["text"]))

        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]

    def hybrid_search(
        self,
        query: str,
        top_k: int = 5,
        alpha: float = 0.5,
    ) -> list[dict]:
        """
        Combine vector + keyword search with weighted scoring.

        alpha controls the balance:
        - alpha=1.0 -> pure vector search
        - alpha=0.0 -> pure keyword search
        - alpha=0.5 -> equal weight (usually best)

        This is what production RAG systems use.
        """
        keyword_results = self.keyword_search(query, top_k=top_k * 2)
        vector_results = self.vector_search(query, top_k=top_k * 2)

        # Normalize scores to 0-1 range
        def normalize(results):
            if not results:
                return {}
            max_score = max(r[1] for r in results) or 1
            return {r[0]: r[1] / max_score for r in results}

        keyword_scores = normalize(keyword_results)
        vector_scores = normalize(vector_results)

        # Combine scores
        all_ids = set(keyword_scores.keys()) | set(vector_scores.keys())
        combined = []

        for doc_id in all_ids:
            k_score = keyword_scores.get(doc_id, 0)
            v_score = vector_scores.get(doc_id, 0)
            hybrid_score = alpha * v_score + (1 - alpha) * k_score

            doc = next((d for d in self.documents if d["id"] == doc_id), None)
            combined.append({
                "id": doc_id,
                "text": doc["text"] if doc else "",
                "hybrid_score": round(hybrid_score, 4),
                "vector_score": round(v_score, 4),
                "keyword_score": round(k_score, 4),
            })

        combined.sort(key=lambda x: x["hybrid_score"], reverse=True)
        return combined[:top_k]


# =============================================================================
# SECTION 7: METADATA FILTERING
# =============================================================================

METADATA_FILTERING_EXAMPLES = """
Metadata Filtering -- Like MongoDB Query Operators
====================================================

ChromaDB:
    collection.query(
        query_texts=["AI applications"],
        where={
            "$and": [
                {"category": {"$eq": "technology"}},
                {"year": {"$gte": 2023}},
                {"source": {"$in": ["arxiv", "nature"]}},
            ]
        },
    )

Pinecone:
    index.query(
        vector=embedding,
        filter={
            "category": {"$eq": "technology"},
            "year": {"$gte": 2023},
            "$or": [
                {"source": "arxiv"},
                {"source": "nature"},
            ],
        },
    )

Weaviate:
    collection.query.near_text(
        query="AI applications",
        filters=(
            wvc.query.Filter.by_property("category").equal("technology")
            & wvc.query.Filter.by_property("year").greater_or_equal(2023)
        ),
    )

MongoDB equivalent (for comparison):
    db.articles.find({
        $and: [
            { category: "technology" },
            { year: { $gte: 2023 } },
            { source: { $in: ["arxiv", "nature"] } },
        ]
    })

Notice: Same concepts! $eq, $gte, $in, $and, $or all work similarly.
"""


# =============================================================================
# SECTION 8: PRODUCTION RAG PATTERNS
# =============================================================================

class ProductionRAGPipeline:
    """
    Production-ready RAG (Retrieval Augmented Generation) patterns.

    This is the real deal -- what you'd deploy in production.
    Combines: chunking, embedding, retrieval, reranking, generation.
    """

    def __init__(self):
        self.search_engine = HybridSearchEngine()
        self.chunk_size = 500
        self.chunk_overlap = 50

    def chunk_document(self, text: str, source: str = "") -> list[dict]:
        """
        Split documents into chunks for embedding.

        Why chunk?
        - Embeddings work best on focused content (not 10-page documents)
        - Smaller chunks = more precise retrieval
        - Typical: 200-1000 characters per chunk

        Like splitting a MongoDB document into subdocuments for better indexing.
        """
        words = text.split()
        chunks = []
        chunk_words = self.chunk_size  # words per chunk
        overlap_words = self.chunk_overlap

        for i in range(0, len(words), chunk_words - overlap_words):
            chunk_text = " ".join(words[i:i + chunk_words])
            if len(chunk_text.strip()) < 20:  # Skip tiny fragments
                continue
            chunks.append({
                "text": chunk_text,
                "source": source,
                "chunk_index": len(chunks),
                "char_start": len(" ".join(words[:i])),
            })

        return chunks

    def ingest_document(self, text: str, metadata: dict = None):
        """
        Full ingestion pipeline:
        1. Chunk the document
        2. Generate embeddings (handled by search engine)
        3. Store in vector DB
        """
        metadata = metadata or {}
        source = metadata.get("source", "unknown")
        chunks = self.chunk_document(text, source)

        for chunk in chunks:
            full_metadata = {**metadata, **chunk}
            del full_metadata["text"]
            self.search_engine.add_document(
                doc_id=f"{source}_chunk_{chunk['chunk_index']}",
                text=chunk["text"],
                metadata=full_metadata,
            )

        print(f"Ingested '{source}': {len(chunks)} chunks")
        return chunks

    def retrieve_and_generate(
        self,
        query: str,
        top_k: int = 3,
        alpha: float = 0.5,
    ) -> dict:
        """
        Full RAG pipeline:
        1. Retrieve relevant chunks (hybrid search)
        2. Rerank results (optional but recommended)
        3. Build context from top chunks
        4. Generate answer with LLM

        This is what ChatGPT with browsing, Perplexity, etc. do under the hood.
        """

        # Step 1: Retrieve
        results = self.search_engine.hybrid_search(query, top_k=top_k, alpha=alpha)

        # Step 2: Build context
        context_parts = []
        sources = []
        for i, result in enumerate(results):
            context_parts.append(f"[Source {i+1}] {result['text']}")
            sources.append({
                "id": result["id"],
                "score": result["hybrid_score"],
            })

        context = "\n\n".join(context_parts)

        # Step 3: Generate (in production, this calls OpenAI)
        prompt = f"""Answer the question based on the following context.
If the context doesn't contain enough information, say so.
Always cite your sources using [Source N] format.

Context:
{context}

Question: {query}

Answer:"""

        # Mock LLM response
        answer = f"Based on the retrieved context about '{query}', " \
                 f"here is a synthesized answer from {len(results)} sources. [Source 1]"

        return {
            "query": query,
            "answer": answer,
            "sources": sources,
            "context_used": context[:500] + "..." if len(context) > 500 else context,
            "retrieval_method": "hybrid",
            "alpha": alpha,
        }


# =============================================================================
# SECTION 9: EMBEDDING MODEL COMPARISON
# =============================================================================

EMBEDDING_MODELS = """
Embedding Model Comparison
===========================

Model                          | Dimensions | Cost/1M tokens | Best For
-------------------------------|------------|----------------|------------------
text-embedding-3-small (OpenAI)| 1536       | $0.02          | General purpose, cheap
text-embedding-3-large (OpenAI)| 3072       | $0.13          | High accuracy needed
all-MiniLM-L6-v2 (Local)      | 384        | Free           | Prototyping, privacy
nomic-embed-text (Local)       | 768        | Free           | Good quality, free
Cohere embed-v3                | 1024       | $0.10          | Multilingual
voyage-3 (Anthropic)           | 1024       | $0.06          | Code + text

Recommendation:
- Start with: text-embedding-3-small (cheap, good quality)
- Upgrade to: text-embedding-3-large (if accuracy matters)
- Free option: all-MiniLM-L6-v2 (runs locally, no API needed)
- Code search: voyage-3 (best for code embeddings)

IMPORTANT: Once you choose a model, you CANNOT switch without
re-embedding ALL your documents. The dimensions must match.
Like choosing a MongoDB schema -- changing later is expensive.
"""


# =============================================================================
# MAIN: Run all demos
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Vector Databases Deep Dive")
    print("=" * 60)

    # --- Demo 1: Embeddings and similarity ---
    print("\n--- Embeddings Theory ---")
    demo_similarity_search()

    # --- Demo 2: Database comparison ---
    print(COMPARISON_TABLE)

    # --- Demo 3: ChromaDB ---
    print("\n--- ChromaDB Demo ---")
    chroma = ChromaDBDemo()
    chroma.create_collection("articles")
    chroma.add_documents(
        collection_name="articles",
        documents=[
            "Python is widely used for machine learning and AI development",
            "JavaScript frameworks like React and Vue power modern web apps",
            "Deep learning models require GPUs for efficient training",
            "Node.js enables server-side JavaScript execution",
            "Natural language processing helps computers understand human text",
            "MongoDB is a popular NoSQL database for web applications",
            "Transfer learning allows reusing pretrained neural networks",
            "REST APIs connect frontend applications to backend services",
        ],
        metadatas=[
            {"topic": "ai", "level": "beginner"},
            {"topic": "web", "level": "beginner"},
            {"topic": "ai", "level": "advanced"},
            {"topic": "web", "level": "intermediate"},
            {"topic": "ai", "level": "intermediate"},
            {"topic": "web", "level": "beginner"},
            {"topic": "ai", "level": "advanced"},
            {"topic": "web", "level": "intermediate"},
        ],
    )

    # Query without filter
    print("\nQuery: 'artificial intelligence programming'")
    results = chroma.query("articles", "artificial intelligence programming", n_results=3)
    for doc, dist in zip(results["documents"][0], results["distances"][0]):
        print(f"  [{dist:.4f}] {doc[:60]}...")

    # Query with metadata filter
    print("\nQuery: 'programming' (filter: topic=web)")
    results = chroma.query(
        "articles",
        "programming",
        n_results=3,
        where={"topic": "web"},
    )
    for doc, dist in zip(results["documents"][0], results["distances"][0]):
        print(f"  [{dist:.4f}] {doc[:60]}...")

    # --- Demo 4: Hybrid Search ---
    print("\n--- Hybrid Search Demo ---")
    hybrid = HybridSearchEngine()

    docs = [
        ("d1", "Python machine learning scikit-learn tutorial", {"type": "tutorial"}),
        ("d2", "How to build REST APIs with Express.js and Node", {"type": "tutorial"}),
        ("d3", "Understanding neural networks and deep learning", {"type": "article"}),
        ("d4", "React hooks useEffect useState best practices", {"type": "tutorial"}),
        ("d5", "AI and machine learning for web developers guide", {"type": "guide"}),
        ("d6", "MongoDB aggregation pipeline performance tips", {"type": "article"}),
    ]

    for doc_id, text, meta in docs:
        hybrid.add_document(doc_id, text, meta)

    query = "machine learning for beginners"
    print(f"\nHybrid search: '{query}'")

    print("\n  Pure Keyword (alpha=0):")
    for r in hybrid.hybrid_search(query, top_k=3, alpha=0.0):
        print(f"    {r['hybrid_score']:.4f} | {r['text'][:50]}...")

    print("\n  Pure Vector (alpha=1):")
    for r in hybrid.hybrid_search(query, top_k=3, alpha=1.0):
        print(f"    {r['hybrid_score']:.4f} | {r['text'][:50]}...")

    print("\n  Hybrid (alpha=0.5):")
    for r in hybrid.hybrid_search(query, top_k=3, alpha=0.5):
        print(f"    {r['hybrid_score']:.4f} (v={r['vector_score']:.2f}, k={r['keyword_score']:.2f}) | {r['text'][:50]}...")

    # --- Demo 5: Production RAG Pipeline ---
    print("\n--- Production RAG Pipeline ---")
    rag = ProductionRAGPipeline()

    # Ingest some documents
    rag.ingest_document(
        "Machine learning is a subset of artificial intelligence that enables "
        "systems to learn and improve from experience without being explicitly "
        "programmed. It focuses on developing computer programs that can access "
        "data and use it to learn for themselves. The process begins with data "
        "observations to look for patterns in data and make better decisions.",
        metadata={"source": "ml-intro.pdf", "author": "Prof. Smith"},
    )

    rag.ingest_document(
        "Web development has evolved significantly with the rise of JavaScript "
        "frameworks. React, created by Facebook, introduced component-based "
        "architecture. Node.js brought JavaScript to the server side, enabling "
        "full-stack JavaScript development with the MERN stack.",
        metadata={"source": "webdev-guide.pdf", "author": "Jane Dev"},
    )

    # Query the RAG system
    result = rag.retrieve_and_generate("What is machine learning?")
    print(f"\nQuery: {result['query']}")
    print(f"Answer: {result['answer']}")
    print(f"Sources used: {len(result['sources'])}")
    for src in result["sources"]:
        print(f"  {src['id']}: score={src['score']}")

    # --- Metadata filtering reference ---
    print(METADATA_FILTERING_EXAMPLES)

    # --- Embedding models ---
    print(EMBEDDING_MODELS)

    print("\n" + "=" * 60)
    print("Key Takeaways:")
    print("=" * 60)
    print("""
    1. Embeddings turn text into numbers; similar text -> similar numbers
    2. ChromaDB for prototyping, Pinecone for easy production, Weaviate for control
    3. Hybrid search (vector + keyword) beats either alone
    4. Metadata filters work like MongoDB query operators
    5. Chunk size matters: 200-1000 chars, with overlap
    6. Choose your embedding model carefully -- switching requires re-embedding everything
    7. Production RAG = chunk -> embed -> store -> retrieve -> rerank -> generate
    8. Cache embeddings -- they're deterministic (same input = same output)
    """)
