# Chapter 13: FastAPI - Introduction & Setup

## FastAPI = Modern, Fast, Type-Safe APIs

FastAPI is the newest of the three frameworks. Think of it as **Express + TypeScript + auto-generated Swagger docs**.

## Why FastAPI?

| Feature                  | Flask        | Django      | FastAPI        |
|--------------------------|--------------|-------------|----------------|
| Speed                    | Medium       | Medium      | Very Fast      |
| Async support            | Limited      | Added later | Native         |
| Auto API docs            | No           | No          | Yes (Swagger)  |
| Type validation          | Manual       | Serializers | Automatic      |
| Learning curve           | Easy         | Steep       | Easy-Medium    |
| Best for                 | Simple apps  | Full apps   | APIs           |

## Install

```bash
mkdir fastapi_basics
cd fastapi_basics
python -m venv venv
venv\Scripts\activate

pip install fastapi uvicorn[standard]
pip freeze > requirements.txt
```

- **fastapi** - The framework
- **uvicorn** - ASGI server (like nodemon for Python async apps)

## Your First FastAPI App

```python
# main.py
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Hello, FastAPI!"}

@app.get("/about")
def about():
    return {"page": "About"}
```

Run it:
```bash
uvicorn main:app --reload
# Visit http://127.0.0.1:8000
# Visit http://127.0.0.1:8000/docs    <- FREE Swagger UI!
# Visit http://127.0.0.1:8000/redoc   <- FREE ReDoc!
```

## Express vs FastAPI Comparison

**Express.js:**
```javascript
app.get('/users/:id', (req, res) => {
    const id = parseInt(req.params.id);
    res.json({ user_id: id });
});
```

**FastAPI:**
```python
@app.get("/users/{id}")
def get_user(id: int):  # Type hint = auto validation!
    return {"user_id": id}
```

FastAPI automatically:
- Validates `id` is an integer
- Returns 422 error with details if validation fails
- Documents it in Swagger

## Path Parameters

```python
@app.get("/users/{user_id}")
def get_user(user_id: int):
    return {"user_id": user_id}

@app.get("/users/{user_id}/posts/{post_id}")
def get_user_post(user_id: int, post_id: int):
    return {"user_id": user_id, "post_id": post_id}

# Enum for fixed options
from enum import Enum

class UserRole(str, Enum):
    admin = "admin"
    user = "user"
    moderator = "moderator"

@app.get("/roles/{role}")
def get_role(role: UserRole):
    return {"role": role}
```

## Query Parameters

```python
# /items?skip=0&limit=10
@app.get("/items")
def get_items(skip: int = 0, limit: int = 10):
    return {"skip": skip, "limit": limit}

# Optional query params
from typing import Optional

@app.get("/search")
def search(q: str, category: Optional[str] = None, page: int = 1):
    return {"query": q, "category": category, "page": page}
```

## Request Body with Pydantic (Like TypeScript Interfaces + Joi)

This is FastAPI's killer feature. Define data shapes with automatic validation.

```python
from pydantic import BaseModel, EmailStr
from typing import Optional

# Like a TypeScript interface + Joi schema combined
class UserCreate(BaseModel):
    username: str
    email: str
    age: int
    bio: Optional[str] = None

class UserResponse(BaseModel):
    id: int
    username: str
    email: str

@app.post("/users", response_model=UserResponse)
def create_user(user: UserCreate):
    # user is already validated!
    # user.username, user.email, etc. are type-safe
    return {"id": 1, **user.model_dump()}
```

**TypeScript equivalent:**
```typescript
interface UserCreate {
    username: string;
    email: string;
    age: number;
    bio?: string;
}

interface UserResponse {
    id: number;
    username: string;
    email: string;
}
```

## HTTP Methods

```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Item(BaseModel):
    name: str
    price: float
    in_stock: bool = True

# In-memory database (like an array in Express)
items_db = []

@app.get("/items")
def get_items():
    return items_db

@app.get("/items/{item_id}")
def get_item(item_id: int):
    return items_db[item_id]

@app.post("/items", status_code=201)
def create_item(item: Item):
    items_db.append(item.model_dump())
    return item

@app.put("/items/{item_id}")
def update_item(item_id: int, item: Item):
    items_db[item_id] = item.model_dump()
    return item

@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    deleted = items_db.pop(item_id)
    return {"deleted": deleted}
```

## Auto-Generated API Docs

Visit these URLs automatically:
- `http://localhost:8000/docs` - Swagger UI (interactive testing)
- `http://localhost:8000/redoc` - ReDoc (clean documentation)

No setup needed. This is something you'd need Swagger/OpenAPI packages for in Express.

## Practice Exercise

1. Create a FastAPI app with a `Book` model (title, author, price, published)
2. Implement all CRUD endpoints
3. Add query parameters for filtering (`/books?author=tolkien&min_price=10`)
4. Test everything using the auto-generated Swagger docs at `/docs`

## Next Chapter
[Chapter 14: FastAPI - Pydantic & Validation](14_fastapi_pydantic.md)
