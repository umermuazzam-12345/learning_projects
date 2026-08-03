"""
Module 05 - Lesson 02: API Automation with FastAPI
====================================================
FastAPI is Python's Express.js - but with automatic validation,
OpenAPI docs, and async support built in. You'll feel at home.

Express -> FastAPI mapping:
  app.get('/users')           -> @app.get('/users')
  req.body                    -> Pydantic model
  express.json() middleware   -> built-in
  Joi/Zod validation          -> Pydantic (automatic)
  Swagger UI                  -> automatic at /docs

Prerequisites: pip install fastapi uvicorn pydantic openai httpx
"""

from fastapi import FastAPI, HTTPException, Depends, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
import uvicorn

# =============================================================================
# 1. FASTAPI BASICS - Express.js but with superpowers
# =============================================================================

app = FastAPI(
    title="AI Automation API",
    description="REST API with AI integration",
    version="1.0.0",
)

# CORS middleware - like app.use(cors()) in Express
# You've done this a hundred times in Express. Same concept.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # Your React apps
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =============================================================================
# 2. PYDANTIC MODELS - Like Zod/Joi schemas, but also TypeScript interfaces
# =============================================================================

class DocumentCreate(BaseModel):
    """
    This is like a Zod schema + TypeScript interface combined.

    Zod equivalent:
        const DocumentSchema = z.object({
            title: z.string().min(1).max(200),
            content: z.string().min(10),
            tags: z.array(z.string()).optional().default([]),
        })
    """
    title: str = Field(..., min_length=1, max_length=200, description="Document title")
    content: str = Field(..., min_length=10, description="Document content")
    tags: list[str] = Field(default=[], description="Tags for categorization")
    priority: int = Field(default=1, ge=1, le=5, description="Priority 1-5")

    # Custom validator - like Zod .refine()
    @field_validator("tags")
    @classmethod
    def validate_tags(cls, v):
        return [tag.lower().strip() for tag in v]


class DocumentResponse(BaseModel):
    """Response model - controls what the API returns (like a DTO)."""
    id: int
    title: str
    content: str
    tags: list[str]
    priority: int
    summary: Optional[str] = None
    created_at: str


class SummarizeRequest(BaseModel):
    text: str = Field(..., min_length=20, description="Text to summarize")
    max_length: int = Field(default=100, ge=10, le=500)
    style: str = Field(default="concise", pattern="^(concise|detailed|bullet_points)$")


class SummarizeResponse(BaseModel):
    original_length: int
    summary: str
    style: str


# =============================================================================
# 3. IN-MEMORY STORE (replace with real DB in production)
# =============================================================================

documents_db: dict[int, dict] = {}
next_id = 1


# =============================================================================
# 4. REST ENDPOINTS - Exact same patterns as Express
# =============================================================================

# --- CREATE ---
# Express: app.post('/api/documents', async (req, res) => { ... })
@app.post("/api/documents", response_model=DocumentResponse, status_code=201)
async def create_document(doc: DocumentCreate):
    """Create a new document. Pydantic validates the body automatically."""
    global next_id

    document = {
        "id": next_id,
        "title": doc.title,
        "content": doc.content,
        "tags": doc.tags,
        "priority": doc.priority,
        "summary": None,
        "created_at": datetime.utcnow().isoformat(),
    }
    documents_db[next_id] = document
    next_id += 1

    return document


# --- READ ALL (with query params) ---
# Express: app.get('/api/documents', async (req, res) => { const { tag, limit } = req.query })
@app.get("/api/documents", response_model=list[DocumentResponse])
async def list_documents(
    tag: Optional[str] = Query(None, description="Filter by tag"),
    priority: Optional[int] = Query(None, ge=1, le=5),
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    """List documents with filtering and pagination."""
    results = list(documents_db.values())

    if tag:
        results = [d for d in results if tag.lower() in d["tags"]]
    if priority:
        results = [d for d in results if d["priority"] == priority]

    return results[offset: offset + limit]


# --- READ ONE ---
# Express: app.get('/api/documents/:id', async (req, res) => { const { id } = req.params })
@app.get("/api/documents/{doc_id}", response_model=DocumentResponse)
async def get_document(doc_id: int):
    """Get a single document by ID."""
    if doc_id not in documents_db:
        raise HTTPException(status_code=404, detail="Document not found")
    return documents_db[doc_id]


# --- UPDATE ---
# Express: app.put('/api/documents/:id', ...)
@app.put("/api/documents/{doc_id}", response_model=DocumentResponse)
async def update_document(doc_id: int, doc: DocumentCreate):
    if doc_id not in documents_db:
        raise HTTPException(status_code=404, detail="Document not found")

    documents_db[doc_id].update({
        "title": doc.title,
        "content": doc.content,
        "tags": doc.tags,
        "priority": doc.priority,
    })
    return documents_db[doc_id]


# --- DELETE ---
# Express: app.delete('/api/documents/:id', ...)
@app.delete("/api/documents/{doc_id}")
async def delete_document(doc_id: int):
    if doc_id not in documents_db:
        raise HTTPException(status_code=404, detail="Document not found")
    del documents_db[doc_id]
    return {"message": "Deleted", "id": doc_id}


# =============================================================================
# 5. MIDDLEWARE - Like Express middleware
# =============================================================================

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    Like: app.use((req, res, next) => { console.log(req.method, req.url); next(); })
    """
    start = datetime.utcnow()
    response = await call_next(request)
    duration = (datetime.utcnow() - start).total_seconds()
    print(f"{request.method} {request.url.path} -> {response.status_code} ({duration:.3f}s)")
    return response


# =============================================================================
# 6. DEPENDENCY INJECTION - Like Express middleware, but cleaner
# =============================================================================

async def verify_api_key(request: Request):
    """
    Like auth middleware in Express.
    Express: app.use(authMiddleware)
    FastAPI: Depends(verify_api_key)
    """
    api_key = request.headers.get("X-API-Key")
    if not api_key:
        raise HTTPException(status_code=401, detail="API key required")
    if api_key != "demo-key-12345":
        raise HTTPException(status_code=403, detail="Invalid API key")
    return api_key


@app.get("/api/admin/stats", dependencies=[Depends(verify_api_key)])
async def admin_stats():
    """Protected endpoint - requires valid API key."""
    return {
        "total_documents": len(documents_db),
        "by_priority": {
            p: len([d for d in documents_db.values() if d["priority"] == p])
            for p in range(1, 6)
        },
    }


# =============================================================================
# 7. AI-POWERED ENDPOINTS - The real magic
# =============================================================================

def mock_ai_summarize(text: str, max_length: int, style: str) -> str:
    """
    Mock AI summarization. Replace with real OpenAI/Anthropic call:

    from openai import OpenAI
    client = OpenAI()
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": f"Summarize ({style}): {text}"}],
        max_tokens=max_length,
    )
    return response.choices[0].message.content
    """
    if style == "bullet_points":
        return f"- Key point from: {text[:50]}...\n- Another insight\n- Final takeaway"
    elif style == "detailed":
        return f"Detailed summary of the {len(text)}-char document: {text[:80]}..."
    return f"Summary: {text[:60]}..."


@app.post("/api/summarize", response_model=SummarizeResponse)
async def summarize_text(req: SummarizeRequest):
    """AI-powered text summarization endpoint."""
    summary = mock_ai_summarize(req.text, req.max_length, req.style)
    return SummarizeResponse(
        original_length=len(req.text),
        summary=summary,
        style=req.style,
    )


@app.post("/api/documents/{doc_id}/summarize")
async def summarize_document(doc_id: int):
    """Generate and store an AI summary for a document."""
    if doc_id not in documents_db:
        raise HTTPException(status_code=404, detail="Document not found")

    doc = documents_db[doc_id]
    summary = mock_ai_summarize(doc["content"], max_length=100, style="concise")
    doc["summary"] = summary

    return {"id": doc_id, "summary": summary}


# =============================================================================
# 8. TESTING YOUR API - Like Postman/Thunder Client, but from code
# =============================================================================

def test_api_with_httpx():
    """
    httpx is like axios for Python. Use it to test your FastAPI endpoints.
    FastAPI has a built-in test client too.
    """
    from fastapi.testclient import TestClient

    client = TestClient(app)

    # POST - create document
    resp = client.post("/api/documents", json={
        "title": "Test Document",
        "content": "This is a test document with enough content to pass validation.",
        "tags": ["test", "demo"],
        "priority": 3,
    })
    assert resp.status_code == 201
    doc = resp.json()
    print(f"Created: {doc['title']} (id={doc['id']})")

    # GET - list documents
    resp = client.get("/api/documents?tag=test&limit=5")
    assert resp.status_code == 200
    print(f"Listed: {len(resp.json())} documents")

    # GET - single document
    resp = client.get(f"/api/documents/{doc['id']}")
    assert resp.status_code == 200
    print(f"Fetched: {resp.json()['title']}")

    # POST - summarize
    resp = client.post("/api/summarize", json={
        "text": "This is a long text that needs to be summarized by the AI model for brevity.",
        "style": "bullet_points",
    })
    assert resp.status_code == 200
    print(f"Summary: {resp.json()['summary'][:60]}...")

    # Auth - should fail without key
    resp = client.get("/api/admin/stats")
    assert resp.status_code == 401

    resp = client.get("/api/admin/stats", headers={"X-API-Key": "demo-key-12345"})
    assert resp.status_code == 200
    print(f"Admin stats: {resp.json()}")

    # 404 handling
    resp = client.get("/api/documents/9999")
    assert resp.status_code == 404

    # Validation error (title too short)
    resp = client.post("/api/documents", json={"title": "", "content": "short"})
    assert resp.status_code == 422  # Validation error
    print(f"Validation error (expected): {resp.status_code}")

    print("\nAll tests passed!")


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("API AUTOMATION WITH FASTAPI")
    print("=" * 60)

    print("\n--- Running API Tests ---")
    test_api_with_httpx()

    print("\n--- Starting Server ---")
    print("Visit http://localhost:8000/docs for Swagger UI (auto-generated!)")
    print("This is like having Swagger/OpenAPI setup for FREE.\n")

    # Uncomment to actually start the server:
    # uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
    # Or run from terminal: uvicorn 02-api-automation:app --reload

    # =========================================================================
    # PRACTICE EXERCISES
    # =========================================================================
    print("\n" + "=" * 60)
    print("PRACTICE EXERCISES")
    print("=" * 60)
    print("""
    1. Add PATCH endpoint for partial updates (like Express PATCH).
       Use Optional fields in a separate Pydantic model.

    2. Add file upload endpoint: POST /api/documents/upload
       Accept CSV/JSON files, parse them, store in memory.

    3. Build a /api/chat endpoint that streams AI responses using
       FastAPI's StreamingResponse (like SSE in Express).

    4. Add rate limiting middleware (X requests per minute per IP).
       Compare to express-rate-limit.

    5. Port one of your Express APIs to FastAPI. Note the differences
       in validation, error handling, and automatic documentation.
    """)
