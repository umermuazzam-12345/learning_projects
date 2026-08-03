# 03 — API Design & Versioning

Well-designed APIs are predictable, consistent, and easy to evolve. This section covers RESTful conventions, versioning strategies, and response formatting.

---

## RESTful URL Design

### Use nouns, not verbs

```
GET    /api/v1/users          ← Get all users
GET    /api/v1/users/:id      ← Get one user
POST   /api/v1/users          ← Create a user
PUT    /api/v1/users/:id      ← Replace a user (full update)
PATCH  /api/v1/users/:id      ← Partial update
DELETE /api/v1/users/:id      ← Delete a user
```

```
# BAD — verbs in URL
GET    /api/v1/getUsers
POST   /api/v1/createUser
POST   /api/v1/deleteUser/:id
```

The HTTP method IS the verb. The URL is the noun (resource).

### Use plural nouns

```
GET /api/v1/users       ✓
GET /api/v1/user        ✗
```

### Nested resources for relationships

```
GET  /api/v1/users/:userId/orders        ← Orders belonging to a user
GET  /api/v1/users/:userId/orders/:id    ← A specific order of a user
POST /api/v1/users/:userId/orders        ← Create an order for a user
```

Don't nest more than 2 levels deep — it gets unreadable:

```
# BAD — too deeply nested
GET /api/v1/users/:userId/orders/:orderId/items/:itemId/reviews

# GOOD — flatten it
GET /api/v1/order-items/:itemId/reviews
```

### Use kebab-case for multi-word resources

```
GET /api/v1/order-items       ✓
GET /api/v1/orderItems        ✗
GET /api/v1/order_items       ✗
```

---

## API Versioning

### Why version?

When you change an API response format or remove a field, existing clients break. Versioning lets you evolve your API without breaking existing consumers.

### Strategy 1: URL Path Versioning (Recommended)

```
/api/v1/users
/api/v2/users
```

This is the most common and easiest to implement:

```js
// src/api/routes/index.js
const express = require('express');
const router = express.Router();

// v1 routes
const v1UserRoutes = require('./v1/user.routes');
const v1ProductRoutes = require('./v1/product.routes');

// v2 routes (evolved versions)
const v2UserRoutes = require('./v2/user.routes');

router.use('/v1/users', v1UserRoutes);
router.use('/v1/products', v1ProductRoutes);
router.use('/v2/users', v2UserRoutes);

module.exports = router;
```

Folder structure for versioned routes:

```
src/api/routes/
├── v1/
│   ├── user.routes.js
│   └── product.routes.js
├── v2/
│   └── user.routes.js      ← only the routes that changed
└── index.js
```

**Tip**: Only create a v2 for routes that actually changed. Don't duplicate everything.

### Strategy 2: Header Versioning

```
GET /api/users
Accept: application/vnd.myapp.v2+json
```

```js
// Middleware to extract version from header
const apiVersion = (req, res, next) => {
  const accept = req.headers.accept || '';
  const match = accept.match(/vnd\.myapp\.v(\d+)/);
  req.apiVersion = match ? parseInt(match[1]) : 1; // default to v1
  next();
};
```

More "pure" REST, but harder to test (you can't just paste a URL in a browser).

### When to Create a New Version

- **Breaking change**: Removing or renaming a field in the response
- **Structural change**: Changing the shape of the response (e.g., flat → nested)
- **Behavior change**: An endpoint that used to return all items now requires pagination

Non-breaking changes (adding new fields, new endpoints) do NOT need a new version.

---

## Consistent Response Format

Every API response should follow the same shape. This makes life easier for frontend developers.

### `src/utils/ApiResponse.js`

```js
class ApiResponse {
  constructor(statusCode, data, message = 'Success') {
    this.success = statusCode < 400;
    this.statusCode = statusCode;
    this.message = message;
    this.data = data;
  }
}

module.exports = ApiResponse;
```

### Successful Responses

```json
// GET /api/v1/users/123
{
  "success": true,
  "statusCode": 200,
  "message": "User fetched successfully",
  "data": {
    "id": "123",
    "name": "John Doe",
    "email": "john@example.com"
  }
}
```

```json
// GET /api/v1/users (with pagination)
{
  "success": true,
  "statusCode": 200,
  "message": "Users fetched successfully",
  "data": {
    "users": [ ... ],
    "pagination": {
      "page": 1,
      "limit": 10,
      "totalPages": 5,
      "totalResults": 48
    }
  }
}
```

### Error Responses

```json
// GET /api/v1/users/invalid-id
{
  "success": false,
  "statusCode": 404,
  "message": "User not found",
  "errors": []
}
```

```json
// POST /api/v1/users (validation failure)
{
  "success": false,
  "statusCode": 400,
  "message": "Validation Error",
  "errors": [
    { "field": "email", "message": "\"email\" must be a valid email" },
    { "field": "password", "message": "\"password\" must be at least 8 characters" }
  ]
}
```

---

## Pagination

Always paginate list endpoints. Returning 10,000 records is never okay.

### Query Parameter Style

```
GET /api/v1/users?page=2&limit=20&sort=-createdAt&search=john
```

### Pagination Utility

```js
// src/services/user.service.js
const getUsers = async (query) => {
  const {
    page = 1,
    limit = 10,
    sort = '-createdAt',
    search = '',
  } = query;

  const filter = {};
  if (search) {
    filter.$or = [
      { name: { $regex: search, $options: 'i' } },
      { email: { $regex: search, $options: 'i' } },
    ];
  }

  const skip = (page - 1) * limit;

  const [users, total] = await Promise.all([
    User.find(filter)
      .sort(sort)
      .skip(skip)
      .limit(parseInt(limit))
      .select('-password'),
    User.countDocuments(filter),
  ]);

  return {
    users,
    pagination: {
      page: parseInt(page),
      limit: parseInt(limit),
      totalPages: Math.ceil(total / limit),
      totalResults: total,
    },
  };
};
```

---

## HTTP Status Codes — Use Them Correctly

| Code | Meaning | When to Use |
|------|---------|-------------|
| `200` | OK | Successful GET, PUT, PATCH |
| `201` | Created | Successful POST that creates a resource |
| `204` | No Content | Successful DELETE (no body to return) |
| `400` | Bad Request | Validation error, malformed request |
| `401` | Unauthorized | Missing or invalid authentication |
| `403` | Forbidden | Authenticated but not allowed |
| `404` | Not Found | Resource doesn't exist |
| `409` | Conflict | Duplicate email, username already taken |
| `422` | Unprocessable Entity | Request is valid JSON but semantically wrong |
| `429` | Too Many Requests | Rate limit exceeded |
| `500` | Internal Server Error | Unhandled server error (bug) |

### Common Mistakes

```js
// BAD — returning 200 for errors
res.status(200).json({ success: false, error: 'User not found' });

// GOOD — use proper status codes
res.status(404).json({ success: false, message: 'User not found' });

// BAD — returning 500 for client errors
res.status(500).json({ error: 'Email is required' });

// GOOD
res.status(400).json({ success: false, message: 'Email is required' });
```

---

## Filtering, Sorting, and Field Selection

```
GET /api/v1/products?category=electronics&minPrice=100&maxPrice=500
GET /api/v1/products?sort=price,-rating    (price ascending, rating descending)
GET /api/v1/products?fields=name,price     (only return these fields)
```

### Implementation Pattern

```js
// src/services/product.service.js
const getProducts = async (query) => {
  const { category, minPrice, maxPrice, sort, fields, page = 1, limit = 10 } = query;

  // Build filter
  const filter = {};
  if (category) filter.category = category;
  if (minPrice || maxPrice) {
    filter.price = {};
    if (minPrice) filter.price.$gte = parseFloat(minPrice);
    if (maxPrice) filter.price.$lte = parseFloat(maxPrice);
  }

  // Build sort
  const sortBy = sort
    ? sort.split(',').join(' ')   // "price,-rating" → "price -rating"
    : '-createdAt';

  // Build field selection
  const selectFields = fields
    ? fields.split(',').join(' ') // "name,price" → "name price"
    : '-__v';

  const skip = (page - 1) * limit;

  const products = await Product.find(filter)
    .sort(sortBy)
    .select(selectFields)
    .skip(skip)
    .limit(parseInt(limit));

  return products;
};
```

---

## Key Takeaways

1. **Use nouns for URLs, HTTP methods for actions** — `GET /users`, not `GET /getUsers`
2. **Version your API from day one** — URL path versioning (`/api/v1/`) is simplest
3. **Consistent response format** — same shape for success and error responses
4. **Always paginate lists** — never return unbounded collections
5. **Use correct HTTP status codes** — they carry meaning for clients and tools
