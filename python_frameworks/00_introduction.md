# Chapter 0: Introduction - Python Web Frameworks for MERN Developers

## Why Learn Python Frameworks?

As a MERN stack developer, you already understand:
- REST APIs (Express.js -> Flask/FastAPI/Django REST)
- MVC/MVT patterns (React components -> Django templates)
- Database ORMs (Mongoose -> Django ORM / SQLAlchemy)
- Middleware concepts (Express middleware -> Django middleware)
- Package management (npm -> pip)

## The Three Frameworks

### Flask (Micro Framework)
- **Think of it as:** Express.js of Python
- Minimal, lightweight, flexible
- You build everything yourself (like Express)
- Best for: Small APIs, microservices, learning

### Django (Full-Stack Framework)
- **Think of it as:** Next.js + Express + Mongoose all-in-one
- Batteries included (admin panel, ORM, auth, forms)
- Opinionated project structure
- Best for: Large apps, rapid prototyping, admin-heavy apps

### FastAPI (Modern API Framework)
- **Think of it as:** Express.js with TypeScript-level type safety + built-in Swagger docs
- Async by default, blazing fast
- Auto-generates API documentation
- Best for: High-performance APIs, modern microservices

## Learning Path

```
Flask (Chapters 1-5)       -> Learn Python web basics
Django (Chapters 6-12)     -> Learn full-stack Python
FastAPI (Chapters 13-18)   -> Learn modern async APIs
```

## Prerequisites

- Python 3.10+ installed
- Basic Python knowledge (variables, functions, classes, lists, dicts)
- VS Code with Python extension
- Postman or Thunder Client for API testing

## Setup: Virtual Environments

Virtual environments in Python = isolated node_modules per project.

```bash
# Create a virtual environment (like a fresh node_modules)
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Deactivate when done
deactivate
```

## pip = npm for Python

| npm Command              | pip Equivalent                |
|--------------------------|-------------------------------|
| npm init                 | python -m venv venv           |
| npm install package      | pip install package           |
| npm install              | pip install -r requirements.txt |
| package.json             | requirements.txt              |
| npm install --save       | pip freeze > requirements.txt |

## Quick Python Refresher for MERN Devs

```python
# Variables (no let/const/var)
name = "hello"
port = 8000

# Dictionaries = JavaScript Objects
user = {"name": "John", "age": 25}

# Lists = JavaScript Arrays
items = [1, 2, 3]

# Functions
def greet(name):
    return f"Hello {name}"   # f-strings = template literals

# Classes
class User:
    def __init__(self, name):  # constructor
        self.name = name       # this.name = name

# Decorators (used heavily in all 3 frameworks)
# Think of them as higher-order functions wrapping your function
@some_decorator
def my_function():
    pass
# Same as: my_function = some_decorator(my_function)
```

## Next Chapter
[Chapter 1: Flask - Your First API](01_flask_getting_started.md)
