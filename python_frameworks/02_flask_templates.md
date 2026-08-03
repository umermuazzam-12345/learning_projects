# Chapter 2: Flask - Templates & Static Files

## Jinja2 Templates (Flask's "React" for Server-Side Rendering)

In MERN, React handles the view. In Flask, **Jinja2** templates handle server-side rendering.
Think of Jinja2 as EJS/Handlebars but more powerful.

## Project Structure

```
flask_templates/
├── app.py
├── templates/          # Like views/ in Express
│   ├── base.html       # Layout template
│   ├── home.html
│   └── users.html
├── static/             # Like public/ in Express
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
└── requirements.txt
```

## Rendering Templates

```python
from flask import Flask, render_template

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("home.html", title="Home Page")

@app.route("/users")
def users():
    users_list = [
        {"name": "Alice", "age": 25},
        {"name": "Bob", "age": 30},
    ]
    return render_template("users.html", users=users_list)
```

## Jinja2 Syntax vs JSX

### Variables
```html
<!-- Jinja2 -->
<h1>{{ title }}</h1>
<p>Hello, {{ user.name }}</p>

<!-- JSX equivalent -->
<!-- <h1>{title}</h1> -->
<!-- <p>Hello, {user.name}</p> -->
```

### Conditionals
```html
<!-- Jinja2 -->
{% if user.is_admin %}
    <p>Welcome, Admin!</p>
{% elif user.is_staff %}
    <p>Welcome, Staff!</p>
{% else %}
    <p>Welcome, User!</p>
{% endif %}

<!-- JSX equivalent -->
<!-- {user.isAdmin ? <p>Welcome, Admin!</p> : <p>Welcome, User!</p>} -->
```

### Loops
```html
<!-- Jinja2 -->
<ul>
{% for user in users %}
    <li>{{ user.name }} - {{ user.age }}</li>
{% endfor %}
</ul>

<!-- JSX equivalent -->
<!-- {users.map(user => <li>{user.name} - {user.age}</li>)} -->
```

## Template Inheritance (Like React Layouts)

**base.html** (Layout component):
```html
<!DOCTYPE html>
<html>
<head>
    <title>{% block title %}My App{% endblock %}</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>
    <nav>
        <a href="/">Home</a>
        <a href="/users">Users</a>
    </nav>

    <main>
        {% block content %}{% endblock %}
    </main>

    <footer>
        <p>My Flask App</p>
    </footer>
</body>
</html>
```

**home.html** (Child template):
```html
{% extends "base.html" %}

{% block title %}Home{% endblock %}

{% block content %}
    <h1>{{ title }}</h1>
    <p>Welcome to the home page!</p>
{% endblock %}
```

**users.html**:
```html
{% extends "base.html" %}

{% block title %}Users{% endblock %}

{% block content %}
    <h1>Users List</h1>
    <ul>
    {% for user in users %}
        <li>{{ user.name }} ({{ user.age }})</li>
    {% else %}
        <li>No users found.</li>
    {% endfor %}
    </ul>
{% endblock %}
```

## Static Files

```html
<!-- CSS -->
<link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">

<!-- JavaScript -->
<script src="{{ url_for('static', filename='js/main.js') }}"></script>

<!-- Images -->
<img src="{{ url_for('static', filename='images/logo.png') }}">
```

## Flash Messages (Like Toast Notifications)

```python
from flask import flash, redirect, url_for

@app.route("/login", methods=["POST"])
def login():
    # ... login logic
    flash("Login successful!", "success")
    return redirect(url_for("home"))
```

In template:
```html
{% with messages = get_flashed_messages(with_categories=true) %}
    {% for category, message in messages %}
        <div class="alert alert-{{ category }}">{{ message }}</div>
    {% endfor %}
{% endwith %}
```

## Practice Exercise

Create a **Blog** app with:
1. A base template with navigation
2. Home page showing list of blog posts
3. Individual blog post page
4. A simple CSS stylesheet in static/

## Next Chapter
[Chapter 3: Flask - Forms & Database](03_flask_forms_database.md)
