"""
Module 04 - Lesson 03: Database Automation with SQLAlchemy & PyMongo
====================================================================
You already know MongoDB from your MERN stack. This lesson adds SQL
via SQLAlchemy and shows how to connect AI pipelines to databases.

Think of SQLAlchemy ORM as Mongoose for SQL databases.
PyMongo is the low-level MongoDB driver (like the native Node driver).

Prerequisites: pip install sqlalchemy pymongo openai
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, text
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime
import json

# =============================================================================
# 1. SQLAlchemy SETUP - Like Mongoose but for SQL
# =============================================================================

# This is like mongoose.Schema + mongoose.model combined
Base = declarative_base()


class User(Base):
    """
    SQLAlchemy model. Compare to your Mongoose schema:

    Mongoose:
        const UserSchema = new Schema({ name: String, email: String })
        const User = mongoose.model('User', UserSchema)

    SQLAlchemy:
        class User(Base):
            __tablename__ = 'users'
            id = Column(Integer, primary_key=True)  # Auto _id equivalent
            name = Column(String)
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(200), unique=True, nullable=False)
    role = Column(String(50), default="viewer")
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship - like Mongoose populate()
    tasks = relationship("Task", back_populates="owner")

    def __repr__(self):
        return f"<User(id={self.id}, name='{self.name}', role='{self.role}')>"

    def to_dict(self):
        return {"id": self.id, "name": self.name, "email": self.email, "role": self.role}


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    status = Column(String(20), default="pending")
    priority = Column(Integer, default=1)
    user_id = Column(Integer, ForeignKey("users.id"))

    owner = relationship("User", back_populates="tasks")

    def __repr__(self):
        return f"<Task(id={self.id}, title='{self.title}', status='{self.status}')>"


def setup_sql_database():
    """
    Create engine + tables. Like mongoose.connect() + model creation.
    Using SQLite for simplicity (no server needed), but same API for Postgres/MySQL.
    """
    # sqlite:///file.db  |  postgresql://user:pass@host/db  |  mysql://...
    engine = create_engine("sqlite:///automation.db", echo=False)
    Base.metadata.create_all(engine)  # Like mongoose auto-index creation
    Session = sessionmaker(bind=engine)
    return Session()


# =============================================================================
# 2. CRUD OPERATIONS - Same patterns you know from Mongoose
# =============================================================================

def sql_crud_demo():
    """CRUD with SQLAlchemy. Parallel to Mongoose methods you already use."""
    session = setup_sql_database()

    # --- CREATE ---
    # Mongoose: await User.create({ name: 'Alice', email: 'alice@co.com' })
    alice = User(name="Alice", email="alice@co.com", role="admin")
    bob = User(name="Bob", email="bob@co.com", role="editor")
    session.add(alice)
    session.add(bob)
    session.commit()  # Like save() in Mongoose
    print(f"Created: {alice}, {bob}")

    # Bulk insert - like Model.insertMany()
    users = [
        User(name="Carol", email="carol@co.com", role="viewer"),
        User(name="Dave", email="dave@co.com", role="editor"),
    ]
    session.add_all(users)
    session.commit()

    # Add tasks with relationships
    task1 = Task(title="Review PR #42", status="pending", priority=2, user_id=alice.id)
    task2 = Task(title="Deploy v2.0", status="in_progress", priority=3, user_id=alice.id)
    task3 = Task(title="Write docs", status="pending", priority=1, user_id=bob.id)
    session.add_all([task1, task2, task3])
    session.commit()

    # --- READ ---
    # Mongoose: await User.find({})
    all_users = session.query(User).all()
    print(f"\nAll users: {all_users}")

    # Mongoose: await User.findOne({ email: 'alice@co.com' })
    alice = session.query(User).filter_by(email="alice@co.com").first()
    print(f"Found Alice: {alice}")

    # Mongoose: await User.find({ role: 'editor' }).sort({ name: 1 })
    editors = session.query(User).filter(User.role == "editor").order_by(User.name).all()
    print(f"Editors: {editors}")

    # Populate equivalent - access relationship
    alice_tasks = alice.tasks  # Lazy loaded, like .populate('tasks')
    print(f"Alice's tasks: {alice_tasks}")

    # --- UPDATE ---
    # Mongoose: await User.findByIdAndUpdate(id, { role: 'admin' })
    bob = session.query(User).filter_by(name="Bob").first()
    bob.role = "admin"
    session.commit()
    print(f"\nUpdated Bob: {bob}")

    # --- DELETE ---
    # Mongoose: await User.findByIdAndDelete(id)
    carol = session.query(User).filter_by(name="Carol").first()
    if carol:
        session.delete(carol)
        session.commit()
        print(f"Deleted Carol")

    # Raw SQL when needed - like mongoose.connection.db.collection().aggregate()
    result = session.execute(text(
        "SELECT role, COUNT(*) as count, AVG(id) FROM users GROUP BY role"
    ))
    print(f"\nRaw SQL results:")
    for row in result:
        print(f"  {row}")

    session.close()


# =============================================================================
# 3. PYMONGO - You already know this from your MERN stack
# =============================================================================

def pymongo_demo():
    """
    pymongo is the Python equivalent of the Node.js MongoDB driver.
    The API is almost identical - you'll feel right at home.

    Requires: MongoDB running locally or Atlas connection string.
    """
    from pymongo import MongoClient

    # Node: const client = new MongoClient('mongodb://localhost:27017')
    client = MongoClient("mongodb://localhost:27017")
    db = client["ai_automation"]     # Like client.db('ai_automation')
    collection = db["documents"]     # Like db.collection('documents')

    # --- INSERT ---
    # Node: await collection.insertOne({ title: 'Doc 1', ... })
    doc = {
        "title": "AI Summary Report",
        "content": "Analysis of Q4 performance...",
        "tags": ["ai", "report", "q4"],
        "metadata": {"author": "pipeline", "model": "gpt-4", "tokens": 1500},
        "created_at": datetime.utcnow(),
    }
    result = collection.insert_one(doc)
    print(f"Inserted: {result.inserted_id}")

    # insertMany - same as Node
    docs = [
        {"title": f"Batch Doc {i}", "score": i * 10, "tags": ["batch"]}
        for i in range(1, 6)
    ]
    result = collection.insert_many(docs)
    print(f"Inserted {len(result.inserted_ids)} docs")

    # --- FIND ---
    # Exact same query syntax as Node driver
    all_docs = list(collection.find({"tags": "batch"}).sort("score", -1).limit(3))
    print(f"\nTop 3 batch docs:")
    for d in all_docs:
        print(f"  {d['title']}: score={d['score']}")

    # --- UPDATE ---
    # Same $set, $inc, $push operators
    collection.update_one(
        {"title": "Batch Doc 1"},
        {"$set": {"reviewed": True}, "$inc": {"score": 5}}
    )

    # --- AGGREGATE ---
    # Same pipeline syntax you use in Mongoose/Node
    pipeline = [
        {"$match": {"tags": "batch"}},
        {"$group": {"_id": None, "avg_score": {"$avg": "$score"}, "count": {"$sum": 1}}},
    ]
    results = list(collection.aggregate(pipeline))
    print(f"\nAggregation: {results}")

    # Cleanup
    collection.drop()
    client.close()


# =============================================================================
# 4. CONNECTING AI PIPELINES TO DATABASES
# =============================================================================

def ai_pipeline_with_database():
    """
    Store AI-generated content in a database. This is the pattern you'll
    use in production: scrape -> AI process -> store -> serve via API.
    """
    session = setup_sql_database()

    # Simulating AI processing (replace with real OpenAI calls)
    documents = [
        {"title": "Company Report Q4", "raw_text": "Revenue grew 15% year over year..."},
        {"title": "Product Roadmap", "raw_text": "We plan to launch 3 new features..."},
        {"title": "Customer Feedback", "raw_text": "Users report issues with loading..."},
    ]

    def mock_ai_summarize(text: str) -> dict:
        """Simulates an AI call. Replace with real OpenAI/Anthropic call."""
        return {
            "summary": f"AI Summary: {text[:50]}...",
            "sentiment": "positive" if "grew" in text else "neutral",
            "key_points": ["point 1", "point 2"],
        }

    # Process and store
    results = []
    for doc in documents:
        ai_result = mock_ai_summarize(doc["raw_text"])
        results.append({
            "title": doc["title"],
            "original": doc["raw_text"],
            "summary": ai_result["summary"],
            "sentiment": ai_result["sentiment"],
            "key_points": json.dumps(ai_result["key_points"]),
        })

    print("AI Pipeline Results:")
    for r in results:
        print(f"  [{r['sentiment']:>8s}] {r['title']}: {r['summary'][:60]}")

    session.close()
    return results


def vector_search_pattern():
    """
    Pattern for storing and searching embeddings.
    This is how RAG (Retrieval Augmented Generation) works under the hood.

    In production, use pgvector (Postgres) or a dedicated vector DB.
    This shows the concept with a simple cosine similarity approach.
    """
    import math

    def cosine_similarity(a: list[float], b: list[float]) -> float:
        dot = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x * x for x in a))
        norm_b = math.sqrt(sum(x * x for x in b))
        return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0

    # Simulated embeddings (in production, call OpenAI embeddings API)
    documents = [
        {"text": "Python is great for automation", "embedding": [0.8, 0.1, 0.9, 0.2]},
        {"text": "JavaScript runs in the browser", "embedding": [0.1, 0.9, 0.2, 0.8]},
        {"text": "AI agents automate workflows", "embedding": [0.7, 0.2, 0.8, 0.3]},
        {"text": "React components use JSX syntax", "embedding": [0.2, 0.8, 0.1, 0.9]},
    ]

    query_embedding = [0.75, 0.15, 0.85, 0.25]  # "automation with Python"

    # Search by similarity
    scored = []
    for doc in documents:
        score = cosine_similarity(query_embedding, doc["embedding"])
        scored.append((score, doc["text"]))

    scored.sort(reverse=True)
    print("\nVector search results (most similar first):")
    for score, text in scored:
        print(f"  {score:.3f} - {text}")


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("DATABASE AUTOMATION")
    print("=" * 60)

    print("\n--- SQLAlchemy CRUD ---")
    sql_crud_demo()

    print("\n--- PyMongo Demo ---")
    print("(Requires MongoDB running locally - uncomment to run)")
    # pymongo_demo()

    print("\n--- AI Pipeline with Database ---")
    ai_pipeline_with_database()

    print("\n--- Vector Search Pattern ---")
    vector_search_pattern()

    # =========================================================================
    # PRACTICE EXERCISES
    # =========================================================================
    print("\n" + "=" * 60)
    print("PRACTICE EXERCISES")
    print("=" * 60)
    print("""
    1. Create a SQLAlchemy model for a blog (Posts, Comments, Authors).
       Implement full CRUD. Compare the code to your Mongoose models.

    2. Build a scraping pipeline that stores results in SQLite:
       scrape books.toscrape.com -> clean with pandas -> store in DB.

    3. Using PyMongo, create a document store for AI-generated summaries.
       Add text search index, implement search functionality.

    4. Build a simple RAG pipeline: store documents with embeddings in
       MongoDB, query by similarity, pass context to an AI model.

    5. Create a migration script that reads from MongoDB (your existing
       data) and writes to PostgreSQL (new system). Handle data mapping.
    """)
