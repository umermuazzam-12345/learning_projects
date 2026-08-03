# Chapter 6: Django - Introduction & Setup

## Django = The "Batteries Included" Framework

If Flask is Express.js, Django is like **Next.js + Express + Mongoose + Admin Panel** all built-in.

## What Django Gives You Out of the Box

| Feature              | MERN Equivalent                     |
|----------------------|-------------------------------------|
| Django ORM           | Mongoose                            |
| Django Admin         | No equivalent (you'd build it)      |
| Django Auth          | Passport.js + bcrypt                |
| Django Templates     | EJS/Handlebars                      |
| Django Forms         | Formik/React Hook Form (server-side)|
| Django Migrations    | Mongoose doesn't need them (NoSQL)  |
| URL Routing          | Express Router                      |
| Middleware            | Express Middleware                   |

## Install Django

```bash
mkdir django_basics
cd django_basics
python -m venv venv
venv\Scripts\activate

pip install django
pip freeze > requirements.txt
```

## Create a Django Project

```bash
# This creates the project structure (like npx create-react-app)
django-admin startproject myproject .

# The dot (.) creates it in current directory
```

This creates:
```
django_basics/
├── manage.py           # CLI tool (like package.json scripts)
├── myproject/
│   ├── __init__.py
│   ├── settings.py     # All config (like .env + config files combined)
│   ├── urls.py         # Root URL config (like main Express router)
│   ├── asgi.py         # Async server config
│   └── wsgi.py         # Web server config
└── requirements.txt
```

## Create a Django App

Django projects contain multiple **apps**. Think of apps as feature modules.

```bash
python manage.py startapp blog
```

This creates:
```
blog/
├── __init__.py
├── admin.py        # Admin panel configuration
├── apps.py         # App configuration
├── models.py       # Database models (like Mongoose schemas)
├── tests.py        # Tests
├── views.py        # Route handlers (like Express controllers)
└── migrations/     # Database migration files
    └── __init__.py
```

## Register the App

```python
# myproject/settings.py
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "blog",  # Add your app here!
]
```

## Run the Development Server

```bash
python manage.py runserver
# Visit http://127.0.0.1:8000
```

## Django's MVT Pattern

Django uses **Model-View-Template** (MVT), similar to MVC:

| MVC (Express)  | MVT (Django)    | Purpose                    |
|-----------------|-----------------|----------------------------|
| Model           | Model           | Database structure         |
| View            | Template        | What the user sees (HTML)  |
| Controller      | View            | Business logic / handlers  |

**Note:** Django's "View" is like Express's "Controller" (route handler). Confusing, but important to remember.

## Your First View (Route Handler)

```python
# blog/views.py
from django.http import HttpResponse, JsonResponse

def home(request):
    return HttpResponse("Hello, Django!")

def about(request):
    return HttpResponse("About Page")

def api_users(request):
    users = [{"name": "Alice"}, {"name": "Bob"}]
    return JsonResponse({"users": users})
```

## URL Configuration

```python
# blog/urls.py (create this file)
from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("api/users/", views.api_users, name="api-users"),
]
```

```python
# myproject/urls.py (main URL config)
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),      # Built-in admin panel!
    path("", include("blog.urls")),        # Include blog app URLs
]
```

**Express equivalent:**
```javascript
// This is what you're doing in Django:
app.use('/admin', adminRoutes);       // Built-in!
app.use('/', blogRoutes);
```

## Key manage.py Commands

```bash
# Run server (like npm start)
python manage.py runserver

# Create migration files (when you change models)
python manage.py makemigrations

# Apply migrations to database
python manage.py migrate

# Create admin superuser
python manage.py createsuperuser

# Open Django shell (like Node REPL but with your app loaded)
python manage.py shell

# Create a new app
python manage.py startapp appname
```

## Practice Exercise

1. Create a Django project called `mysite`
2. Create an app called `pages`
3. Add three views: home, about, contact
4. Wire up the URLs
5. Run the server and test all routes

## Next Chapter
[Chapter 7: Django - Models & Database](07_django_models.md)
