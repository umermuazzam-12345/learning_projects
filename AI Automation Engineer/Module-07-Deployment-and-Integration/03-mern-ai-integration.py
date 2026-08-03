"""
Module 07 - Lesson 03: MERN + AI Integration
=============================================

This is YOUR lesson. You know Express, React, MongoDB, Node.js.
Now we bridge your Python AI skills back to your MERN world.

Architecture:
    React (Frontend) <-> Express/Node (BFF) <-> Python AI Service (FastAPI)
         |                    |                       |
    User Interface      API Gateway           AI Processing
    (you know this)    (you know this)       (you learned this)

Topics:
    1. FastAPI endpoints that mirror Express patterns
    2. WebSocket streaming for real-time AI responses
    3. Node.js <-> Python communication patterns
    4. AI microservices architecture
    5. React hooks for AI features
"""

import os
import json
import time
import asyncio
import hashlib
from datetime import datetime
from typing import Optional, AsyncGenerator
from dataclasses import dataclass, field


# =============================================================================
# SECTION 1: FASTAPI vs EXPRESS -- Side by Side
# =============================================================================
# You'll feel right at home. FastAPI is basically Express with type safety.

EXPRESS_VS_FASTAPI = """
# ============================
# EXPRESS (what you know)
# ============================

const express = require('express');
const cors = require('cors');
const app = express();

app.use(cors());
app.use(express.json());

// Basic route
app.get('/api/health', (req, res) => {
    res.json({ status: 'ok' });
});

// POST with body
app.post('/api/summarize', async (req, res) => {
    const { text } = req.body;
    if (!text) return res.status(400).json({ error: 'Text required' });

    try {
        const result = await summarize(text);
        res.json({ summary: result });
    } catch (err) {
        res.status(500).json({ error: err.message });
    }
});

// Route with params
app.get('/api/chat/:sessionId', async (req, res) => {
    const { sessionId } = req.params;
    const messages = await getHistory(sessionId);
    res.json({ messages });
});

// Middleware
const authMiddleware = (req, res, next) => {
    const token = req.headers.authorization;
    if (!token) return res.status(401).json({ error: 'Unauthorized' });
    next();
};

app.use('/api/protected', authMiddleware);

app.listen(3001, () => console.log('Server on 3001'));

# ============================
# FASTAPI (the Python equivalent)
# ============================
"""

FASTAPI_EQUIVALENT = '''
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import openai

app = FastAPI()

# cors() middleware -> CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Your React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# express.json() is built-in with FastAPI -- no setup needed

# Basic route -- app.get('/api/health', ...) equivalent
@app.get("/api/health")
async def health():
    return {"status": "ok"}

# POST with body -- Pydantic model instead of req.body destructuring
class SummarizeRequest(BaseModel):
    text: str
    max_length: int = 200   # Optional with default (like ?maxLength=200)

@app.post("/api/summarize")
async def summarize(request: SummarizeRequest):
    # request.text instead of req.body.text -- but with auto-validation!
    # If text is missing, FastAPI auto-returns 422 (no manual check needed)
    try:
        client = openai.OpenAI()
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": f"Summarize: {request.text}"}],
            max_tokens=request.max_length,
        )
        return {"summary": response.choices[0].message.content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Route with params -- app.get('/api/chat/:sessionId', ...) equivalent
@app.get("/api/chat/{session_id}")
async def get_chat_history(session_id: str):
    # session_id is auto-extracted from URL (like req.params.sessionId)
    messages = []  # Would fetch from DB
    return {"messages": messages}

# Middleware equivalent -- Depends() is like Express middleware
async def verify_api_key(authorization: str = Header(None)):
    """This is like your Express auth middleware."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized")
    return authorization.split(" ")[1]

@app.get("/api/protected/data")
async def protected_route(api_key: str = Depends(verify_api_key)):
    return {"data": "secret stuff", "key_used": api_key[:8] + "..."}
'''


# =============================================================================
# SECTION 2: WEBSOCKET STREAMING FOR AI RESPONSES
# =============================================================================
# In your React apps, you might use Socket.IO.
# Here's the Python side of real-time AI streaming.

FASTAPI_WEBSOCKET_CODE = '''
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import openai
import json

app = FastAPI()

# Connection manager -- like a Socket.IO room manager
class ConnectionManager:
    """Manages WebSocket connections, like Socket.IO rooms."""

    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        print(f"Client {client_id} connected ({len(self.active_connections)} total)")

    def disconnect(self, client_id: str):
        self.active_connections.pop(client_id, None)
        print(f"Client {client_id} disconnected")

    async def send_json(self, client_id: str, data: dict):
        ws = self.active_connections.get(client_id)
        if ws:
            await ws.send_json(data)

manager = ConnectionManager()

@app.websocket("/ws/chat/{client_id}")
async def websocket_chat(websocket: WebSocket, client_id: str):
    """
    WebSocket endpoint for streaming AI responses.

    This is like your Socket.IO handler:
    io.on('connection', (socket) => {
        socket.on('message', async (data) => {
            // stream AI response back
            socket.emit('token', chunk);
        });
    });
    """
    await manager.connect(websocket, client_id)

    try:
        while True:
            # Receive message from React frontend
            data = await websocket.receive_json()
            message = data.get("message", "")
            conversation = data.get("history", [])

            # Add user message to history
            conversation.append({"role": "user", "content": message})

            # Send "typing" indicator (like socket.emit('typing'))
            await manager.send_json(client_id, {
                "type": "status",
                "status": "thinking"
            })

            # Stream response from OpenAI
            client = openai.OpenAI()
            stream = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=conversation,
                stream=True,  # This is the key -- enables streaming
            )

            full_response = ""
            for chunk in stream:
                token = chunk.choices[0].delta.content
                if token:
                    full_response += token
                    # Send each token as it arrives (like socket.emit('token'))
                    await manager.send_json(client_id, {
                        "type": "token",
                        "content": token,
                    })

            # Send completion signal
            await manager.send_json(client_id, {
                "type": "done",
                "full_response": full_response,
            })

    except WebSocketDisconnect:
        manager.disconnect(client_id)
'''

# React frontend code to consume this WebSocket
REACT_WEBSOCKET_HOOK = """
// useAIChat.ts -- Custom React hook for AI chat with streaming
// This connects to the FastAPI WebSocket above

import { useState, useRef, useCallback, useEffect } from 'react';

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

export function useAIChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const [currentToken, setCurrentToken] = useState('');
  const wsRef = useRef<WebSocket | null>(null);
  const clientId = useRef(crypto.randomUUID());

  useEffect(() => {
    // Connect to FastAPI WebSocket (like connecting to Socket.IO)
    const ws = new WebSocket(
      `ws://localhost:8000/ws/chat/${clientId.current}`
    );

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);

      switch (data.type) {
        case 'status':
          setIsStreaming(data.status === 'thinking');
          break;

        case 'token':
          // Append token as it arrives (this is what makes it feel like ChatGPT)
          setCurrentToken(prev => prev + data.content);
          break;

        case 'done':
          // Finalize the message
          setMessages(prev => [
            ...prev,
            { role: 'assistant', content: data.full_response }
          ]);
          setCurrentToken('');
          setIsStreaming(false);
          break;
      }
    };

    wsRef.current = ws;
    return () => ws.close();
  }, []);

  const sendMessage = useCallback((content: string) => {
    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) return;

    const newMessages = [...messages, { role: 'user' as const, content }];
    setMessages(newMessages);
    setIsStreaming(true);

    wsRef.current.send(JSON.stringify({
      message: content,
      history: newMessages,
    }));
  }, [messages]);

  return {
    messages,
    currentToken,  // The partially-streamed response
    isStreaming,
    sendMessage,
  };
}

// Usage in a component:
//
// function ChatPage() {
//   const { messages, currentToken, isStreaming, sendMessage } = useAIChat();
//
//   return (
//     <div>
//       {messages.map((m, i) => (
//         <div key={i} className={m.role}>{m.content}</div>
//       ))}
//       {isStreaming && <div className="assistant">{currentToken}▊</div>}
//       <ChatInput onSend={sendMessage} disabled={isStreaming} />
//     </div>
//   );
// }
"""


# =============================================================================
# SECTION 3: NODE.JS <-> PYTHON COMMUNICATION PATTERNS
# =============================================================================

NODE_PYTHON_PATTERNS = """
There are 4 main patterns for Node.js <-> Python communication:

Pattern 1: HTTP (REST API)
    Node (Express) -> HTTP POST -> Python (FastAPI)
    Simplest. Use when latency < 30s is OK.
    Like calling any external API from Express.

Pattern 2: WebSocket
    Real-time bidirectional. Use for streaming AI responses.
    Node acts as proxy between React and Python.

Pattern 3: Message Queue (Redis/RabbitMQ)
    Node publishes task -> Queue -> Python worker processes -> Result back
    Best for: heavy/slow AI tasks, background processing.
    Like Bull/BullMQ in Node but the worker is Python.

Pattern 4: gRPC
    Binary protocol, faster than REST. Use for microservices.
    More setup but better performance for high-throughput.
"""


def demonstrate_http_pattern():
    """
    Pattern 1: Express calls FastAPI via HTTP.

    Express side (you'd write this in Node):
    ---
    const axios = require('axios');

    app.post('/api/analyze', async (req, res) => {
        try {
            // Call Python AI service
            const aiResponse = await axios.post(
                'http://ai-service:8000/analyze',
                { text: req.body.text },
                { timeout: 30000 }  // 30s timeout for AI
            );
            res.json(aiResponse.data);
        } catch (err) {
            res.status(502).json({ error: 'AI service unavailable' });
        }
    });
    ---

    Python side (FastAPI):
    """

    fastapi_code = '''
@app.post("/analyze")
async def analyze(request: AnalyzeRequest):
    """Called by your Express server, not directly by React."""
    client = openai.OpenAI()
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{
            "role": "system",
            "content": "Analyze the sentiment and key topics in this text."
        }, {
            "role": "user",
            "content": request.text
        }],
    )
    return {
        "analysis": response.choices[0].message.content,
        "model": "gpt-4o-mini",
        "tokens_used": response.usage.total_tokens,
    }
'''
    return fastapi_code


def demonstrate_queue_pattern():
    """
    Pattern 3: Message Queue for heavy AI tasks.

    Architecture:
    React -> Express -> Redis Queue -> Python Worker -> Redis Result -> Express -> React

    This is like using BullMQ in Node, but the worker is Python.
    """

    # Express side (publisher)
    express_code = """
    // Express: Publish AI task to Redis queue
    const Queue = require('bullmq').Queue;
    const aiQueue = new Queue('ai-tasks', { connection: redisConfig });

    app.post('/api/generate-report', async (req, res) => {
        // Add job to queue (returns immediately)
        const job = await aiQueue.add('generate-report', {
            userId: req.user.id,
            data: req.body.data,
        });

        // Return job ID so frontend can poll for status
        res.json({ jobId: job.id, status: 'queued' });
    });

    // Polling endpoint for React
    app.get('/api/job/:jobId', async (req, res) => {
        const job = await aiQueue.getJob(req.params.jobId);
        res.json({
            status: await job.getState(),
            result: job.returnvalue,
        });
    });
    """

    # Python side (worker/consumer)
    python_worker_code = '''
import redis
import json
import openai
import time

# Python worker that processes AI tasks from the queue
# This is the BullMQ worker equivalent in Python

r = redis.Redis(host="localhost", port=6379, decode_responses=True)

def process_ai_task(task_data: dict) -> dict:
    """Process a single AI task from the queue."""
    client = openai.OpenAI()

    response = client.chat.completions.create(
        model="gpt-4o",  # Use the good model for reports
        messages=[{
            "role": "system",
            "content": "Generate a detailed analysis report."
        }, {
            "role": "user",
            "content": json.dumps(task_data["data"])
        }],
        max_tokens=4000,
    )

    return {
        "report": response.choices[0].message.content,
        "generated_at": time.time(),
        "tokens": response.usage.total_tokens,
    }

def worker_loop():
    """
    Simple Redis-based worker loop.
    In production, use Celery or rq for proper job management.
    """
    print("AI Worker started, waiting for tasks...")

    while True:
        # BRPOP blocks until a task is available (like BullMQ worker)
        _, task_json = r.brpop("ai-tasks")
        task = json.loads(task_json)
        job_id = task["id"]

        print(f"Processing job {job_id}...")
        r.set(f"job:{job_id}:status", "processing")

        try:
            result = process_ai_task(task)
            r.set(f"job:{job_id}:result", json.dumps(result))
            r.set(f"job:{job_id}:status", "completed")
            print(f"Job {job_id} completed")
        except Exception as e:
            r.set(f"job:{job_id}:status", "failed")
            r.set(f"job:{job_id}:error", str(e))
            print(f"Job {job_id} failed: {e}")

if __name__ == "__main__":
    worker_loop()
'''
    return express_code, python_worker_code


# =============================================================================
# SECTION 4: AI MICROSERVICES ARCHITECTURE
# =============================================================================

@dataclass
class AIService:
    """Represents a single AI microservice."""
    name: str
    port: int
    description: str
    endpoints: list = field(default_factory=list)
    model: str = "gpt-4o-mini"


def design_microservices_architecture():
    """
    Design an AI microservices system that plugs into your MERN stack.

    Instead of one monolith Express server doing everything,
    split AI capabilities into focused services.

    Architecture:
    =====================================================
    React App (Next.js / Vite)
         |
    Express API Gateway (your existing backend)
         |
    +----+----+----+----+
    |    |    |    |    |
    v    v    v    v    v
    AI   AI   AI   AI   AI
    Chat Sum  RAG  Img  Analytics
    :8001 :8002 :8003 :8004 :8005
    =====================================================
    """

    services = [
        AIService(
            name="ai-chat",
            port=8001,
            description="Conversational AI with memory",
            endpoints=["/chat", "/chat/stream", "/chat/history"],
            model="gpt-4o-mini",
        ),
        AIService(
            name="ai-summarizer",
            port=8002,
            description="Text/document summarization",
            endpoints=["/summarize", "/summarize/batch", "/extract-keywords"],
            model="gpt-4o-mini",
        ),
        AIService(
            name="ai-rag",
            port=8003,
            description="RAG: Document Q&A with vector search",
            endpoints=["/ingest", "/query", "/collections"],
            model="gpt-4o",
        ),
        AIService(
            name="ai-vision",
            port=8004,
            description="Image analysis and generation",
            endpoints=["/analyze-image", "/generate-image", "/ocr"],
            model="gpt-4o",
        ),
        AIService(
            name="ai-analytics",
            port=8005,
            description="Data analysis and insights",
            endpoints=["/analyze-data", "/predict", "/report"],
            model="gpt-4o-mini",
        ),
    ]

    return services


def generate_express_gateway():
    """
    Express API Gateway that routes to Python AI services.
    This sits between your React app and Python services.
    """

    code = """
// gateway.js -- Express API Gateway for AI Microservices
// This is the bridge between your React frontend and Python AI services

const express = require('express');
const { createProxyMiddleware } = require('http-proxy-middleware');
const rateLimit = require('express-rate-limit');
const cors = require('cors');

const app = express();

app.use(cors({ origin: process.env.FRONTEND_URL }));
app.use(express.json({ limit: '10mb' })); // AI payloads can be large

// Rate limiting (protect your AI budget!)
const aiLimiter = rateLimit({
    windowMs: 60 * 1000,     // 1 minute
    max: 20,                  // 20 AI requests per minute per IP
    message: { error: 'Too many AI requests, try again later' },
});

app.use('/api/ai', aiLimiter);

// Route to AI microservices (like nginx proxy_pass but in Express)
const AI_SERVICES = {
    '/api/ai/chat':      'http://ai-chat:8001',
    '/api/ai/summarize': 'http://ai-summarizer:8002',
    '/api/ai/docs':      'http://ai-rag:8003',
    '/api/ai/vision':    'http://ai-vision:8004',
    '/api/ai/analytics': 'http://ai-analytics:8005',
};

Object.entries(AI_SERVICES).forEach(([path, target]) => {
    app.use(path, createProxyMiddleware({
        target,
        changeOrigin: true,
        pathRewrite: { [`^${path}`]: '' },
        timeout: 60000,       // 60s timeout for AI
        onError: (err, req, res) => {
            console.error(`AI service error (${target}):`, err.message);
            res.status(502).json({ error: 'AI service temporarily unavailable' });
        },
    }));
});

// WebSocket proxy for streaming
app.use('/ws/chat', createProxyMiddleware({
    target: 'ws://ai-chat:8001',
    ws: true,
    changeOrigin: true,
}));

// Your regular MERN routes still work alongside AI routes
app.get('/api/users', (req, res) => { /* MongoDB stuff */ });
app.get('/api/posts', (req, res) => { /* MongoDB stuff */ });

app.listen(3001, () => {
    console.log('API Gateway on 3001');
    console.log('AI services proxied through /api/ai/*');
});
"""
    return code


def generate_docker_compose_full_stack():
    """
    Docker Compose for the full MERN + AI stack.
    This is your complete development environment.
    """

    compose = """
# docker-compose.yml -- Full MERN + AI Stack
# Run: docker-compose up -d
# Access: React on :3000, API on :3001, AI services on :8001-8005

version: '3.9'

services:
  # === YOUR EXISTING MERN STACK ===

  frontend:
    build: ./frontend        # Your React/Next.js app
    ports: ["3000:3000"]
    depends_on: [api-gateway]

  api-gateway:
    build: ./backend         # Your Express server
    ports: ["3001:3001"]
    environment:
      - MONGODB_URI=mongodb://mongo:27017/myapp
      - FRONTEND_URL=http://localhost:3000
    depends_on: [mongo, ai-chat, ai-summarizer, ai-rag]

  mongo:
    image: mongo:7
    ports: ["27017:27017"]
    volumes: [mongo_data:/data/db]

  # === NEW: AI MICROSERVICES (Python/FastAPI) ===

  ai-chat:
    build: ./ai-services/chat
    ports: ["8001:8001"]
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - REDIS_URL=redis://redis:6379

  ai-summarizer:
    build: ./ai-services/summarizer
    ports: ["8002:8002"]
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}

  ai-rag:
    build: ./ai-services/rag
    ports: ["8003:8003"]
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - CHROMA_HOST=chromadb
    depends_on: [chromadb]

  # === SHARED INFRASTRUCTURE ===

  chromadb:
    image: chromadb/chroma:latest
    ports: ["8100:8000"]
    volumes: [chroma_data:/chroma/chroma]

  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]

volumes:
  mongo_data:
  chroma_data:
"""
    return compose


# =============================================================================
# SECTION 5: REACT HOOKS & COMPONENTS FOR AI FEATURES
# =============================================================================

REACT_AI_HOOKS = """
// === React Hooks for AI Features ===
// Drop these into your existing React app

// --- useAISummarize.ts ---
import { useState } from 'react';

export function useAISummarize() {
  const [summary, setSummary] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const summarize = async (text: string) => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch('/api/ai/summarize', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
      });
      if (!res.ok) throw new Error('Summarization failed');
      const data = await res.json();
      setSummary(data.summary);
      return data.summary;
    } catch (err: any) {
      setError(err.message);
      return null;
    } finally {
      setLoading(false);
    }
  };

  return { summary, loading, error, summarize };
}

// --- useAIStream.ts --- (Server-Sent Events alternative to WebSocket)
export function useAIStream() {
  const [response, setResponse] = useState('');
  const [isStreaming, setIsStreaming] = useState(false);

  const stream = async (prompt: string) => {
    setResponse('');
    setIsStreaming(true);

    const res = await fetch('/api/ai/chat/stream', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: prompt }),
    });

    const reader = res.body!.getReader();
    const decoder = new TextDecoder();

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      const chunk = decoder.decode(value);
      setResponse(prev => prev + chunk);
    }

    setIsStreaming(false);
  };

  return { response, isStreaming, stream };
}

// --- Usage in a component ---
// function ArticleEditor() {
//   const { summary, loading, summarize } = useAISummarize();
//   const { response, isStreaming, stream } = useAIStream();
//
//   return (
//     <>
//       <button onClick={() => summarize(articleText)}>
//         {loading ? 'Summarizing...' : 'AI Summarize'}
//       </button>
//       {summary && <p>{summary}</p>}
//
//       <button onClick={() => stream('Improve this article...')}>
//         {isStreaming ? 'Writing...' : 'AI Improve'}
//       </button>
//       {response && <p>{response}</p>}
//     </>
//   );
// }
"""


# =============================================================================
# SECTION 6: SERVER-SENT EVENTS (SSE) -- Simpler than WebSocket
# =============================================================================

SSE_FASTAPI_CODE = '''
# SSE is simpler than WebSocket for one-way streaming (server -> client)
# Perfect for streaming AI responses.
# In Express you'd use res.write() chunks -- same idea.

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
import openai
import json

app = FastAPI()

@app.post("/api/chat/stream")
async def chat_stream(request: ChatRequest):
    """
    Server-Sent Events endpoint.

    Express equivalent:
    res.setHeader('Content-Type', 'text/event-stream');
    res.write(`data: ${chunk}\\n\\n`);
    """

    async def generate():
        client = openai.OpenAI()
        stream = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": request.message}],
            stream=True,
        )

        for chunk in stream:
            token = chunk.choices[0].delta.content
            if token:
                # SSE format: "data: <content>\\n\\n"
                yield f"data: {json.dumps({'token': token})}\\n\\n"

        yield f"data: {json.dumps({'done': True})}\\n\\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
'''


# =============================================================================
# SECTION 7: PRACTICAL INTEGRATION EXAMPLE
# =============================================================================

class MERNAIIntegrationDemo:
    """
    Demonstrates a complete integration flow:
    1. React sends request to Express
    2. Express validates & forwards to Python
    3. Python processes with AI
    4. Response flows back through the chain
    """

    def __init__(self):
        self.cache = {}

    def simulate_express_middleware(self, request: dict) -> dict:
        """
        Simulates what your Express server does before calling Python.
        Auth check, rate limit, cache check, input sanitization.
        """
        # Auth check
        if not request.get("api_key"):
            return {"error": "Unauthorized", "status": 401}

        # Rate limit check
        user_id = request.get("user_id", "anon")
        cache_key = f"rate:{user_id}:{int(time.time() / 60)}"
        request_count = self.cache.get(cache_key, 0)
        if request_count >= 20:
            return {"error": "Rate limited", "status": 429}
        self.cache[cache_key] = request_count + 1

        # Cache check (avoid duplicate AI calls)
        content_hash = hashlib.md5(
            request.get("text", "").encode()
        ).hexdigest()
        cached = self.cache.get(f"result:{content_hash}")
        if cached:
            return {"result": cached, "cached": True, "status": 200}

        # Input sanitization
        text = request.get("text", "")
        if len(text) > 10000:
            return {"error": "Input too long (max 10000 chars)", "status": 400}

        return {"validated": True, "text": text, "content_hash": content_hash}

    def simulate_python_ai_processing(self, text: str) -> dict:
        """Simulates what the Python FastAPI service does."""
        # In reality this calls OpenAI
        return {
            "summary": f"[AI Summary of {len(text)} chars]",
            "sentiment": "positive",
            "keywords": ["python", "ai", "integration"],
            "tokens_used": len(text.split()) * 2,
            "model": "gpt-4o-mini",
            "processing_time_ms": 450,
        }

    def full_request_flow(self, request: dict) -> dict:
        """Simulate the complete request flow."""
        print("  1. React -> Express: POST /api/ai/summarize")

        # Express middleware
        print("  2. Express: Auth + Rate Limit + Cache check")
        validated = self.simulate_express_middleware(request)

        if "error" in validated:
            print(f"  BLOCKED: {validated['error']}")
            return validated

        if validated.get("cached"):
            print("  CACHE HIT: Returning cached result")
            return validated

        # Forward to Python
        print("  3. Express -> Python: POST http://ai-summarizer:8002/summarize")
        result = self.simulate_python_ai_processing(validated["text"])

        # Cache the result
        self.cache[f"result:{validated['content_hash']}"] = result

        print("  4. Python -> Express: AI result")
        print("  5. Express -> React: JSON response")

        return {"status": 200, "result": result}


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("MERN + AI Integration Guide")
    print("=" * 60)

    # --- Demo 1: Architecture ---
    print("\n--- AI Microservices Architecture ---")
    services = design_microservices_architecture()
    for svc in services:
        print(f"  {svc.name} (:{svc.port}) - {svc.description}")
        for ep in svc.endpoints:
            print(f"    {ep}")

    # --- Demo 2: Full request flow ---
    print("\n--- Full Request Flow Simulation ---")
    demo = MERNAIIntegrationDemo()

    # Normal request
    print("\nRequest 1 (normal):")
    result = demo.full_request_flow({
        "api_key": "sk-test-123",
        "user_id": "user-1",
        "text": "This is a long article about AI and MERN integration...",
    })
    print(f"  Result: {json.dumps(result, indent=2)}")

    # Cached request (same text)
    print("\nRequest 2 (cache hit):")
    result2 = demo.full_request_flow({
        "api_key": "sk-test-123",
        "user_id": "user-1",
        "text": "This is a long article about AI and MERN integration...",
    })
    print(f"  Result: cached={result2.get('cached')}")

    # Unauthorized request
    print("\nRequest 3 (no auth):")
    result3 = demo.full_request_flow({"text": "test"})
    print(f"  Result: {result3}")

    # --- Demo 3: Show code examples ---
    print("\n--- Express API Gateway Code ---")
    print(generate_express_gateway()[:500] + "...")

    print("\n--- Docker Compose Full Stack ---")
    print(generate_docker_compose_full_stack()[:500] + "...")

    print("\n" + "=" * 60)
    print("Key Integration Patterns for MERN Developers:")
    print("=" * 60)
    print("""
    1. Express as API Gateway: Proxy AI requests, handle auth/rate-limiting
    2. WebSocket/SSE: Stream AI responses token-by-token to React
    3. Message Queues: For heavy AI tasks, don't block Express
    4. Microservices: One Python service per AI capability
    5. Caching: Cache AI responses in Redis (saves money!)
    6. React Hooks: useAIChat, useAISummarize, useAIStream

    Your MERN skills directly transfer:
    - Express middleware -> FastAPI Depends()
    - Socket.IO -> WebSocket/SSE
    - Mongoose models -> Pydantic models
    - npm scripts -> Makefile / docker-compose
    - Vercel deploy -> Railway deploy (same git-push workflow)
    """)
