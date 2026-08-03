# Chapter 16: FastAPI - Authentication (JWT)

## JWT Auth in FastAPI

FastAPI has built-in OAuth2 support. This will feel very familiar from MERN.

## Setup

```bash
pip install python-jose[cryptography] passlib[bcrypt]
```

## Project Structure

```
fastapi_auth/
├── main.py
├── database.py
├── models.py
├── schemas.py
├── crud.py
├── auth.py             # Auth utilities
└── requirements.txt
```

## Auth Utilities

```python
# auth.py
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from database import get_db
import models

# Config
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Password hashing (like bcrypt in Node.js)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 scheme (tells FastAPI where to find the token)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Like jwt.sign() in Node.js"""
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    """Like authMiddleware in Express - extracts user from JWT"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        # Like jwt.verify() in Node.js
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user is None:
        raise credentials_exception
    return user
```

## Schemas

```python
# schemas.py
from pydantic import BaseModel
from datetime import datetime

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime

    model_config = {"from_attributes": True}

class Token(BaseModel):
    access_token: str
    token_type: str

class LoginRequest(BaseModel):
    email: str
    password: str
```

## Auth Routes

```python
# main.py
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import engine, get_db, Base
from auth import hash_password, verify_password, create_access_token, get_current_user
from schemas import UserCreate, UserResponse, Token, LoginRequest
from datetime import timedelta
import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Register
@app.post("/api/auth/register", response_model=UserResponse, status_code=201)
def register(user: UserCreate, db: Session = Depends(get_db)):
    # Check if user exists
    existing = db.query(models.User).filter(models.User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Create user
    db_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=hash_password(user.password)
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# Login
@app.post("/api/auth/login", response_model=Token)
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == login_data.email).first()

    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    access_token = create_access_token(
        data={"sub": user.id},
        expires_delta=timedelta(minutes=30)
    )
    return {"access_token": access_token, "token_type": "bearer"}

# Protected route (like router.get('/me', authMiddleware, getMe))
@app.get("/api/auth/me", response_model=UserResponse)
def get_me(current_user: models.User = Depends(get_current_user)):
    return current_user
```

## Protecting Routes

```python
# Any route that needs authentication:
@app.post("/api/posts", response_model=PostResponse)
def create_post(
    post: PostCreate,
    current_user: models.User = Depends(get_current_user),  # Auth required!
    db: Session = Depends(get_db)
):
    db_post = models.Post(**post.model_dump(), author_id=current_user.id)
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post

# Only allow author to update
@app.put("/api/posts/{post_id}", response_model=PostResponse)
def update_post(
    post_id: int,
    post: PostUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not db_post:
        raise HTTPException(status_code=404, detail="Post not found")
    if db_post.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    update_data = post.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_post, key, value)
    db.commit()
    db.refresh(db_post)
    return db_post
```

## Role-Based Access (Like Admin Middleware)

```python
# auth.py
def get_admin_user(current_user: models.User = Depends(get_current_user)):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

# Usage:
@app.delete("/api/users/{user_id}")
def delete_user(
    user_id: int,
    admin: models.User = Depends(get_admin_user),  # Admin only!
    db: Session = Depends(get_db)
):
    pass
```

## Express vs FastAPI Auth Comparison

**Express:**
```javascript
// Middleware
const auth = (req, res, next) => {
    const token = req.headers.authorization?.split(' ')[1];
    const decoded = jwt.verify(token, SECRET);
    req.user = await User.findById(decoded.id);
    next();
};

router.get('/me', auth, (req, res) => {
    res.json(req.user);
});
```

**FastAPI:**
```python
# Dependency
def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    user = db.query(User).get(payload["sub"])
    return user

@app.get("/me")
def get_me(user: User = Depends(get_current_user)):
    return user
```

## Practice Exercise

1. Implement full register/login flow
2. Create protected CRUD endpoints for posts
3. Add role-based access (admin can delete any post)
4. Test auth flow using Swagger UI (the lock icon in `/docs`)

## Next Chapter
[Chapter 17: FastAPI - Async & Advanced Features](17_fastapi_async.md)
