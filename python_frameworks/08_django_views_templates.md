# Chapter 8: Django - Views & Templates

## Two Types of Views

### 1. Function-Based Views (FBV) - Like Express Route Handlers

```python
# blog/views.py
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from .models import Post

def post_list(request):
    posts = Post.objects.filter(published=True)
    return render(request, "blog/post_list.html", {"posts": posts})

def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)  # Auto 404 if not found
    return render(request, "blog/post_detail.html", {"post": post})
```

### 2. Class-Based Views (CBV) - Django's Power Feature

Think of CBVs as pre-built controllers with common CRUD logic baked in.

```python
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .models import Post

# GET /posts/ - List all posts
class PostListView(ListView):
    model = Post
    template_name = "blog/post_list.html"
    context_object_name = "posts"        # Variable name in template
    queryset = Post.objects.filter(published=True)
    paginate_by = 10                     # Built-in pagination!

# GET /posts/<pk>/ - Show single post
class PostDetailView(DetailView):
    model = Post
    template_name = "blog/post_detail.html"
    context_object_name = "post"

# GET/POST /posts/new/ - Create post form
class PostCreateView(CreateView):
    model = Post
    template_name = "blog/post_form.html"
    fields = ["title", "content"]
    success_url = "/posts/"

    def form_valid(self, form):
        form.instance.author = self.request.user  # Set author
        return super().form_valid(form)

# GET/POST /posts/<pk>/edit/ - Edit post form
class PostUpdateView(UpdateView):
    model = Post
    template_name = "blog/post_form.html"
    fields = ["title", "content"]
    success_url = "/posts/"

# GET/POST /posts/<pk>/delete/ - Delete confirmation
class PostDeleteView(DeleteView):
    model = Post
    template_name = "blog/post_confirm_delete.html"
    success_url = "/posts/"
```

## URL Configuration for CBVs

```python
# blog/urls.py
from django.urls import path
from .views import (
    PostListView, PostDetailView,
    PostCreateView, PostUpdateView, PostDeleteView
)

urlpatterns = [
    path("", PostListView.as_view(), name="post-list"),
    path("<int:pk>/", PostDetailView.as_view(), name="post-detail"),
    path("new/", PostCreateView.as_view(), name="post-create"),
    path("<int:pk>/edit/", PostUpdateView.as_view(), name="post-update"),
    path("<int:pk>/delete/", PostDeleteView.as_view(), name="post-delete"),
]
```

## Django Templates

### Template Directory Setup

```python
# myproject/settings.py
TEMPLATES = [
    {
        "DIRS": [BASE_DIR / "templates"],  # Global templates
        # ...
    }
]
```

### Project Structure

```
project/
├── templates/
│   └── base.html           # Global base template
├── blog/
│   └── templates/
│       └── blog/            # Namespaced! (like blog/post_list.html)
│           ├── post_list.html
│           ├── post_detail.html
│           ├── post_form.html
│           └── post_confirm_delete.html
```

### Base Template

```html
<!-- templates/base.html -->
<!DOCTYPE html>
<html>
<head>
    <title>{% block title %}My Blog{% endblock %}</title>
    {% load static %}
    <link rel="stylesheet" href="{% static 'css/style.css' %}">
</head>
<body>
    <nav>
        <a href="{% url 'post-list' %}">Home</a>
        {% if user.is_authenticated %}
            <a href="{% url 'post-create' %}">New Post</a>
            <a href="{% url 'logout' %}">Logout</a>
        {% else %}
            <a href="{% url 'login' %}">Login</a>
        {% endif %}
    </nav>

    <main>
        {% if messages %}
            {% for message in messages %}
                <div class="alert alert-{{ message.tags }}">{{ message }}</div>
            {% endfor %}
        {% endif %}

        {% block content %}{% endblock %}
    </main>
</body>
</html>
```

### Post List Template

```html
<!-- blog/templates/blog/post_list.html -->
{% extends "base.html" %}

{% block title %}All Posts{% endblock %}

{% block content %}
    <h1>Blog Posts</h1>

    {% for post in posts %}
        <article>
            <h2><a href="{% url 'post-detail' post.pk %}">{{ post.title }}</a></h2>
            <p>By {{ post.author.username }} | {{ post.created_at|date:"M d, Y" }}</p>
            <p>{{ post.content|truncatewords:30 }}</p>
        </article>
    {% empty %}
        <p>No posts yet.</p>
    {% endfor %}

    <!-- Built-in pagination -->
    {% if is_paginated %}
        <div class="pagination">
            {% if page_obj.has_previous %}
                <a href="?page={{ page_obj.previous_page_number }}">Previous</a>
            {% endif %}
            <span>Page {{ page_obj.number }} of {{ page_obj.paginator.num_pages }}</span>
            {% if page_obj.has_next %}
                <a href="?page={{ page_obj.next_page_number }}">Next</a>
            {% endif %}
        </div>
    {% endif %}
{% endblock %}
```

### Post Detail Template

```html
<!-- blog/templates/blog/post_detail.html -->
{% extends "base.html" %}

{% block title %}{{ post.title }}{% endblock %}

{% block content %}
    <article>
        <h1>{{ post.title }}</h1>
        <p>By {{ post.author.username }} | {{ post.created_at|date:"F d, Y" }}</p>
        <div>{{ post.content|linebreaks }}</div>

        {% if post.author == user %}
            <a href="{% url 'post-update' post.pk %}">Edit</a>
            <a href="{% url 'post-delete' post.pk %}">Delete</a>
        {% endif %}
    </article>
{% endblock %}
```

### Post Form Template (Used for both Create & Update)

```html
<!-- blog/templates/blog/post_form.html -->
{% extends "base.html" %}

{% block title %}{% if object %}Edit Post{% else %}New Post{% endif %}{% endblock %}

{% block content %}
    <h1>{% if object %}Edit Post{% else %}Create New Post{% endif %}</h1>

    <form method="POST">
        {% csrf_token %}
        {{ form.as_p }}
        <button type="submit">Save</button>
    </form>
{% endblock %}
```

## Template Filters (Like Pipes)

```html
{{ post.title|upper }}                  <!-- UPPERCASE -->
{{ post.title|lower }}                  <!-- lowercase -->
{{ post.title|title }}                  <!-- Title Case -->
{{ post.content|truncatewords:50 }}     <!-- First 50 words -->
{{ post.content|linebreaks }}           <!-- \n to <br>/<p> -->
{{ post.created_at|date:"M d, Y" }}    <!-- Mar 15, 2024 -->
{{ post.created_at|timesince }}         <!-- 2 hours ago -->
{{ users|length }}                      <!-- Array length -->
{{ price|floatformat:2 }}              <!-- 19.99 -->
```

## Practice Exercise

1. Create a complete blog with list, detail, create, edit, delete views
2. Use Class-Based Views
3. Add a base template with navigation
4. Add pagination to the post list
5. Show edit/delete buttons only for the post author

## Next Chapter
[Chapter 9: Django - Forms & Validation](09_django_forms.md)
