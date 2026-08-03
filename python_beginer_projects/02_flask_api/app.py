"""
Project 2: Flask REST API (like Express.js!)
=============================================
Learn: Flask framework, routes, request/response, JSON APIs
Python equivalent of: Express.js REST API

Setup: pip install flask
Run:   python app.py
Test:  Use Postman, curl, or your browser at http://127.0.0.1:5000

Flask is to Python what Express is to Node.js - lightweight & simple!
"""

from flask import Flask, jsonify, request

app = Flask(__name__)

# In-memory storage (like a simple array in Express)
books = [
    {"id": 1, "title": "Python Crash Course", "author": "Eric Matthes", "read": False},
    {"id": 2, "title": "Automate the Boring Stuff", "author": "Al Sweigart", "read": True},
]


# GET /books - like app.get('/books', (req, res) => {...}) in Express
@app.route("/books", methods=["GET"])
def get_books():
    return jsonify({"books": books, "total": len(books)})


# GET /books/<id> - like app.get('/books/:id', ...)
@app.route("/books/<int:book_id>", methods=["GET"])
def get_book(book_id):
    book = next((b for b in books if b["id"] == book_id), None)
    if book is None:
        return jsonify({"error": "Book not found"}), 404
    return jsonify(book)


# POST /books - like app.post('/books', ...)
@app.route("/books", methods=["POST"])
def add_book():
    data = request.get_json()  # Like req.body in Express (with body-parser)

    if not data or "title" not in data or "author" not in data:
        return jsonify({"error": "title and author are required"}), 400

    new_book = {
        "id": max(b["id"] for b in books) + 1 if books else 1,
        "title": data["title"],
        "author": data["author"],
        "read": data.get("read", False),  # .get() with default, like (data.read || false)
    }
    books.append(new_book)
    return jsonify(new_book), 201


# PUT /books/<id> - update a book
@app.route("/books/<int:book_id>", methods=["PUT"])
def update_book(book_id):
    book = next((b for b in books if b["id"] == book_id), None)
    if book is None:
        return jsonify({"error": "Book not found"}), 404

    data = request.get_json()
    book["title"] = data.get("title", book["title"])
    book["author"] = data.get("author", book["author"])
    book["read"] = data.get("read", book["read"])
    return jsonify(book)


# DELETE /books/<id>
@app.route("/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    global books
    original_len = len(books)
    books = [b for b in books if b["id"] != book_id]
    if len(books) < original_len:
        return jsonify({"message": "Book deleted"})
    return jsonify({"error": "Book not found"}), 404


# Home route
@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to the Book API!",
        "endpoints": {
            "GET /books": "List all books",
            "GET /books/<id>": "Get a single book",
            "POST /books": "Add a book (JSON body: title, author)",
            "PUT /books/<id>": "Update a book",
            "DELETE /books/<id>": "Delete a book",
        },
    })


if __name__ == "__main__":
    # debug=True is like nodemon - auto-restarts on file changes
    print("Starting Flask server... (like Express but Python!)")
    print("Visit: http://127.0.0.1:5000")
    app.run(debug=True)
