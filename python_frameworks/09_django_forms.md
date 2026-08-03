# Chapter 9: Django - Forms & Validation

## Django Forms = Server-Side Form Handling

In MERN, you validate on the frontend (React Hook Form / Formik) and backend (Joi / express-validator).
Django handles both form rendering AND validation server-side.

## Two Types of Forms

### 1. Regular Forms (Form)

```python
# blog/forms.py
from django import forms

class ContactForm(forms.Form):
    name = forms.CharField(max_length=100)
    email = forms.EmailField()
    message = forms.CharField(widget=forms.Textarea)

    # Custom validation (like Joi .custom())
    def clean_name(self):
        name = self.cleaned_data["name"]
        if len(name) < 2:
            raise forms.ValidationError("Name must be at least 2 characters.")
        return name
```

### 2. Model Forms (ModelForm) - The Common Choice

Auto-generates form fields from your model (like Mongoose schema -> form).

```python
# blog/forms.py
from django import forms
from .models import Post, Comment

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["title", "content", "published"]
        # exclude = ["author"]  # Alternative: exclude specific fields
        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter post title"
            }),
            "content": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5
            }),
        }
        labels = {
            "title": "Post Title",
            "content": "Post Content",
        }

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["text"]
        widgets = {
            "text": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Write a comment..."
            })
        }
```

## Using Forms in Views

### Function-Based View

```python
from django.shortcuts import render, redirect
from .forms import PostForm

def create_post(request):
    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)  # Don't save yet
            post.author = request.user       # Set author
            post.save()                      # Now save
            return redirect("post-list")
    else:
        form = PostForm()

    return render(request, "blog/post_form.html", {"form": form})
```

### Rendering Forms in Templates

```html
<!-- Method 1: Auto-render all fields -->
<form method="POST">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Submit</button>
</form>

<!-- Method 2: Render fields manually (more control) -->
<form method="POST">
    {% csrf_token %}

    <div class="field">
        <label for="{{ form.title.id_for_label }}">Title</label>
        {{ form.title }}
        {% if form.title.errors %}
            {% for error in form.title.errors %}
                <span class="error">{{ error }}</span>
            {% endfor %}
        {% endif %}
    </div>

    <div class="field">
        <label for="{{ form.content.id_for_label }}">Content</label>
        {{ form.content }}
        {% for error in form.content.errors %}
            <span class="error">{{ error }}</span>
        {% endfor %}
    </div>

    <button type="submit">Submit</button>
</form>

<!-- Method 3: Loop through fields -->
<form method="POST">
    {% csrf_token %}
    {% for field in form %}
        <div class="field">
            {{ field.label_tag }}
            {{ field }}
            {{ field.errors }}
        </div>
    {% endfor %}
    <button type="submit">Submit</button>
</form>
```

## CSRF Protection

Django requires CSRF tokens for POST requests (security feature).

```html
<form method="POST">
    {% csrf_token %}  <!-- Required! Like csurf middleware in Express -->
    ...
</form>
```

For APIs, you can exempt views:
```python
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def api_view(request):
    pass
```

## Validation

```python
class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["title", "content"]

    # Validate a single field
    def clean_title(self):
        title = self.cleaned_data["title"]
        if "spam" in title.lower():
            raise forms.ValidationError("No spam allowed!")
        return title

    # Validate multiple fields together
    def clean(self):
        cleaned_data = super().clean()
        title = cleaned_data.get("title")
        content = cleaned_data.get("content")

        if title and content and title == content:
            raise forms.ValidationError("Title and content cannot be the same.")
        return cleaned_data
```

## File Uploads

```python
# models.py
class Post(models.Model):
    title = models.CharField(max_length=200)
    image = models.ImageField(upload_to="posts/", blank=True, null=True)
```

```python
# settings.py
import os
MEDIA_URL = "/media/"
MEDIA_ROOT = os.path.join(BASE_DIR, "media")
```

```python
# views.py
def create_post(request):
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES)  # Include FILES!
        if form.is_valid():
            form.save()
            return redirect("post-list")
    else:
        form = PostForm()
    return render(request, "blog/post_form.html", {"form": form})
```

```html
<!-- Must include enctype for file uploads -->
<form method="POST" enctype="multipart/form-data">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Submit</button>
</form>
```

## Practice Exercise

1. Create a `ContactForm` with name, email, subject, message
2. Add custom validation (email must not be from spam domains)
3. Create a `PostForm` using ModelForm
4. Render the form manually with error messages
5. Handle file upload for post images

## Next Chapter
[Chapter 10: Django - Authentication](10_django_auth.md)
