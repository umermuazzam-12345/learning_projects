# Chapter 3: Flask - Forms & Database (SQLAlchemy)

## SQLAlchemy = Mongoose for SQL Databases

In MERN, you use Mongoose to define schemas and interact with MongoDB.
In Flask, **SQLAlchemy** is the ORM for SQL databases (SQLite, PostgreSQL, MySQL).

## Setup

```bash
pip install flask-sqlalchemy
```

## Configuration

```python
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# SQLite (like MongoDB local) - stores data in a file
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SECRET_KEY"] = "your-secret-key"  # Like JWT_SECRET

db = SQLAlchemy(app)
```

## Defining Models (Mongoose Schema vs SQLAlchemy Model)

**Mongoose (what you know):**
```javascript
const userSchema = new mongoose.Schema({
    username: { type: String, required: true, unique: true },
    email: { type: String, required: true },
    age: { type: Number, default: 0 },
    created_at: { type: Date, default: Date.now }
});
const User = mongoose.model('User', userSchema);
```

**SQLAlchemy (Flask):**
```python
from datetime import datetime

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)          # Auto-increment ID (like MongoDB _id)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), nullable=False)
    age = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "age": self.age
        }

    def __repr__(self):
        return f"<User {self.username}>"
```

## Create the Database

```python
# Run once to create tables
with app.app_context():
    db.create_all()
```

## CRUD Operations Comparison

### Create
```python
# Mongoose: User.create({ username: "alice", email: "alice@mail.com" })
# SQLAlchemy:
new_user = User(username="alice", email="alice@mail.com")
db.session.add(new_user)
db.session.commit()
```

### Read
```python
# Mongoose: User.find()
# SQLAlchemy:
users = User.query.all()

# Mongoose: User.findById(id)
# SQLAlchemy:
user = User.query.get(id)           # By primary key
user = db.session.get(User, id)     # Newer syntax

# Mongoose: User.findOne({ username: "alice" })
# SQLAlchemy:
user = User.query.filter_by(username="alice").first()

# Mongoose: User.find({ age: { $gte: 18 } })
# SQLAlchemy:
users = User.query.filter(User.age >= 18).all()
```

### Update
```python
# Mongoose: User.findByIdAndUpdate(id, { age: 26 })
# SQLAlchemy:
user = db.session.get(User, id)
user.age = 26
db.session.commit()
```

### Delete
```python
# Mongoose: User.findByIdAndDelete(id)
# SQLAlchemy:
user = db.session.get(User, id)
db.session.delete(user)
db.session.commit()
```

## Full CRUD API Example

```python
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), nullable=False)

    def to_dict(self):
        return {"id": self.id, "username": self.username, "email": self.email}

# Create tables
with app.app_context():
    db.create_all()

# GET all users
@app.route("/api/users", methods=["GET"])
def get_users():
    users = User.query.all()
    return jsonify([u.to_dict() for u in users])

# GET single user
@app.route("/api/users/<int:id>", methods=["GET"])
def get_user(id):
    user = db.session.get(User, id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user.to_dict())

# POST create user
@app.route("/api/users", methods=["POST"])
def create_user():
    data = request.get_json()
    new_user = User(username=data["username"], email=data["email"])
    db.session.add(new_user)
    db.session.commit()
    return jsonify(new_user.to_dict()), 201

# PUT update user
@app.route("/api/users/<int:id>", methods=["PUT"])
def update_user(id):
    user = db.session.get(User, id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    data = request.get_json()
    user.username = data.get("username", user.username)
    user.email = data.get("email", user.email)
    db.session.commit()
    return jsonify(user.to_dict())

# DELETE user
@app.route("/api/users/<int:id>", methods=["DELETE"])
def delete_user(id):
    user = db.session.get(User, id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "User deleted"})

if __name__ == "__main__":
    app.run(debug=True)
```

## Handling Forms (HTML Forms)

```python
from flask import Flask, render_template, request, redirect, url_for

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]  # Like req.body.username
        email = request.form["email"]
        new_user = User(username=username, email=email)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for("get_users"))
    return render_template("register.html")
```

**register.html:**
```html
<form method="POST" action="/register">
    <input type="text" name="username" placeholder="Username" required>
    <input type="email" name="email" placeholder="Email" required>
    <button type="submit">Register</button>
</form>
```

## Practice Exercise

Build a **Task Manager API** with:
1. Task model (id, title, description, completed, created_at)
2. All CRUD endpoints
3. A filter endpoint: `GET /api/tasks?completed=true`

## Next Chapter
[Chapter 4: Flask - Authentication & Blueprints](04_flask_auth_blueprints.md)
