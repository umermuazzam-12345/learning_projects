# Chapter 11: Django REST Framework (DRF)

## DRF = Express API Development Experience in Django

Django REST Framework turns Django into a powerful API backend, similar to what you're used to with Express.

## Install

```bash
pip install djangorestframework
```

```python
# settings.py
INSTALLED_APPS = [
    # ...
    "rest_framework",
]
```

## Key Concepts

| Express/MERN Concept       | DRF Equivalent          |
|----------------------------|-------------------------|
| Express Route Handler      | APIView / ViewSet       |
| Joi / express-validator    | Serializer              |
| Express Middleware         | Permission classes       |
| JSON response              | Response()              |
| express.Router()           | DefaultRouter            |

## Serializers (Like Joi Schemas + JSON Transform)

Serializers convert model instances to JSON and validate incoming data.

```python
# blog/serializers.py
from rest_framework import serializers
from .models import Post
from django.contrib.auth.models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email"]

class PostSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)  # Nested serializer (like .populate())
    author_id = serializers.IntegerField(write_only=True, required=False)

    class Meta:
        model = Post
        fields = ["id", "title", "content", "author", "author_id", "published", "created_at"]
        read_only_fields = ["created_at"]
```

## Approach 1: Function-Based API Views

Closest to Express route handlers.

```python
# blog/views.py
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Post
from .serializers import PostSerializer

@api_view(["GET", "POST"])
def post_list(request):
    if request.method == "GET":
        posts = Post.objects.all()
        serializer = PostSerializer(posts, many=True)
        return Response(serializer.data)

    elif request.method == "POST":
        serializer = PostSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(author=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(["GET", "PUT", "DELETE"])
def post_detail(request, pk):
    try:
        post = Post.objects.get(pk=pk)
    except Post.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == "GET":
        serializer = PostSerializer(post)
        return Response(serializer.data)

    elif request.method == "PUT":
        serializer = PostSerializer(post, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == "DELETE":
        post.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
```

## Approach 2: Class-Based API Views

```python
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

class PostListView(APIView):
    def get(self, request):
        posts = Post.objects.all()
        serializer = PostSerializer(posts, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = PostSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(author=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
```

## Approach 3: ViewSets + Router (Most Powerful - Least Code)

This auto-generates all CRUD endpoints with minimal code.

```python
# blog/views.py
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .models import Post
from .serializers import PostSerializer

class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
```

```python
# blog/urls.py
from rest_framework.routers import DefaultRouter
from .views import PostViewSet

router = DefaultRouter()
router.register(r"posts", PostViewSet)

urlpatterns = router.urls
```

**This single ViewSet gives you ALL of these endpoints:**

| Method | Endpoint          | Action  |
|--------|-------------------|---------|
| GET    | /posts/           | List    |
| POST   | /posts/           | Create  |
| GET    | /posts/{id}/      | Read    |
| PUT    | /posts/{id}/      | Update  |
| PATCH  | /posts/{id}/      | Partial |
| DELETE | /posts/{id}/      | Delete  |

## Permissions (Like Express Auth Middleware)

```python
from rest_framework.permissions import (
    IsAuthenticated,
    IsAdminUser,
    IsAuthenticatedOrReadOnly,
    BasePermission
)

# Built-in permissions
class PostViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticatedOrReadOnly]

# Custom permission (like custom middleware)
class IsAuthorOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        # GET, HEAD, OPTIONS = safe methods
        if request.method in ["GET", "HEAD", "OPTIONS"]:
            return True
        # Only author can edit/delete
        return obj.author == request.user

class PostViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]
```

## Authentication in DRF

```python
# settings.py
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
        "rest_framework.authentication.TokenAuthentication",  # Like JWT
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 10,
}
```

### Token Authentication

```bash
pip install djangorestframework
```

```python
# settings.py
INSTALLED_APPS = [
    # ...
    "rest_framework.authtoken",
]
```

```bash
python manage.py migrate  # Creates token table
```

```python
# urls.py
from rest_framework.authtoken.views import obtain_auth_token

urlpatterns = [
    path("api/token/", obtain_auth_token),  # POST email + password -> get token
]
```

Use the token:
```bash
curl -H "Authorization: Token YOUR_TOKEN" http://localhost:8000/api/posts/
```

## Filtering & Search

```bash
pip install django-filter
```

```python
# settings.py
INSTALLED_APPS = [
    "django_filters",
]

REST_FRAMEWORK = {
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
}
```

```python
class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    filterset_fields = ["published", "author"]        # ?published=true
    search_fields = ["title", "content"]              # ?search=django
    ordering_fields = ["created_at", "title"]         # ?ordering=-created_at
```

## Browsable API

DRF gives you a free, interactive API browser at each endpoint. Just visit your API URLs in a browser!

## Practice Exercise

1. Create a PostViewSet with full CRUD
2. Add token authentication
3. Add custom permission: only authors can edit their posts
4. Add filtering by published status
5. Add search by title and content
6. Test everything using the browsable API

## Next Chapter
[Chapter 12: Django - Project: Full Blog Application](12_django_project.md)
