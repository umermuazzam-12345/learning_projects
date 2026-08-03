# Chapter 4: Flask - Authentication & Blueprints

## Blueprints = Express Router

In Express, you organize routes with `express.Router()`. In Flask, you use **Blueprints**.

**Express Router:**
```javascript
// routes/users.js
const router = express.Router();
router.get('/', getUsers);
router.post('/', createUser);
module.exports = router;

// app.js
app.use('/api/users', userRoutes);
```

**Flask Blueprint:**
```python
# routes/users.py
from flask import Blueprint, jsonify

users_bp = Blueprint("users", __name__)

@users_bp.route("/", methods=["GET"])
def get_users():
    return jsonify({"users": []})

@users_bp.route("/", methods=["POST"])
def create_user():
    return jsonify({"message": "created"}), 201
```

```python
# app.py
from flask import Flask
from routes.users import users_bp

app = Flask(__name__)
app.register_blueprint(users_bp, url_prefix="/api/users")
```

## Project Structure with Blueprints

```
flask_app/
├── app.py                  # Main app (like server.js)
├── config.py               # Configuration
├── models/
│   ├── __init__.py
│   └── user.py             # User model
├── routes/
│   ├── __init__.py
│   ├── auth.py             # Auth routes
│   └── users.py            # User routes
├── templates/
├── static/
└── requirements.txt
```

## Authentication with Flask-Login

Flask-Login manages user sessions (like Passport.js in Express).

```bash
pip install flask-login flask-bcrypt
```

### Setup

```python
# app.py
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt

app = Flask(__name__)
app.config["SECRET_KEY"] = "super-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = "auth.login"  # Redirect here if not logged in
```

### User Model

```python
# models/user.py
from flask_login import UserMixin

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)  # Hashed password

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))
```

### Auth Routes

```python
# routes/auth.py
from flask import Blueprint, request, redirect, url_for, render_template, flash
from flask_login import login_user, logout_user, login_required, current_user

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        # Hash password (like bcrypt.hash() in Node.js)
        hashed_pw = bcrypt.generate_password_hash(password).decode("utf-8")

        user = User(username=username, email=email, password=hashed_pw)
        db.session.add(user)
        db.session.commit()

        flash("Account created!", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        # Check password (like bcrypt.compare() in Node.js)
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)  # Creates session
            return redirect(url_for("home"))
        else:
            flash("Login failed. Check email/password.", "danger")

    return render_template("login.html")

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("home"))
```

### Protected Routes

```python
# Like Express middleware: router.get('/profile', authMiddleware, getProfile)
from flask_login import login_required, current_user

@app.route("/profile")
@login_required  # This is your auth middleware!
def profile():
    return render_template("profile.html", user=current_user)

@app.route("/dashboard")
@login_required
def dashboard():
    # current_user = the logged-in user (like req.user in Express)
    return f"Welcome {current_user.username}!"
```

## JWT Authentication (For APIs)

If you prefer JWT (like you use in MERN), use `flask-jwt-extended`:

```bash
pip install flask-jwt-extended
```

```python
from flask import Flask, request, jsonify
from flask_jwt_extended import (
    JWTManager, create_access_token,
    jwt_required, get_jwt_identity
)

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = "super-secret"  # Like JWT_SECRET in .env

jwt = JWTManager(app)

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data["email"]
    password = data["password"]

    user = User.query.filter_by(email=email).first()
    if user and bcrypt.check_password_hash(user.password, password):
        # Create JWT token (like jwt.sign() in Node.js)
        token = create_access_token(identity=user.id)
        return jsonify({"token": token})
    return jsonify({"error": "Invalid credentials"}), 401

@app.route("/api/profile", methods=["GET"])
@jwt_required()  # Like authMiddleware in Express
def profile():
    user_id = get_jwt_identity()  # Like req.user.id from decoded JWT
    user = db.session.get(User, user_id)
    return jsonify(user.to_dict())
```

## Practice Exercise

Build a **User Auth System** with:
1. Register and login with password hashing
2. Protected profile page
3. Organize routes using Blueprints (auth routes, user routes)
4. Bonus: Add JWT-based API authentication

## Next Chapter
[Chapter 5: Flask - Project: Build a REST API](05_flask_project.md)
