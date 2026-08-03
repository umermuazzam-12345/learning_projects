# 01 — Project Structure

A well-organized folder structure is the foundation of a maintainable Node.js application. The goal is **separation of concerns** — each file and folder has one clear responsibility.

---

## Recommended Folder Structure

```
my-app/
├── src/
│   ├── config/             # App configuration (env, db, constants)
│   │   ├── index.js
│   │   ├── db.js
│   │   └── constants.js
│   │
│   ├── api/                # Everything related to HTTP/Express
│   │   ├── routes/         # Route definitions (thin — just wiring)
│   │   │   ├── index.js
│   │   │   ├── auth.routes.js
│   │   │   ├── user.routes.js
│   │   │   └── product.routes.js
│   │   │
│   │   ├── controllers/    # Handle request/response (no business logic)
│   │   │   ├── auth.controller.js
│   │   │   ├── user.controller.js
│   │   │   └── product.controller.js
│   │   │
│   │   ├── middlewares/    # Express middlewares
│   │   │   ├── auth.middleware.js
│   │   │   ├── validate.middleware.js
│   │   │   ├── rateLimiter.middleware.js
│   │   │   └── errorHandler.middleware.js
│   │   │
│   │   └── validators/     # Request schema validation (Joi/Zod)
│   │       ├── auth.validator.js
│   │       ├── user.validator.js
│   │       └── product.validator.js
│   │
│   ├── services/           # Business logic (the brain of the app)
│   │   ├── auth.service.js
│   │   ├── user.service.js
│   │   ├── product.service.js
│   │   └── email.service.js
│   │
│   ├── models/             # Database models/schemas
│   │   ├── user.model.js
│   │   ├── product.model.js
│   │   └── order.model.js
│   │
│   ├── utils/              # Shared utility/helper functions
│   │   ├── ApiError.js
│   │   ├── ApiResponse.js
│   │   ├── asyncHandler.js
│   │   └── logger.js
│   │
│   ├── jobs/               # Background jobs / cron tasks
│   │   └── cleanupExpiredTokens.js
│   │
│   ├── app.js              # Express app setup (middlewares, routes)
│   └── server.js           # Server entry point (listen, DB connect)
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── fixtures/
│
├── .env
├── .env.example
├── .eslintrc.js
├── .prettierrc
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── package.json
└── README.md
```

---

## The Layered Architecture — Why It Matters

The flow of a request should pass through clean layers:

```
Client Request
     │
     ▼
  Route          →  Defines the URL path and HTTP method
     │
     ▼
  Middleware      →  Auth check, validation, rate limiting
     │
     ▼
  Controller      →  Parses request, calls service, sends response
     │
     ▼
  Service         →  Contains business logic, calls model
     │
     ▼
  Model           →  Talks to the database
     │
     ▼
  Database
```

### Why separate controllers and services?

**Controller** — Handles HTTP concerns (req, res). Knows about status codes and response formats.  
**Service** — Handles business logic. Has NO idea about HTTP. Can be reused from a CLI tool, a cron job, or a WebSocket handler.

---

## Code Example: Following the Layers

### Route — `src/api/routes/user.routes.js`

Routes are **thin**. They only wire URLs to controllers and attach middleware.

```js
const express = require('express');
const router = express.Router();
const userController = require('../controllers/user.controller');
const auth = require('../middlewares/auth.middleware');
const validate = require('../middlewares/validate.middleware');
const { getUserSchema, updateUserSchema } = require('../validators/user.validator');

router.get('/me', auth, userController.getProfile);
router.get('/:id', auth, validate(getUserSchema), userController.getUserById);
router.put('/:id', auth, validate(updateUserSchema), userController.updateUser);

module.exports = router;
```

**Key point**: No business logic. No `res.json()`. No database calls. Just wiring.

### Controller — `src/api/controllers/user.controller.js`

Controllers extract data from the request, pass it to a service, and format the response.

```js
const userService = require('../../services/user.service');
const asyncHandler = require('../../utils/asyncHandler');
const ApiResponse = require('../../utils/ApiResponse');

// Get current user's profile
const getProfile = asyncHandler(async (req, res) => {
  // req.user is set by the auth middleware
  const user = await userService.getUserById(req.user.id);
  res.status(200).json(new ApiResponse(200, user, 'Profile fetched'));
});

// Get any user by ID
const getUserById = asyncHandler(async (req, res) => {
  const user = await userService.getUserById(req.params.id);
  res.status(200).json(new ApiResponse(200, user, 'User fetched'));
});

// Update user
const updateUser = asyncHandler(async (req, res) => {
  const user = await userService.updateUser(req.params.id, req.body);
  res.status(200).json(new ApiResponse(200, user, 'User updated'));
});

module.exports = { getProfile, getUserById, updateUser };
```

**Key point**: The controller doesn't know *how* to fetch a user. It just asks the service and returns whatever it gets.

### Service — `src/services/user.service.js`

Services contain all business logic. They are framework-agnostic — no `req`, no `res`.

```js
const User = require('../models/user.model');
const ApiError = require('../utils/ApiError');

const getUserById = async (userId) => {
  const user = await User.findById(userId).select('-password');

  if (!user) {
    throw new ApiError(404, 'User not found');
  }

  return user;
};

const updateUser = async (userId, updateData) => {
  // Business rule: users cannot change their own role
  delete updateData.role;

  const user = await User.findByIdAndUpdate(userId, updateData, {
    new: true,            // return the updated document
    runValidators: true,  // run schema validators on update
  }).select('-password');

  if (!user) {
    throw new ApiError(404, 'User not found');
  }

  return user;
};

module.exports = { getUserById, updateUser };
```

**Key point**: Business rules live here. "Users cannot change their own role" is a business rule — it belongs in the service, not the controller.

---

## Route Mounting — `src/api/routes/index.js`

A central file that mounts all route modules onto the Express app.

```js
const express = require('express');
const router = express.Router();

const authRoutes = require('./auth.routes');
const userRoutes = require('./user.routes');
const productRoutes = require('./product.routes');

router.use('/auth', authRoutes);
router.use('/users', userRoutes);
router.use('/products', productRoutes);

module.exports = router;
```

Then in `app.js`:

```js
const routes = require('./api/routes');
app.use('/api/v1', routes);
```

This gives you clean URLs like `GET /api/v1/users/me`.

---

## Common Mistakes to Avoid

### 1. Fat controllers

```js
// BAD — business logic in the controller
const createOrder = async (req, res) => {
  const product = await Product.findById(req.body.productId);
  if (product.stock < req.body.quantity) {
    return res.status(400).json({ error: 'Out of stock' });
  }
  product.stock -= req.body.quantity;
  await product.save();
  const order = await Order.create({ ... });
  await sendEmail(req.user.email, 'Order confirmed');
  res.status(201).json(order);
};

// GOOD — controller delegates to service
const createOrder = asyncHandler(async (req, res) => {
  const order = await orderService.createOrder(req.user.id, req.body);
  res.status(201).json(new ApiResponse(201, order, 'Order created'));
});
```

### 2. Importing models directly in routes/controllers

```js
// BAD — controller talks to DB directly
const User = require('../../models/user.model');
const getUser = async (req, res) => {
  const user = await User.findById(req.params.id);  // skips business logic
};

// GOOD — always go through the service layer
const userService = require('../../services/user.service');
const getUser = asyncHandler(async (req, res) => {
  const user = await userService.getUserById(req.params.id);
});
```

### 3. Circular dependencies

If `serviceA` imports `serviceB` and `serviceB` imports `serviceA`, you have a circular dependency. Fix it by extracting shared logic into a third module.

---

## Feature-Based Structure (Alternative)

For very large apps, you may organize by **feature** instead of by **layer**:

```
src/
├── features/
│   ├── auth/
│   │   ├── auth.routes.js
│   │   ├── auth.controller.js
│   │   ├── auth.service.js
│   │   ├── auth.model.js
│   │   └── auth.validator.js
│   │
│   ├── user/
│   │   ├── user.routes.js
│   │   ├── user.controller.js
│   │   ├── user.service.js
│   │   ├── user.model.js
│   │   └── user.validator.js
│   │
│   └── product/
│       └── ...
│
├── shared/              # Cross-cutting utilities
│   ├── middlewares/
│   ├── utils/
│   └── config/
│
├── app.js
└── server.js
```

**When to use this**: When your app has 10+ features and the flat `services/` folder becomes hard to navigate. Start with the layered approach and refactor to feature-based when you feel the pain.

---

## Key Takeaways

1. **Separate concerns**: routes → controllers → services → models
2. **Keep controllers thin**: they translate HTTP ↔ service calls
3. **Business logic lives in services**: testable, reusable, framework-agnostic
4. **Start simple, refactor when needed**: don't over-engineer from day one
