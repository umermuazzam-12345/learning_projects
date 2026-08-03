# Chapter 10: Django - Authentication

## Django Auth = Built-In Everything

Django comes with a complete auth system. No need to install Passport.js, bcrypt, or JWT packages.

What's included:
- User model (username, email, password, is_staff, is_superuser)
- Login / Logout views
- Password hashing (automatic!)
- Password reset via email
- Permission system
- Session management

## Built-In Auth URLs

```python
# myproject/urls.py
from django.contrib.auth import views as auth_views

urlpatterns = [
    # ...
    path("login/", auth_views.LoginView.as_view(template_name="auth/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]
```

```python
# settings.py
LOGIN_REDIRECT_URL = "/"          # After login, go here
LOGOUT_REDIRECT_URL = "/"         # After logout, go here
LOGIN_URL = "/login/"             # Redirect here if not logged in
```

## Login Template

```html
<!-- templates/auth/login.html -->
{% extends "base.html" %}

{% block content %}
<h1>Login</h1>
<form method="POST">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Login</button>
</form>
<p>Don't have an account? <a href="{% url 'register' %}">Register</a></p>
{% endblock %}
```

## Custom Registration View

```python
# accounts/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login

def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Auto login after register
            return redirect("home")
    else:
        form = UserCreationForm()
    return render(request, "auth/register.html", {"form": form})
```

## Custom Registration Form

```python
# accounts/forms.py
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class CustomRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]
```

## Protecting Views (Like Auth Middleware)

### Function-Based Views

```python
from django.contrib.auth.decorators import login_required

# Like: router.get('/dashboard', authMiddleware, dashboard)
@login_required
def dashboard(request):
    return render(request, "dashboard.html")

# Only staff users
from django.contrib.admin.views.decorators import staff_member_required

@staff_member_required
def admin_dashboard(request):
    return render(request, "admin_dashboard.html")
```

### Class-Based Views

```python
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    fields = ["title", "content"]

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

# Only allow the author to edit their own post
class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Post
    fields = ["title", "content"]

    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author
```

## Accessing Current User

```python
# In views (like req.user in Express)
def my_view(request):
    user = request.user              # Current user
    if request.user.is_authenticated:
        print(request.user.username)
```

```html
<!-- In templates -->
{% if user.is_authenticated %}
    <p>Welcome, {{ user.username }}!</p>
    <a href="{% url 'logout' %}">Logout</a>
{% else %}
    <a href="{% url 'login' %}">Login</a>
{% endif %}
```

## Custom User Model (Recommended for New Projects)

```python
# accounts/models.py
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
```

```python
# settings.py
AUTH_USER_MODEL = "accounts.CustomUser"  # Must set BEFORE first migration!
```

## Permissions

```python
from django.contrib.auth.decorators import permission_required

@permission_required("blog.add_post")
def create_post(request):
    pass

# In templates
{% if perms.blog.add_post %}
    <a href="{% url 'post-create' %}">New Post</a>
{% endif %}
```

## Practice Exercise

1. Set up login and registration
2. Create a profile page (login required)
3. Only let post authors edit/delete their posts
4. Show different nav links for logged-in vs anonymous users
5. Bonus: Create a custom user model with a bio field

## Next Chapter
[Chapter 11: Django - REST API with DRF](11_django_rest_api.md)
