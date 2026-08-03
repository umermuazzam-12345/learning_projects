# Chapter 5: Flask - Final Project: Blog REST API

## Project: Build a Complete Blog API

Apply everything you've learned. This is like building your first Express API but in Flask.

## Project Structure

```
flask_blog_api/
├── app.py
├── config.py
├── models/
│   ├── __init__.py
│   ├── user.py
│   └── post.py
├── routes/
│   ├── __init__.py
│   ├── auth.py
│   └── posts.py
├── requirements.txt
└── README.md
```

## Step 1: Configuration

```python
# config.py
import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///blog.db")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET", "jwt-secret-key")
```

## Step 2: Models

```python
# models/__init__.py
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
```

```python
# models/user.py
from models import db
from datetime import datetime

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    posts = db.relationship("Post", backref="author", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "created_at": self.created_at.isoformat()
        }
```

```python
# models/post.py
from models import db
from datetime import datetime

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "author": self.author.username,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }
```

## Step 3: Auth Routes

```python
# routes/auth.py
from flask import Blueprint, request, jsonify
from flask_bcrypt import Bcrypt
from flask_jwt_extended import create_access_token
from models import db
from models.user import User

auth_bp = Blueprint("auth", __name__)
bcrypt = Bcrypt()

@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    if User.query.filter_by(email=data["email"]).first():
        return jsonify({"error": "Email already exists"}), 400

    hashed_pw = bcrypt.generate_password_hash(data["password"]).decode("utf-8")
    user = User(
        username=data["username"],
        email=data["email"],
        password=hashed_pw
    )
    db.session.add(user)
    db.session.commit()

    token = create_access_token(identity=user.id)
    return jsonify({"user": user.to_dict(), "token": token}), 201

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data["email"]).first()

    if not user or not bcrypt.check_password_hash(user.password, data["password"]):
        return jsonify({"error": "Invalid credentials"}), 401

    token = create_access_token(identity=user.id)
    return jsonify({"user": user.to_dict(), "token": token})
```

## Step 4: Post Routes

```python
# routes/posts.py
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db
from models.post import Post

posts_bp = Blueprint("posts", __name__)

@posts_bp.route("/", methods=["GET"])
def get_posts():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)

    posts = Post.query.order_by(Post.created_at.desc()).paginate(
        page=page, per_page=per_page
    )

    return jsonify({
        "posts": [p.to_dict() for p in posts.items],
        "total": posts.total,
        "pages": posts.pages,
        "current_page": posts.page
    })

@posts_bp.route("/<int:id>", methods=["GET"])
def get_post(id):
    post = db.session.get(Post, id)
    if not post:
        return jsonify({"error": "Post not found"}), 404
    return jsonify(post.to_dict())

@posts_bp.route("/", methods=["POST"])
@jwt_required()
def create_post():
    user_id = get_jwt_identity()
    data = request.get_json()

    post = Post(title=data["title"], content=data["content"], user_id=user_id)
    db.session.add(post)
    db.session.commit()

    return jsonify(post.to_dict()), 201

@posts_bp.route("/<int:id>", methods=["PUT"])
@jwt_required()
def update_post(id):
    user_id = get_jwt_identity()
    post = db.session.get(Post, id)

    if not post:
        return jsonify({"error": "Post not found"}), 404
    if post.user_id != user_id:
        return jsonify({"error": "Unauthorized"}), 403

    data = request.get_json()
    post.title = data.get("title", post.title)
    post.content = data.get("content", post.content)
    db.session.commit()

    return jsonify(post.to_dict())

@posts_bp.route("/<int:id>", methods=["DELETE"])
@jwt_required()
def delete_post(id):
    user_id = get_jwt_identity()
    post = db.session.get(Post, id)

    if not post:
        return jsonify({"error": "Post not found"}), 404
    if post.user_id != user_id:
        return jsonify({"error": "Unauthorized"}), 403

    db.session.delete(post)
    db.session.commit()

    return jsonify({"message": "Post deleted"})
```

## Step 5: Main App

```python
# app.py
from flask import Flask
from flask_jwt_extended import JWTManager
from config import Config
from models import db
from routes.auth import auth_bp, bcrypt
from routes.posts import posts_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    bcrypt.init_app(app)
    JWTManager(app)

    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(posts_bp, url_prefix="/api/posts")

    # Create database tables
    with app.app_context():
        db.create_all()

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
```

## API Endpoints Summary

| Method | Endpoint            | Auth     | Description        |
|--------|---------------------|----------|--------------------|
| POST   | /api/auth/register  | No       | Register user      |
| POST   | /api/auth/login     | No       | Login user         |
| GET    | /api/posts          | No       | List posts         |
| GET    | /api/posts/:id      | No       | Get single post    |
| POST   | /api/posts          | Required | Create post        |
| PUT    | /api/posts/:id      | Required | Update own post    |
| DELETE | /api/posts/:id      | Required | Delete own post    |

## Testing with curl

```bash
# Register
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"john","email":"john@mail.com","password":"pass123"}'

# Login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"john@mail.com","password":"pass123"}'

# Create Post (use token from login response)
curl -X POST http://localhost:5000/api/posts \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d '{"title":"My First Post","content":"Hello World!"}'

# Get All Posts
curl http://localhost:5000/api/posts
```

## Flask Section Complete!

You now know:
- Routes, templates, static files
- Database with SQLAlchemy (like Mongoose)
- Authentication (sessions + JWT)
- Blueprints (like Express Router)
- Building a full REST API

## Next Chapter
[Chapter 6: Django - Introduction & Setup](06_django_intro.md)
