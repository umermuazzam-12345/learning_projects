# Chapter 7: Django - Models & Database

## Django ORM vs Mongoose

Django's ORM works with SQL databases (SQLite by default, PostgreSQL for production).

## Defining Models

**Mongoose (what you know):**
```javascript
const postSchema = new mongoose.Schema({
    title: { type: String, required: true, maxlength: 200 },
    content: { type: String, required: true },
    author: { type: mongoose.Schema.Types.ObjectId, ref: 'User' },
    published: { type: Boolean, default: false },
    created_at: { type: Date, default: Date.now }
});
```

**Django Model:**
```python
# blog/models.py
from django.db import models
from django.contrib.auth.models import User  # Django's built-in User model!

class Post(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="posts")
    published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]  # Default sort order

    def __str__(self):
        return self.title
```

## Field Types Comparison

| Mongoose               | Django                              |
|------------------------|-------------------------------------|
| String                 | CharField(max_length=N) / TextField |
| Number                 | IntegerField / FloatField           |
| Boolean                | BooleanField                        |
| Date                   | DateTimeField / DateField           |
| ObjectId (ref)         | ForeignKey                          |
| [ObjectId] (array ref) | ManyToManyField                     |
| Mixed / Object         | JSONField                           |
| Buffer                 | BinaryField / FileField             |

## Migrations (New Concept for MongoDB Users)

MongoDB is schema-less, so Mongoose doesn't need migrations. SQL databases need them.

```bash
# Step 1: Create migration files (like a "plan" for DB changes)
python manage.py makemigrations

# Step 2: Apply the migration (actually changes the DB)
python manage.py migrate
```

**Run these every time you change a model!**

## CRUD Operations

### Create
```python
# Mongoose: Post.create({ title: "Hello", content: "World" })
# Django:
post = Post.objects.create(title="Hello", content="World", author=user)

# Or step by step:
post = Post(title="Hello", content="World", author=user)
post.save()
```

### Read
```python
# Mongoose: Post.find()
posts = Post.objects.all()

# Mongoose: Post.findById(id)
post = Post.objects.get(id=1)

# Mongoose: Post.findOne({ title: "Hello" })
post = Post.objects.get(title="Hello")

# Mongoose: Post.find({ published: true })
posts = Post.objects.filter(published=True)

# Mongoose: Post.find({ title: /hello/i })
posts = Post.objects.filter(title__icontains="hello")

# Mongoose: Post.find().sort('-created_at').limit(5)
posts = Post.objects.order_by("-created_at")[:5]

# Mongoose: Post.countDocuments()
count = Post.objects.count()

# Mongoose: Post.find().populate('author')
# Django does this automatically with ForeignKey!
post = Post.objects.get(id=1)
print(post.author.username)  # No extra query needed

# Select related (optimize queries, like Mongoose .populate())
posts = Post.objects.select_related("author").all()
```

### Common Lookups (Query Filters)

```python
# Exact match
Post.objects.filter(title="Hello")

# Case-insensitive
Post.objects.filter(title__iexact="hello")

# Contains
Post.objects.filter(title__contains="hell")
Post.objects.filter(title__icontains="hell")  # Case-insensitive

# Greater/Less than (like $gt, $lt in MongoDB)
Post.objects.filter(id__gt=5)     # id > 5
Post.objects.filter(id__gte=5)    # id >= 5
Post.objects.filter(id__lt=10)    # id < 10

# In list (like $in in MongoDB)
Post.objects.filter(id__in=[1, 3, 5])

# Date range
from datetime import datetime
Post.objects.filter(created_at__year=2024)
Post.objects.filter(created_at__gte=datetime(2024, 1, 1))

# Chaining filters (like MongoDB's chained .find().where())
Post.objects.filter(published=True).filter(author=user).order_by("-created_at")

# Exclude (like $ne in MongoDB)
Post.objects.exclude(published=False)

# OR queries
from django.db.models import Q
Post.objects.filter(Q(title__contains="django") | Q(title__contains="python"))
```

### Update
```python
# Mongoose: Post.findByIdAndUpdate(id, { title: "New Title" })
post = Post.objects.get(id=1)
post.title = "New Title"
post.save()

# Bulk update (like Model.updateMany())
Post.objects.filter(published=False).update(published=True)
```

### Delete
```python
# Mongoose: Post.findByIdAndDelete(id)
post = Post.objects.get(id=1)
post.delete()

# Bulk delete (like Model.deleteMany())
Post.objects.filter(published=False).delete()
```

## Relationships

### One-to-Many (User has many Posts)
```python
class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="posts")

# Get user's posts (like User.find().populate('posts'))
user = User.objects.get(id=1)
user_posts = user.posts.all()  # Reverse relation via related_name
```

### Many-to-Many (Posts have Tags)
```python
class Tag(models.Model):
    name = models.CharField(max_length=50)

class Post(models.Model):
    tags = models.ManyToManyField(Tag, related_name="posts")

# Add tags
post.tags.add(tag1, tag2)
post.tags.remove(tag1)
post.tags.all()

# Get posts with a specific tag
tag.posts.all()
```

## Django Admin (The Killer Feature)

This is something MERN doesn't have. Django auto-generates an admin panel.

```python
# blog/admin.py
from django.contrib import admin
from .models import Post

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ["title", "author", "published", "created_at"]
    list_filter = ["published", "created_at"]
    search_fields = ["title", "content"]
```

```bash
# Create admin superuser
python manage.py createsuperuser

# Visit http://127.0.0.1:8000/admin/
```

## Practice Exercise

1. Create models: `Category`, `Post`, `Comment`
2. Post belongs to Category (ForeignKey)
3. Comment belongs to Post (ForeignKey)
4. Register all models in admin
5. Use the admin panel to add sample data
6. Practice QuerySet operations in `python manage.py shell`

## Next Chapter
[Chapter 8: Django - Views & Templates](08_django_views_templates.md)
