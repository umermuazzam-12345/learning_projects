# Chapter 14: FastAPI - Pydantic & Validation

## Pydantic = TypeScript Types + Joi Validation Combined

Pydantic is FastAPI's validation engine. It's like having TypeScript interfaces that also validate at runtime.

## Basic Models

```python
from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr                                        # Auto email validation!
    password: str = Field(..., min_length=8)
    age: int = Field(..., ge=13, le=120)                   # >= 13, <= 120
    bio: Optional[str] = Field(None, max_length=500)

# Need to install: pip install pydantic[email]
```

**Joi equivalent:**
```javascript
const schema = Joi.object({
    username: Joi.string().min(3).max(50).required(),
    email: Joi.string().email().required(),
    password: Joi.string().min(8).required(),
    age: Joi.number().min(13).max(120).required(),
    bio: Joi.string().max(500).optional()
});
```

## Field Validations

```python
from pydantic import BaseModel, Field

class Product(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: str = Field(default="", max_length=1000)
    price: float = Field(..., gt=0)             # Greater than 0
    discount: float = Field(default=0, ge=0, le=100)  # 0-100
    quantity: int = Field(default=0, ge=0)       # >= 0
    tags: list[str] = Field(default=[])
```

## Custom Validators

```python
from pydantic import BaseModel, field_validator, model_validator

class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    confirm_password: str

    # Validate a single field
    @field_validator("username")
    @classmethod
    def username_alphanumeric(cls, v):
        if not v.isalnum():
            raise ValueError("Username must be alphanumeric")
        return v.lower()  # Transform: lowercase the username

    @field_validator("email")
    @classmethod
    def email_valid(cls, v):
        if "@" not in v:
            raise ValueError("Invalid email")
        return v.lower()

    # Validate multiple fields (like Joi .with())
    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self
```

## Nested Models

```python
class Address(BaseModel):
    street: str
    city: str
    country: str
    zip_code: str

class UserProfile(BaseModel):
    username: str
    email: str
    address: Address                    # Nested model
    tags: list[str] = []               # List of strings
    scores: dict[str, int] = {}        # Dict with string keys, int values

# Usage:
# {
#     "username": "john",
#     "email": "john@mail.com",
#     "address": {
#         "street": "123 Main St",
#         "city": "NYC",
#         "country": "US",
#         "zip_code": "10001"
#     },
#     "tags": ["developer", "python"]
# }
```

## Response Models (Control API Output)

```python
from pydantic import BaseModel
from typing import Optional

# What the client sends
class UserCreate(BaseModel):
    username: str
    email: str
    password: str        # Sensitive!

# What the API returns (no password!)
class UserResponse(BaseModel):
    id: int
    username: str
    email: str

# What's stored in DB
class UserInDB(BaseModel):
    id: int
    username: str
    email: str
    hashed_password: str

@app.post("/users", response_model=UserResponse)  # Only returns UserResponse fields
def create_user(user: UserCreate):
    # Even if you return extra fields, response_model filters them
    return {"id": 1, "username": user.username, "email": user.email, "password": "HIDDEN"}
    # Client receives: {"id": 1, "username": "...", "email": "..."}
    # password is NOT included because it's not in UserResponse
```

## Model Config

```python
class User(BaseModel):
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "username": "johndoe",
                    "email": "john@example.com",
                    "age": 25
                }
            ]
        }
    }

    username: str
    email: str
    age: int
```

## Common Patterns

### Pagination

```python
class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    pages: int

@app.get("/posts")
def get_posts(page: int = 1, size: int = 10):
    skip = (page - 1) * size
    # ... fetch from DB
    return {
        "items": posts,
        "total": total_count,
        "page": page,
        "pages": (total_count + size - 1) // size
    }
```

### Partial Updates (PATCH)

```python
class PostUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    published: Optional[bool] = None

@app.patch("/posts/{post_id}")
def update_post(post_id: int, post: PostUpdate):
    update_data = post.model_dump(exclude_unset=True)  # Only fields that were sent
    # update_data might be {"title": "New Title"} if only title was sent
    return {"updated": update_data}
```

## Error Responses

FastAPI auto-generates error responses when validation fails:

```json
{
    "detail": [
        {
            "type": "value_error",
            "loc": ["body", "age"],
            "msg": "Value error, age must be at least 13",
            "input": 10
        }
    ]
}
```

## Practice Exercise

1. Create models for an e-commerce API:
   - `ProductCreate` with validation (name, price > 0, category)
   - `ProductResponse` (no internal fields exposed)
   - `OrderCreate` with nested items
2. Add custom validators (price must be rounded to 2 decimals)
3. Create a `ProductUpdate` model for PATCH requests
4. Test validation by sending invalid data via `/docs`

## Next Chapter
[Chapter 15: FastAPI - Database with SQLAlchemy](15_fastapi_database.md)
