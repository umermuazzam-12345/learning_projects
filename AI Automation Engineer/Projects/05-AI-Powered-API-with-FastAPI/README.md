# AI-Powered API with FastAPI

A production-style REST API with AI capabilities, built with FastAPI. If you know Express, the code will feel very familiar -- with the bonus of auto-generated API docs.

## Endpoints

| Method | Endpoint                          | Description                      |
|--------|-----------------------------------|----------------------------------|
| GET    | `/api/health`                     | Health check                     |
| POST   | `/api/summarize`                  | Summarize text (paragraph/bullets/one-line) |
| POST   | `/api/sentiment`                  | Sentiment analysis with optional details |
| POST   | `/api/chat`                       | Chat with conversation history   |
| POST   | `/api/chat/stream`                | Streaming chat (Server-Sent Events) |
| GET    | `/api/usage`                      | Usage statistics                 |
| GET    | `/api/conversations/{id}`         | Get conversation history         |
| GET    | `/docs`                           | Swagger UI (auto-generated!)     |
| GET    | `/redoc`                          | ReDoc API documentation          |

## Setup

### 1. Install Dependencies

```bash
pip install fastapi uvicorn openai python-dotenv pydantic
```

### 2. Create Environment File

```bash
# .env
OPENAI_API_KEY=sk-your-openai-api-key-here
API_KEY=your-custom-api-key     # Optional
```

### 3. Run the Server

```bash
# Development (auto-reload on file changes, like nodemon)
uvicorn main:app --reload --port 8000

# Production
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 4. Open API Docs

Navigate to `http://localhost:8000/docs` for interactive Swagger UI.

## Testing with curl

```bash
# Health check
curl http://localhost:8000/api/health

# Summarize text
curl -X POST http://localhost:8000/api/summarize \
  -H "Content-Type: application/json" \
  -H "X-API-Key: demo-key-123" \
  -d '{"text": "Your text here...", "max_length": 100, "format": "bullets"}'

# Sentiment analysis
curl -X POST http://localhost:8000/api/sentiment \
  -H "Content-Type: application/json" \
  -H "X-API-Key: demo-key-123" \
  -d '{"text": "I love this product!", "detailed": true}'

# Chat (with conversation history)
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -H "X-API-Key: demo-key-123" \
  -d '{"message": "Hello!", "conversation_id": "my-session"}'

# Streaming chat (see tokens arrive in real-time)
curl -N -X POST http://localhost:8000/api/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"message": "Tell me about Python"}'

# Usage statistics
curl http://localhost:8000/api/usage -H "X-API-Key: demo-key-123"
```

## Express vs FastAPI Comparison

| Express                          | FastAPI                              |
|----------------------------------|--------------------------------------|
| `const app = express()`          | `app = FastAPI()`                    |
| `app.use(cors())`               | `app.add_middleware(CORSMiddleware)` |
| `app.use(express.json())`       | Built-in (automatic)                |
| `app.get('/path', handler)`      | `@app.get("/path")`                 |
| `req.body`                       | Pydantic model (auto-validated)     |
| `res.json({...})`               | `return {...}` (auto-serialized)    |
| `res.status(404).json()`        | `raise HTTPException(404)`          |
| Middleware functions              | `Depends()` dependency injection    |
| Swagger: manual setup            | Auto-generated at `/docs`           |
| TypeScript interfaces             | Pydantic models                     |

## API Authentication

Pass your API key in the `X-API-Key` header:

```bash
curl -H "X-API-Key: demo-key-123" http://localhost:8000/api/usage
```

Default demo keys: `demo-key-123`, `test-key-456`

## Features

- **Auto-generated API docs** at `/docs` and `/redoc`
- **Request validation** via Pydantic (like Joi/Zod but built-in)
- **API key authentication** via dependency injection
- **Rate limiting** (20 requests/minute per key)
- **Response caching** for repeated summarization queries
- **Conversation history** for chat sessions
- **Usage tracking** with token and cost estimates
- **SSE streaming** for real-time chat responses
- **CORS configured** for React frontend at localhost:3000
- **Global error handler** for consistent error responses

## Learning Objectives

1. **FastAPI fundamentals** -- routes, models, middleware (mapped to Express concepts)
2. **Pydantic validation** -- automatic request/response validation
3. **Dependency injection** -- FastAPI's approach to middleware
4. **Server-Sent Events** -- streaming AI responses to the frontend
5. **API design patterns** -- auth, rate limiting, caching, usage tracking
