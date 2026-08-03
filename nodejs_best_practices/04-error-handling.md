# 04 — Error Handling

Error handling is one of the most critical parts of a Node.js application. Poor error handling leads to crashed servers, leaked stack traces, and frustrated users. Good error handling means your app is resilient, debuggable, and secure.

---

## The Two Types of Errors

### 1. Operational Errors (Expected)
Things that **will** happen in production — they're part of normal app life:
- User submits invalid input
- Database connection times out
- A requested resource doesn't exist
- Rate limit exceeded
- External API returns an error

**How to handle**: Catch them, respond with a proper status code and message.

### 2. Programmer Errors (Bugs)
Things that **shouldn't** happen — they indicate a code defect:
- Reading property of `undefined`
- Passing a string where a number is expected
- Forgetting to `await` a promise
- Off-by-one errors

**How to handle**: Log them, crash gracefully, and fix the code.

---

## Building the Error Handling System

### Step 1: Custom Error Class — `src/utils/ApiError.js`

```js
class ApiError extends Error {
  constructor(statusCode, message, errors = [], stack = '') {
    super(message);
    this.statusCode = statusCode;
    this.success = false;
    this.errors = errors;

    // Operational errors are errors we expect and handle gracefully
    this.isOperational = true;

    if (stack) {
      this.stack = stack;
    } else {
      Error.captureStackTrace(this, this.constructor);
    }
  }
}

module.exports = ApiError;
```

Usage in services:

```js
const ApiError = require('../utils/ApiError');

const getUserById = async (id) => {
  const user = await User.findById(id);
  if (!user) {
    throw new ApiError(404, 'User not found');
  }
  return user;
};

const createUser = async (data) => {
  const existing = await User.findOne({ email: data.email });
  if (existing) {
    throw new ApiError(409, 'Email is already registered');
  }
  return User.create(data);
};
```

### Step 2: Async Handler — `src/utils/asyncHandler.js`

Express doesn't catch errors from async functions by default. Without a wrapper, you'd need try/catch in every controller:

```js
// WITHOUT asyncHandler — repetitive and easy to forget
const getUser = async (req, res, next) => {
  try {
    const user = await userService.getUserById(req.params.id);
    res.json(user);
  } catch (error) {
    next(error); // easy to forget this line
  }
};
```

The `asyncHandler` utility eliminates the boilerplate:

```js
/**
 * Wraps an async route handler to catch errors and pass them to next().
 * Without this, unhandled promise rejections in async handlers would
 * crash the app or hang the request.
 */
const asyncHandler = (fn) => (req, res, next) => {
  Promise.resolve(fn(req, res, next)).catch(next);
};

module.exports = asyncHandler;
```

Now controllers are clean:

```js
const asyncHandler = require('../../utils/asyncHandler');

// WITH asyncHandler — clean, errors auto-forwarded to error middleware
const getUser = asyncHandler(async (req, res) => {
  const user = await userService.getUserById(req.params.id);
  res.status(200).json(new ApiResponse(200, user, 'User fetched'));
});
```

If `getUserById` throws an `ApiError(404, ...)`, it's automatically caught and forwarded to the error-handling middleware.

### Step 3: Global Error Handler — `src/api/middlewares/errorHandler.middleware.js`

This is the **single place** where all errors are formatted and sent to the client:

```js
const config = require('../../config');
const ApiError = require('../../utils/ApiError');
const logger = require('../../utils/logger');

const errorHandler = (err, req, res, next) => {
  let error = err;

  // If it's not an ApiError, wrap it as one
  if (!(error instanceof ApiError)) {
    const statusCode = error.statusCode || 500;
    const message = error.message || 'Internal Server Error';
    error = new ApiError(statusCode, message, [], err.stack);
    error.isOperational = false; // Mark as unexpected
  }

  const response = {
    success: false,
    statusCode: error.statusCode,
    message: error.message,
    errors: error.errors,
    // Only include stack trace in development
    ...(config.env === 'development' && { stack: error.stack }),
  };

  // Log the error
  if (error.isOperational) {
    logger.warn(`${error.statusCode} - ${error.message} - ${req.originalUrl}`);
  } else {
    // Unexpected errors get full logging
    logger.error('Unexpected error:', {
      message: error.message,
      stack: error.stack,
      url: req.originalUrl,
      method: req.method,
      body: req.body,
    });
  }

  res.status(error.statusCode).json(response);
};

module.exports = errorHandler;
```

### Step 4: Register the Error Handler in `app.js`

```js
const express = require('express');
const app = express();
const routes = require('./api/routes');
const errorHandler = require('./api/middlewares/errorHandler.middleware');
const ApiError = require('./utils/ApiError');

// ... other middleware (cors, json parser, etc.)

// Routes
app.use('/api/v1', routes);

// 404 handler — for routes that don't exist
app.use((req, res, next) => {
  next(new ApiError(404, `Route not found: ${req.originalUrl}`));
});

// Global error handler — MUST be the last middleware
app.use(errorHandler);

module.exports = app;
```

**Important**: The error handler must be the LAST `app.use()` call. Express recognizes it as an error handler because it has 4 parameters `(err, req, res, next)`.

---

## Handling Specific Error Types

Mongoose and other libraries throw their own error types. Convert them to `ApiError` in the error handler:

```js
// Enhanced errorHandler that converts known error types
const errorHandler = (err, req, res, next) => {
  let error = err;

  // Mongoose bad ObjectId
  if (err.name === 'CastError') {
    error = new ApiError(400, `Invalid ${err.path}: ${err.value}`);
  }

  // Mongoose duplicate key
  if (err.code === 11000) {
    const field = Object.keys(err.keyValue)[0];
    error = new ApiError(409, `${field} already exists`);
  }

  // Mongoose validation error
  if (err.name === 'ValidationError') {
    const errors = Object.values(err.errors).map((e) => ({
      field: e.path,
      message: e.message,
    }));
    error = new ApiError(400, 'Validation Error', errors);
  }

  // JWT errors
  if (err.name === 'JsonWebTokenError') {
    error = new ApiError(401, 'Invalid token');
  }

  if (err.name === 'TokenExpiredError') {
    error = new ApiError(401, 'Token expired');
  }

  // ... rest of error handler (from Step 3 above)
};
```

---

## Unhandled Rejections and Uncaught Exceptions

These are your last line of defense — they catch errors that escaped everything else.

### `src/server.js`

```js
const app = require('./app');
const config = require('./config');
const logger = require('./utils/logger');
const { connectDB } = require('./config/db');

let server;

const startServer = async () => {
  await connectDB();

  server = app.listen(config.port, () => {
    logger.info(`Server running on port ${config.port} in ${config.env} mode`);
  });
};

startServer();

// Handle unhandled promise rejections
process.on('unhandledRejection', (reason, promise) => {
  logger.error('Unhandled Rejection:', reason);

  // Close server gracefully, then exit
  if (server) {
    server.close(() => {
      process.exit(1);
    });
  } else {
    process.exit(1);
  }
});

// Handle uncaught exceptions
process.on('uncaughtException', (error) => {
  logger.error('Uncaught Exception:', error);

  // Uncaught exceptions leave the app in an unknown state.
  // The safest thing is to crash and let PM2/Docker restart it.
  process.exit(1);
});

// Handle SIGTERM (sent by Docker, Kubernetes, Heroku during shutdown)
process.on('SIGTERM', () => {
  logger.info('SIGTERM received. Shutting down gracefully...');
  if (server) {
    server.close(() => {
      logger.info('Server closed.');
      process.exit(0);
    });
  }
});
```

### Why crash on uncaught exceptions?

After an uncaught exception, your app's state is unknown — some variables might be corrupted, database connections might be half-open, in-flight requests might be lost. The safest thing is to exit and let your process manager (PM2, Docker, systemd) restart a clean instance.

---

## Error Handling Flow — Visual Summary

```
async handler throws
         │
         ▼
  asyncHandler catches it
         │
         ▼
  Calls next(error)
         │
         ▼
  errorHandler middleware
    ├── Is it a Mongoose error? → Convert to ApiError
    ├── Is it a JWT error? → Convert to ApiError
    ├── Is it already an ApiError? → Use as-is
    └── Unknown error? → Wrap as 500 ApiError
         │
         ▼
  Log it (warn for operational, error for unexpected)
         │
         ▼
  Send JSON response to client
```

---

## Common Mistakes

### 1. Swallowing errors silently

```js
// BAD — error is swallowed, you'll never know something went wrong
try {
  await someOperation();
} catch (error) {
  // do nothing
}

// GOOD — at minimum, log it
try {
  await someOperation();
} catch (error) {
  logger.error('someOperation failed:', error);
  throw error; // re-throw if it should propagate
}
```

### 2. Leaking stack traces to clients

```js
// BAD — sending full error object to client in production
res.status(500).json({ error: err });

// GOOD — controlled response format
res.status(500).json({
  success: false,
  message: 'Internal Server Error',
});
```

### 3. Using try/catch for flow control

```js
// BAD — using exceptions for normal flow
try {
  const user = await User.findById(id);
  res.json(user);
} catch {
  res.status(404).json({ error: 'Not found' });
}

// GOOD — explicit null check
const user = await User.findById(id);
if (!user) {
  throw new ApiError(404, 'User not found');
}
```

---

## Key Takeaways

1. **Use a custom `ApiError` class** — carries status code, message, and operational flag
2. **Use `asyncHandler`** — eliminates try/catch boilerplate in controllers
3. **One global error handler** — all errors flow to one middleware for consistent formatting
4. **Convert library errors** — Mongoose, JWT errors become proper API responses
5. **Crash on unknown errors** — let PM2/Docker restart a clean process
6. **Never leak stack traces** — show them in development only
