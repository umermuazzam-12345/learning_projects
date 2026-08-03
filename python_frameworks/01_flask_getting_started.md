# Chapter 1: Flask - Getting Started

## Install Flask

```bash
# Create project folder
mkdir flask_basics
cd flask_basics

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# Install Flask
pip install flask

# Save dependencies
pip freeze > requirements.txt
```

## Your First Flask App

Create `app.py`:

```python
from flask import Flask

app = Flask(__name__)

# This is like: app.get("/", (req, res) => res.send("Hello World"))
@app.route("/")
def home():
    return "Hello, World!"

@app.route("/about")
def about():
    return "About Page"

if __name__ == "__main__":
    app.run(debug=True, port=5000)
```

Run it:
```bash
python app.py
# Visit http://127.0.0.1:5000
```

## Express vs Flask Comparison

**Express.js:**
```javascript
const express = require('express');
const app = express();

app.get('/', (req, res) => {
    res.send('Hello World');
});

app.get('/users/:id', (req, res) => {
    const userId = req.params.id;
    res.json({ id: userId });
});

app.listen(5000);
```

**Flask:**
```python
from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return "Hello World"

@app.route("/users/<int:id>")
def get_user(id):
    return jsonify({"id": id})

if __name__ == "__main__":
    app.run(port=5000)
```

## Route Parameters

```python
# Dynamic routes (like Express :param)
@app.route("/users/<int:user_id>")
def get_user(user_id):
    return jsonify({"user_id": user_id})

# String parameter
@app.route("/users/<username>")
def get_by_name(username):
    return jsonify({"username": username})

# Multiple parameters
@app.route("/posts/<int:post_id>/comments/<int:comment_id>")
def get_comment(post_id, comment_id):
    return jsonify({"post": post_id, "comment": comment_id})
```

## HTTP Methods

```python
from flask import Flask, request, jsonify

app = Flask(__name__)

# GET (default)
@app.route("/users", methods=["GET"])
def get_users():
    return jsonify({"users": []})

# POST
@app.route("/users", methods=["POST"])
def create_user():
    data = request.get_json()  # Like req.body in Express
    return jsonify({"created": data}), 201

# PUT
@app.route("/users/<int:id>", methods=["PUT"])
def update_user(id):
    data = request.get_json()
    return jsonify({"updated": data})

# DELETE
@app.route("/users/<int:id>", methods=["DELETE"])
def delete_user(id):
    return jsonify({"deleted": id})
```

## Query Parameters

```python
# /search?q=python&page=1
@app.route("/search")
def search():
    query = request.args.get("q", "")        # Like req.query.q
    page = request.args.get("page", 1, type=int)
    return jsonify({"query": query, "page": page})
```

## Practice Exercise

Build a simple **Books API** with these routes:
1. `GET /books` - Return a list of books
2. `GET /books/<id>` - Return a single book
3. `POST /books` - Add a new book
4. `DELETE /books/<id>` - Delete a book

Use a Python list as your temporary database (like you'd use an array in Express before connecting MongoDB).

## Next Chapter
[Chapter 2: Flask - Templates & Static Files](02_flask_templates.md)
