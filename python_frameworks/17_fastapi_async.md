# Chapter 17: FastAPI - Async & Advanced Features

## Async/Await in FastAPI

You already know async/await from JavaScript. FastAPI supports it natively.

**JavaScript:**
```javascript
app.get('/users', async (req, res) => {
    const users = await User.find();
    res.json(users);
});
```

**FastAPI:**
```python
@app.get("/users")
async def get_users(db: Session = Depends(get_db)):
    users = await db.execute(select(User))
    return users.scalars().all()
```

## When to Use async

```python
# Use async for I/O-bound operations (API calls, file reads, DB queries)
@app.get("/data")
async def get_data():
    async with httpx.AsyncClient() as client:
        response = await client.get("https://api.example.com/data")
    return response.json()

# Use sync for CPU-bound operations (calculations, data processing)
@app.get("/compute")
def compute():
    result = heavy_computation()
    return {"result": result}
```

## Async Database with SQLAlchemy

```bash
pip install sqlalchemy[asyncio] aiosqlite
```

```python
# database.py (async version)
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

DATABASE_URL = "sqlite+aiosqlite:///./app.db"

engine = create_async_engine(DATABASE_URL)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

async def get_db():
    async with async_session() as session:
        yield session
```

```python
# Async CRUD
from sqlalchemy import select

@app.get("/api/posts")
async def get_posts(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).order_by(Post.created_at.desc()))
    posts = result.scalars().all()
    return posts

@app.post("/api/posts")
async def create_post(post: PostCreate, db: AsyncSession = Depends(get_db)):
    db_post = Post(**post.model_dump())
    db.add(db_post)
    await db.commit()
    await db.refresh(db_post)
    return db_post
```

## Background Tasks

Run tasks after returning a response (like sending emails).

```python
from fastapi import BackgroundTasks

def send_email(email: str, message: str):
    # Simulate sending email
    import time
    time.sleep(5)  # This won't block the response!
    print(f"Email sent to {email}")

@app.post("/api/users")
async def create_user(
    user: UserCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    db_user = create_user_in_db(db, user)

    # Schedule email to be sent AFTER response is returned
    background_tasks.add_task(send_email, user.email, "Welcome!")

    return db_user  # Returns immediately, email sends in background
```

## Middleware

```python
from fastapi import Request
import time

# Like Express middleware: app.use((req, res, next) => { ... next(); })
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

# CORS middleware (like cors package in Express)
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Your React app
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Error Handling

```python
from fastapi import HTTPException
from fastapi.responses import JSONResponse
from fastapi import Request

# Raise HTTP errors (like res.status(404).json({...}) in Express)
@app.get("/users/{user_id}")
def get_user(user_id: int):
    user = find_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# Custom exception handler (like Express error middleware)
class ItemNotFoundError(Exception):
    def __init__(self, item_id: int):
        self.item_id = item_id

@app.exception_handler(ItemNotFoundError)
async def item_not_found_handler(request: Request, exc: ItemNotFoundError):
    return JSONResponse(
        status_code=404,
        content={"error": f"Item {exc.item_id} not found"}
    )
```

## File Upload

```python
from fastapi import UploadFile, File

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    contents = await file.read()
    # Save file
    with open(f"uploads/{file.filename}", "wb") as f:
        f.write(contents)
    return {"filename": file.filename, "size": len(contents)}

# Multiple files
@app.post("/upload-many")
async def upload_files(files: list[UploadFile] = File(...)):
    filenames = [f.filename for f in files]
    return {"filenames": filenames}
```

## WebSockets

```python
from fastapi import WebSocket

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    while True:
        data = await websocket.receive_text()
        await websocket.send_text(f"Echo: {data}")
```

## APIRouter (Like Express Router)

```python
# routes/posts.py
from fastapi import APIRouter, Depends
from auth import get_current_user

router = APIRouter(
    prefix="/api/posts",
    tags=["posts"],  # Groups endpoints in Swagger docs
)

@router.get("/")
def get_posts():
    return []

@router.post("/")
def create_post(user = Depends(get_current_user)):
    pass
```

```python
# main.py
from routes.posts import router as posts_router
from routes.auth import router as auth_router

app = FastAPI()
app.include_router(posts_router)
app.include_router(auth_router)
```

## Lifespan Events (Startup/Shutdown)

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: runs before the app starts
    print("Starting up...")
    # Initialize DB, cache, etc.
    yield
    # Shutdown: runs when the app stops
    print("Shutting down...")
    # Close connections, cleanup

app = FastAPI(lifespan=lifespan)
```

## Practice Exercise

1. Convert your CRUD app to use async database queries
2. Add a background task that logs every new post creation
3. Add CORS middleware for a React frontend
4. Add a file upload endpoint for post images
5. Create a simple WebSocket chat endpoint

## Next Chapter
[Chapter 18: FastAPI - Final Project](18_fastapi_project.md)
