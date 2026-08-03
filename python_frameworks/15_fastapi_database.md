# Chapter 15: FastAPI - Database with SQLAlchemy

## FastAPI + SQLAlchemy = Express + Mongoose (but SQL)

FastAPI doesn't have a built-in ORM. You use **SQLAlchemy** (same as Flask) or **SQLModel** (made by the FastAPI creator).

## Setup

```bash
pip install sqlalchemy aiosqlite
```

## Project Structure

```
fastapi_db/
├── main.py
├── database.py         # DB connection (like db.js in Express)
├── models.py           # SQLAlchemy models
├── schemas.py          # Pydantic schemas (request/response)
├── crud.py             # Database operations
└── requirements.txt
```

## Step 1: Database Connection

```python
# database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

DATABASE_URL = "sqlite:///./app.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

# Dependency to get DB session (like middleware in Express)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

## Step 2: SQLAlchemy Models

```python
# models.py
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(80), unique=True, index=True)
    email = Column(String(120), unique=True, index=True)
    hashed_password = Column(String(128))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    posts = relationship("Post", back_populates="author")

class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200))
    content = Column(Text)
    published = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    author_id = Column(Integer, ForeignKey("users.id"))

    author = relationship("User", back_populates="posts")
```

## Step 3: Pydantic Schemas

```python
# schemas.py
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

# --- User Schemas ---
class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}  # Allows reading from ORM objects

# --- Post Schemas ---
class PostCreate(BaseModel):
    title: str
    content: str
    published: bool = False

class PostUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    published: Optional[bool] = None

class PostResponse(BaseModel):
    id: int
    title: str
    content: str
    published: bool
    created_at: datetime
    author: UserResponse

    model_config = {"from_attributes": True}
```

## Step 4: CRUD Operations

```python
# crud.py
from sqlalchemy.orm import Session
from models import User, Post
from schemas import UserCreate, PostCreate, PostUpdate
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# --- Users ---
def create_user(db: Session, user: UserCreate):
    hashed_password = pwd_context.hash(user.password)
    db_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)  # Reload from DB to get id, created_at, etc.
    return db_user

def get_user(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

def get_users(db: Session, skip: int = 0, limit: int = 10):
    return db.query(User).offset(skip).limit(limit).all()

# --- Posts ---
def create_post(db: Session, post: PostCreate, user_id: int):
    db_post = Post(**post.model_dump(), author_id=user_id)
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post

def get_posts(db: Session, skip: int = 0, limit: int = 10):
    return db.query(Post).offset(skip).limit(limit).all()

def get_post(db: Session, post_id: int):
    return db.query(Post).filter(Post.id == post_id).first()

def update_post(db: Session, post_id: int, post: PostUpdate):
    db_post = db.query(Post).filter(Post.id == post_id).first()
    update_data = post.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_post, key, value)
    db.commit()
    db.refresh(db_post)
    return db_post

def delete_post(db: Session, post_id: int):
    db_post = db.query(Post).filter(Post.id == post_id).first()
    db.delete(db_post)
    db.commit()
    return db_post
```

## Step 5: Main App with Routes

```python
# main.py
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import engine, get_db, Base
from schemas import UserCreate, UserResponse, PostCreate, PostUpdate, PostResponse
import crud
import models

# Create tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Blog API")

# --- User Routes ---
@app.post("/api/users", response_model=UserResponse, status_code=201)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_user(db=db, user=user)

@app.get("/api/users", response_model=list[UserResponse])
def get_users(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    return crud.get_users(db, skip=skip, limit=limit)

@app.get("/api/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = crud.get_user(db, user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# --- Post Routes ---
@app.post("/api/posts", response_model=PostResponse, status_code=201)
def create_post(post: PostCreate, user_id: int, db: Session = Depends(get_db)):
    return crud.create_post(db=db, post=post, user_id=user_id)

@app.get("/api/posts", response_model=list[PostResponse])
def get_posts(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    return crud.get_posts(db, skip=skip, limit=limit)

@app.get("/api/posts/{post_id}", response_model=PostResponse)
def get_post(post_id: int, db: Session = Depends(get_db)):
    post = crud.get_post(db, post_id=post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post

@app.put("/api/posts/{post_id}", response_model=PostResponse)
def update_post(post_id: int, post: PostUpdate, db: Session = Depends(get_db)):
    db_post = crud.get_post(db, post_id=post_id)
    if not db_post:
        raise HTTPException(status_code=404, detail="Post not found")
    return crud.update_post(db=db, post_id=post_id, post=post)

@app.delete("/api/posts/{post_id}")
def delete_post(post_id: int, db: Session = Depends(get_db)):
    db_post = crud.get_post(db, post_id=post_id)
    if not db_post:
        raise HTTPException(status_code=404, detail="Post not found")
    crud.delete_post(db=db, post_id=post_id)
    return {"message": "Post deleted"}
```

## Understanding Depends() - FastAPI's Dependency Injection

`Depends(get_db)` is like Express middleware but more flexible:

```python
# Express middleware:
# app.use((req, res, next) => { req.db = getDB(); next(); });

# FastAPI dependency:
def get_db():
    db = SessionLocal()
    try:
        yield db       # Provide the db session
    finally:
        db.close()     # Cleanup after request

# Used in routes:
@app.get("/users")
def get_users(db: Session = Depends(get_db)):
    # db is automatically injected!
    pass
```

## Practice Exercise

1. Add a `Comment` model (linked to Post and User)
2. Create CRUD operations for comments
3. Add endpoints to create and list comments for a post
4. Add pagination to all list endpoints

## Next Chapter
[Chapter 16: FastAPI - Authentication](16_fastapi_auth.md)
