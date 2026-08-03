"""
Project 05: AI-Powered API with FastAPI
========================================

A FastAPI application with multiple AI endpoints.
If you know Express, you'll feel right at home.

Endpoints:
1. POST /api/summarize     -- Text summarization
2. POST /api/sentiment     -- Sentiment analysis
3. POST /api/chat          -- Chatbot with conversation history
4. POST /api/chat/stream   -- Streaming chat (SSE)
5. GET  /api/health        -- Health check
6. GET  /api/usage         -- Usage statistics

Security: API key authentication (like Express middleware)

Express comparison throughout the code!

Requirements (save as requirements.txt):
    fastapi==0.115.3
    uvicorn==0.32.0
    openai==1.52.0
    python-dotenv==1.0.1
    pydantic==2.9.2
    httpx==0.27.2

Setup:
    1. pip install fastapi uvicorn openai python-dotenv pydantic
    2. Create .env with: OPENAI_API_KEY=sk-your-key-here
    3. uvicorn main:app --reload
    4. Open http://localhost:8000/docs (auto-generated Swagger docs!)

Express equivalent for comparison:
    const express = require('express');
    const app = express();
    app.use(express.json());
    // ... routes ...
    app.listen(3001);
"""

import os
import time
import json
import hashlib
from datetime import datetime
from typing import Optional
from collections import defaultdict

# ============================================================================
# FastAPI imports -- these are the equivalents of Express imports
# ============================================================================
# In Express:  const express = require('express');
# In FastAPI:  from fastapi import FastAPI
#
# We'll simulate these for the demo to work without installation:

try:
    from fastapi import FastAPI, HTTPException, Depends, Header, Request
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.responses import StreamingResponse, JSONResponse
    from pydantic import BaseModel, Field
    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False
    # Minimal stubs so the file still runs as a demo
    class BaseModel:
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)

# try:
#     from openai import OpenAI
#     from dotenv import load_dotenv
#     load_dotenv()
# except ImportError:
#     pass


# =============================================================================
# REQUEST/RESPONSE MODELS (like TypeScript interfaces or Joi schemas)
# =============================================================================
# In Express with TypeScript:
#   interface SummarizeRequest { text: string; maxLength?: number; }
#
# In FastAPI with Pydantic:

class SummarizeRequest(BaseModel):
    """Request body for /api/summarize"""
    text: str = ""                                  # Required field
    max_length: int = 200                           # Optional with default
    format: str = "paragraph"                       # paragraph, bullets, one_line

    class Config:
        json_schema_extra = {
            "example": {
                "text": "Artificial intelligence is transforming software development...",
                "max_length": 150,
                "format": "paragraph",
            }
        }


class SummarizeResponse(BaseModel):
    """Response for /api/summarize"""
    summary: str = ""
    original_length: int = 0
    summary_length: int = 0
    format: str = ""
    model: str = ""


class SentimentRequest(BaseModel):
    """Request body for /api/sentiment"""
    text: str = ""
    detailed: bool = False        # Return detailed breakdown

    class Config:
        json_schema_extra = {
            "example": {
                "text": "I absolutely love this new AI feature! It saves so much time.",
                "detailed": True,
            }
        }


class SentimentResponse(BaseModel):
    """Response for /api/sentiment"""
    sentiment: str = ""           # positive, negative, neutral
    confidence: float = 0.0
    details: dict = {}


class ChatRequest(BaseModel):
    """Request body for /api/chat"""
    message: str = ""
    conversation_id: str = ""     # For maintaining history
    system_prompt: str = ""       # Optional custom system prompt

    class Config:
        json_schema_extra = {
            "example": {
                "message": "What's the best way to learn Python for AI?",
                "conversation_id": "conv_123",
            }
        }


class ChatResponse(BaseModel):
    """Response for /api/chat"""
    reply: str = ""
    conversation_id: str = ""
    tokens_used: int = 0
    model: str = ""


# =============================================================================
# IN-MEMORY STORES (in production, use Redis/MongoDB)
# =============================================================================

# Conversation store -- like a Redis store for sessions
# Express: const sessions = new Map();
conversations = {}

# Usage tracking
usage_stats = {
    "total_requests": 0,
    "total_tokens": 0,
    "requests_by_endpoint": defaultdict(int),
    "cost_usd": 0.0,
    "start_time": time.time(),
}

# Simple rate limit store
rate_limit_store = defaultdict(list)

# Response cache
response_cache = {}


# =============================================================================
# MIDDLEWARE EQUIVALENTS
# =============================================================================

def get_api_key(x_api_key: str = None) -> str:
    """
    API key authentication -- like Express auth middleware.

    Express equivalent:
        const authMiddleware = (req, res, next) => {
            const apiKey = req.headers['x-api-key'];
            if (!apiKey || !validKeys.includes(apiKey)) {
                return res.status(401).json({ error: 'Invalid API key' });
            }
            next();
        };
        app.use('/api', authMiddleware);

    FastAPI uses Depends() instead of middleware -- same concept, different syntax.
    """
    # In production, validate against a database of API keys
    valid_keys = {"demo-key-123", "test-key-456", os.environ.get("API_KEY", "dev-key")}

    if not x_api_key:
        # For demo, allow no key
        return "demo-key-123"

    if x_api_key not in valid_keys:
        if FASTAPI_AVAILABLE:
            raise HTTPException(status_code=401, detail="Invalid API key")
        return ""

    return x_api_key


def check_rate_limit(api_key: str) -> bool:
    """
    Rate limiting -- like express-rate-limit middleware.

    Express:
        const rateLimit = require('express-rate-limit');
        app.use('/api', rateLimit({ windowMs: 60000, max: 20 }));
    """
    now = time.time()
    window = 60  # 1 minute
    max_requests = 20

    # Clean old entries
    rate_limit_store[api_key] = [
        t for t in rate_limit_store[api_key] if now - t < window
    ]

    if len(rate_limit_store[api_key]) >= max_requests:
        return False

    rate_limit_store[api_key].append(now)
    return True


# =============================================================================
# AI SERVICE (business logic, separate from routes)
# =============================================================================

class AIService:
    """
    AI service layer -- keeps route handlers clean.

    Like creating a services/ directory in your Express app:
    // services/aiService.js
    // exports: summarize(), analyzeSentiment(), chat()
    """

    def __init__(self):
        self.model = "gpt-4o-mini"

    def summarize(self, text: str, max_length: int = 200, format: str = "paragraph") -> dict:
        """
        Summarize text.

        Real implementation:
            client = OpenAI()
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": f"Summarize in {format} format, max {max_length} words."},
                    {"role": "user", "content": text},
                ],
                max_tokens=max_length * 2,
                temperature=0.3,
            )
            return {
                "summary": response.choices[0].message.content,
                "tokens": response.usage.total_tokens,
            }
        """
        # Mock for demo
        if format == "bullets":
            summary = "- Key point 1 from the text\n- Key point 2 from the text\n- Key point 3 from the text"
        elif format == "one_line":
            summary = f"Brief summary of {len(text.split())} word text about the main topic."
        else:
            summary = (
                f"This text discusses important topics in {len(text.split())} words. "
                f"The main points cover key concepts and practical applications. "
                f"The author provides actionable insights for the reader."
            )

        tokens = len(text.split()) + len(summary.split())
        return {"summary": summary, "tokens": tokens}

    def analyze_sentiment(self, text: str, detailed: bool = False) -> dict:
        """
        Analyze sentiment of text.

        Real implementation:
            client = OpenAI()
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Analyze sentiment. Return JSON."},
                    {"role": "user", "content": text},
                ],
                temperature=0.1,
            )
        """
        # Simple heuristic for demo
        positive_words = {"love", "great", "amazing", "excellent", "good", "best", "happy", "fantastic"}
        negative_words = {"hate", "terrible", "awful", "worst", "bad", "horrible", "poor", "disappointing"}

        words = set(text.lower().split())
        pos_count = len(words & positive_words)
        neg_count = len(words & negative_words)

        if pos_count > neg_count:
            sentiment = "positive"
            confidence = min(0.5 + pos_count * 0.1, 0.95)
        elif neg_count > pos_count:
            sentiment = "negative"
            confidence = min(0.5 + neg_count * 0.1, 0.95)
        else:
            sentiment = "neutral"
            confidence = 0.6

        result = {
            "sentiment": sentiment,
            "confidence": round(confidence, 2),
            "tokens": len(text.split()) * 2,
        }

        if detailed:
            result["details"] = {
                "positive_signals": pos_count,
                "negative_signals": neg_count,
                "word_count": len(words),
                "emotional_intensity": "high" if max(pos_count, neg_count) > 3 else "moderate",
            }

        return result

    def chat(
        self,
        message: str,
        conversation_id: str,
        system_prompt: str = "",
    ) -> dict:
        """
        Chat with conversation history.

        Real implementation:
            # Get or create conversation
            history = conversations.get(conversation_id, [])
            if system_prompt:
                messages = [{"role": "system", "content": system_prompt}]
            else:
                messages = [{"role": "system", "content": "You are a helpful AI assistant."}]
            messages.extend(history)
            messages.append({"role": "user", "content": message})

            client = OpenAI()
            response = client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=1000,
            )

            reply = response.choices[0].message.content

            # Save to history
            history.append({"role": "user", "content": message})
            history.append({"role": "assistant", "content": reply})
            conversations[conversation_id] = history[-20:]  # Keep last 20 messages

            return {"reply": reply, "tokens": response.usage.total_tokens}
        """
        # Get conversation history
        if conversation_id not in conversations:
            conversations[conversation_id] = []

        history = conversations[conversation_id]

        # Mock reply
        turn = len(history) // 2 + 1
        reply = f"[Turn {turn}] Thanks for your message: '{message[:50]}'. "

        if history:
            reply += f"We've been chatting for {turn} turns. "
        reply += "How can I help further?"

        # Save to history
        history.append({"role": "user", "content": message})
        history.append({"role": "assistant", "content": reply})
        conversations[conversation_id] = history[-20:]

        tokens = sum(len(m["content"].split()) for m in history)
        return {"reply": reply, "tokens": tokens}


# =============================================================================
# FASTAPI APP CREATION
# =============================================================================

ai_service = AIService()

if FASTAPI_AVAILABLE:
    # ============================================================
    # Create the FastAPI app (like: const app = express())
    # ============================================================
    app = FastAPI(
        title="AI-Powered API",
        description="AI endpoints for summarization, sentiment analysis, and chat. Built with FastAPI.",
        version="1.0.0",
        docs_url="/docs",           # Auto-generated Swagger UI! (Express has nothing like this)
        redoc_url="/redoc",         # Alternative docs viewer
    )

    # CORS middleware (like: app.use(cors()))
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000"],  # Your React dev server
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ============================================================
    # ROUTES (like: app.get(), app.post())
    # ============================================================

    @app.get("/api/health")
    async def health_check():
        """
        Health check endpoint.

        Express equivalent:
            app.get('/api/health', (req, res) => {
                res.json({ status: 'healthy', uptime: process.uptime() });
            });
        """
        return {
            "status": "healthy",
            "uptime_seconds": round(time.time() - usage_stats["start_time"], 2),
            "version": "1.0.0",
        }

    @app.post("/api/summarize", response_model=SummarizeResponse)
    async def summarize_text(
        request: SummarizeRequest,
        api_key: str = Depends(get_api_key),
    ):
        """
        Summarize text using AI.

        Express equivalent:
            app.post('/api/summarize', authMiddleware, async (req, res) => {
                const { text, maxLength, format } = req.body;
                if (!text) return res.status(400).json({ error: 'Text required' });
                const result = await aiService.summarize(text, maxLength, format);
                res.json(result);
            });

        FastAPI automatically:
        - Validates the request body (Pydantic)
        - Returns 422 for missing fields (no manual checks!)
        - Generates API documentation
        """
        if not request.text:
            raise HTTPException(status_code=400, detail="Text is required")

        if not check_rate_limit(api_key):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")

        # Check cache
        cache_key = hashlib.md5(f"{request.text}:{request.format}".encode()).hexdigest()
        if cache_key in response_cache:
            return response_cache[cache_key]

        result = ai_service.summarize(request.text, request.max_length, request.format)

        # Track usage
        usage_stats["total_requests"] += 1
        usage_stats["total_tokens"] += result["tokens"]
        usage_stats["requests_by_endpoint"]["/api/summarize"] += 1

        response = SummarizeResponse(
            summary=result["summary"],
            original_length=len(request.text),
            summary_length=len(result["summary"]),
            format=request.format,
            model="gpt-4o-mini",
        )

        # Cache the response
        response_cache[cache_key] = response
        return response

    @app.post("/api/sentiment", response_model=SentimentResponse)
    async def analyze_sentiment(
        request: SentimentRequest,
        api_key: str = Depends(get_api_key),
    ):
        """
        Analyze text sentiment.

        Returns: positive, negative, or neutral with confidence score.
        """
        if not request.text:
            raise HTTPException(status_code=400, detail="Text is required")

        if not check_rate_limit(api_key):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")

        result = ai_service.analyze_sentiment(request.text, request.detailed)

        usage_stats["total_requests"] += 1
        usage_stats["total_tokens"] += result.get("tokens", 0)
        usage_stats["requests_by_endpoint"]["/api/sentiment"] += 1

        return SentimentResponse(
            sentiment=result["sentiment"],
            confidence=result["confidence"],
            details=result.get("details", {}),
        )

    @app.post("/api/chat", response_model=ChatResponse)
    async def chat(
        request: ChatRequest,
        api_key: str = Depends(get_api_key),
    ):
        """
        Chat with AI. Maintains conversation history per conversation_id.

        Like a session-based Express endpoint:
            app.post('/api/chat', (req, res) => {
                const session = sessions.get(req.body.conversationId);
                // ... process with history ...
            });
        """
        if not request.message:
            raise HTTPException(status_code=400, detail="Message is required")

        if not check_rate_limit(api_key):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")

        conv_id = request.conversation_id or hashlib.md5(
            f"{api_key}:{time.time()}".encode()
        ).hexdigest()[:12]

        result = ai_service.chat(
            message=request.message,
            conversation_id=conv_id,
            system_prompt=request.system_prompt,
        )

        usage_stats["total_requests"] += 1
        usage_stats["total_tokens"] += result["tokens"]
        usage_stats["requests_by_endpoint"]["/api/chat"] += 1

        return ChatResponse(
            reply=result["reply"],
            conversation_id=conv_id,
            tokens_used=result["tokens"],
            model="gpt-4o-mini",
        )

    @app.post("/api/chat/stream")
    async def chat_stream(
        request: ChatRequest,
        api_key: str = Depends(get_api_key),
    ):
        """
        Streaming chat using Server-Sent Events (SSE).

        Express equivalent:
            app.post('/api/chat/stream', (req, res) => {
                res.setHeader('Content-Type', 'text/event-stream');
                res.setHeader('Cache-Control', 'no-cache');
                // ... stream chunks with res.write() ...
            });

        This is how ChatGPT streams responses in real-time.
        """
        async def generate():
            # In production, stream from OpenAI:
            # stream = client.chat.completions.create(..., stream=True)
            # for chunk in stream:
            #     yield f"data: {json.dumps({'token': chunk.choices[0].delta.content})}\n\n"

            # Mock streaming for demo
            words = f"Hello! You asked about: {request.message}. Here is a streamed response with multiple tokens.".split()
            for word in words:
                yield f"data: {json.dumps({'token': word + ' '})}\n\n"
                # In real code, no sleep needed -- tokens arrive as OpenAI generates them

            yield f"data: {json.dumps({'done': True})}\n\n"

        usage_stats["total_requests"] += 1
        usage_stats["requests_by_endpoint"]["/api/chat/stream"] += 1

        return StreamingResponse(
            generate(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "Connection": "keep-alive"},
        )

    @app.get("/api/usage")
    async def get_usage(api_key: str = Depends(get_api_key)):
        """
        Usage statistics endpoint.

        Like an admin dashboard route in Express.
        """
        uptime = time.time() - usage_stats["start_time"]
        return {
            "total_requests": usage_stats["total_requests"],
            "total_tokens": usage_stats["total_tokens"],
            "estimated_cost_usd": round(usage_stats["total_tokens"] / 1_000_000 * 0.15, 4),
            "requests_by_endpoint": dict(usage_stats["requests_by_endpoint"]),
            "uptime_seconds": round(uptime, 2),
            "active_conversations": len(conversations),
            "cache_entries": len(response_cache),
        }

    @app.get("/api/conversations/{conversation_id}")
    async def get_conversation(
        conversation_id: str,
        api_key: str = Depends(get_api_key),
    ):
        """Get conversation history by ID."""
        if conversation_id not in conversations:
            raise HTTPException(status_code=404, detail="Conversation not found")

        return {
            "conversation_id": conversation_id,
            "messages": conversations[conversation_id],
            "message_count": len(conversations[conversation_id]),
        }

    # ============================================================
    # Error handlers (like app.use((err, req, res, next) => ...))
    # ============================================================

    @app.exception_handler(Exception)
    async def global_error_handler(request: Request, exc: Exception):
        """
        Global error handler.

        Express equivalent:
            app.use((err, req, res, next) => {
                console.error(err);
                res.status(500).json({ error: 'Internal server error' });
            });
        """
        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal server error",
                "detail": str(exc) if os.environ.get("DEBUG") else "Something went wrong",
            },
        )


# =============================================================================
# DEMO / TESTING (runs without FastAPI installed)
# =============================================================================

def run_demo():
    """
    Demo the AI service without FastAPI server.
    Useful for testing the business logic.
    """
    print("=" * 60)
    print("AI-Powered API - Demo Mode")
    print("(Run 'uvicorn main:app --reload' for the actual server)")
    print("=" * 60)

    service = AIService()

    # Demo 1: Summarization
    print("\n--- Text Summarization ---")
    text = """Artificial intelligence has rapidly evolved over the past few years,
    transforming how we build and interact with software. Large language models
    can now write code, answer questions, and generate creative content.
    For web developers, AI offers opportunities to enhance user experiences,
    automate repetitive tasks, and build intelligent features into applications."""

    for fmt in ["paragraph", "bullets", "one_line"]:
        result = service.summarize(text, max_length=100, format=fmt)
        print(f"\n  [{fmt}]:")
        print(f"    {result['summary']}")

    # Demo 2: Sentiment Analysis
    print("\n--- Sentiment Analysis ---")
    texts = [
        "I absolutely love this new AI feature! It's amazing and saves so much time.",
        "This product is terrible. The worst experience I've ever had.",
        "The meeting is scheduled for 3pm tomorrow in conference room B.",
    ]

    for text in texts:
        result = service.analyze_sentiment(text, detailed=True)
        print(f"\n  Text: {text[:50]}...")
        print(f"  Sentiment: {result['sentiment']} (confidence: {result['confidence']})")
        if result.get("details"):
            print(f"  Details: {result['details']}")

    # Demo 3: Chat with history
    print("\n--- Chat with History ---")
    conv_id = "demo-conversation"

    messages = [
        "What's the best way to learn Python for AI?",
        "Can you give me a specific roadmap?",
        "How long will it take if I study 2 hours a day?",
    ]

    for msg in messages:
        result = service.chat(msg, conv_id)
        print(f"\n  User: {msg}")
        print(f"  Bot: {result['reply']}")
        print(f"  Tokens: {result['tokens']}")

    # Show conversation history
    print(f"\n  History ({len(conversations[conv_id])} messages):")
    for msg in conversations[conv_id]:
        role = msg["role"].upper()
        print(f"    [{role}] {msg['content'][:60]}...")

    # Demo 4: curl examples
    print("\n" + "=" * 60)
    print("curl Examples (when server is running)")
    print("=" * 60)
    print("""
# Health check
curl http://localhost:8000/api/health

# Summarize text
curl -X POST http://localhost:8000/api/summarize \\
  -H "Content-Type: application/json" \\
  -H "X-API-Key: demo-key-123" \\
  -d '{"text": "Your long text here...", "format": "bullets"}'

# Sentiment analysis
curl -X POST http://localhost:8000/api/sentiment \\
  -H "Content-Type: application/json" \\
  -H "X-API-Key: demo-key-123" \\
  -d '{"text": "I love this product!", "detailed": true}'

# Chat
curl -X POST http://localhost:8000/api/chat \\
  -H "Content-Type: application/json" \\
  -H "X-API-Key: demo-key-123" \\
  -d '{"message": "Hello!", "conversation_id": "my-chat"}'

# Streaming chat
curl -N -X POST http://localhost:8000/api/chat/stream \\
  -H "Content-Type: application/json" \\
  -d '{"message": "Tell me about Python"}'

# Usage stats
curl http://localhost:8000/api/usage \\
  -H "X-API-Key: demo-key-123"

# Interactive docs (open in browser)
# http://localhost:8000/docs       <- Swagger UI
# http://localhost:8000/redoc      <- ReDoc
""")


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    if FASTAPI_AVAILABLE:
        # If FastAPI is installed, tell user how to run the server
        print("FastAPI is installed!")
        print("Run the server with:")
        print("  uvicorn main:app --reload --port 8000")
        print()
        print("Then open: http://localhost:8000/docs")
        print()
        print("Running demo mode for now...")
        print()

    run_demo()

    # To run the server programmatically (alternative to CLI):
    # import uvicorn
    # uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
