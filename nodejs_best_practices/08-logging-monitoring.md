# 08 — Logging & Monitoring

`console.log` is not logging. Real logging means structured, leveled, persistent output that helps you debug production issues and monitor app health.

---

## Why Not `console.log`?

| `console.log` | Proper Logger |
|----------------|---------------|
| No log levels | debug, info, warn, error |
| No timestamps | Automatic timestamps |
| No structure | JSON-formatted output |
| Goes to stdout only | File, stdout, external services |
| No context | Request ID, user ID, endpoint |
| No filtering | Log only what matters per environment |
| Can't search/query | Structured for log aggregation tools |

---

## Setting Up Winston

Winston is the most popular logging library for Node.js.

```bash
npm install winston
```

### `src/utils/logger.js`

```js
const winston = require('winston');
const config = require('../config');

const levels = {
  error: 0,
  warn: 1,
  info: 2,
  http: 3,
  debug: 4,
};

// Log level based on environment
const level = () => {
  return config.env === 'development' ? 'debug' : 'info';
};

// Custom format for development (readable)
const devFormat = winston.format.combine(
  winston.format.timestamp({ format: 'YYYY-MM-DD HH:mm:ss' }),
  winston.format.colorize({ all: true }),
  winston.format.printf(({ timestamp, level, message, ...meta }) => {
    const metaStr = Object.keys(meta).length ? JSON.stringify(meta, null, 2) : '';
    return `${timestamp} [${level}]: ${message} ${metaStr}`;
  })
);

// JSON format for production (machine-readable)
const prodFormat = winston.format.combine(
  winston.format.timestamp(),
  winston.format.errors({ stack: true }),
  winston.format.json()
);

const logger = winston.createLogger({
  level: level(),
  levels,
  format: config.env === 'development' ? devFormat : prodFormat,
  defaultMeta: { service: 'my-app' },
  transports: [
    // Console output
    new winston.transports.Console(),

    // Error log file
    new winston.transports.File({
      filename: 'logs/error.log',
      level: 'error',
      maxsize: 5242880, // 5MB
      maxFiles: 5,      // Keep 5 rotated files
    }),

    // Combined log file
    new winston.transports.File({
      filename: 'logs/combined.log',
      maxsize: 5242880,
      maxFiles: 5,
    }),
  ],
});

module.exports = logger;
```

### Usage

```js
const logger = require('./utils/logger');

// Different log levels
logger.error('Failed to connect to database', { host: 'localhost', port: 27017 });
logger.warn('Deprecated API endpoint called', { endpoint: '/api/v1/old-route' });
logger.info('Server started', { port: 5000, env: 'production' });
logger.http('GET /api/v1/users 200 45ms');
logger.debug('User object:', { userId: '123', role: 'admin' });
```

### Development output (readable):

```
2025-01-15 14:30:22 [info]: Server started { "port": 5000, "env": "development" }
2025-01-15 14:30:25 [http]: GET /api/v1/users 200 45ms
2025-01-15 14:30:26 [error]: Failed to fetch user { "userId": "123", "error": "Not found" }
```

### Production output (JSON):

```json
{"level":"info","message":"Server started","port":5000,"env":"production","service":"my-app","timestamp":"2025-01-15T14:30:22.000Z"}
{"level":"error","message":"Failed to fetch user","userId":"123","error":"Not found","service":"my-app","timestamp":"2025-01-15T14:30:26.000Z"}
```

JSON logs can be ingested by tools like **ELK Stack**, **Datadog**, **CloudWatch**, or **Grafana Loki**.

---

## HTTP Request Logging with Morgan

Morgan logs every HTTP request. Combine it with Winston for unified logging:

```bash
npm install morgan
```

### `src/app.js`

```js
const morgan = require('morgan');
const logger = require('./utils/logger');

// Create a stream that pipes Morgan output to Winston
const morganStream = {
  write: (message) => logger.http(message.trim()),
};

// Use Morgan with Winston
app.use(
  morgan(':method :url :status :res[content-length] - :response-time ms', {
    stream: morganStream,
  })
);
```

This logs every request like:

```
[http]: GET /api/v1/users 200 1234 - 45ms
[http]: POST /api/v1/auth/login 401 89 - 12ms
```

---

## Request ID Tracking

Assign a unique ID to every request so you can trace a single request across all log entries:

```bash
npm install uuid
```

### `src/api/middlewares/requestId.middleware.js`

```js
const { v4: uuidv4 } = require('uuid');

const requestId = (req, res, next) => {
  req.id = req.headers['x-request-id'] || uuidv4();
  res.setHeader('X-Request-Id', req.id);
  next();
};

module.exports = requestId;
```

### Attach to all logs from that request

```js
// In app.js — add requestId middleware BEFORE Morgan
app.use(requestId);

// Custom Morgan format with request ID
app.use(
  morgan(':method :url :status :response-time ms :req[x-request-id]', {
    stream: morganStream,
  })
);

// In controllers/services, pass the request ID
logger.info('User created', { requestId: req.id, userId: newUser._id });
```

Now you can filter all logs for a single request:

```
[info]: POST /api/v1/auth/register 201 - 120ms  requestId=abc-123
[info]: User created  requestId=abc-123 userId=507f1f77
[info]: Welcome email sent  requestId=abc-123 email=john@test.com
```

---

## What to Log (and What NOT to Log)

### DO Log:

```js
// Application lifecycle
logger.info('Server started', { port: 5000 });
logger.info('Database connected', { host: 'localhost' });
logger.info('Server shutting down gracefully');

// Business events
logger.info('User registered', { userId: user._id, email: user.email });
logger.info('Order created', { orderId: order._id, amount: order.total });
logger.warn('Payment failed', { orderId: order._id, reason: 'Insufficient funds' });

// Errors with context
logger.error('Failed to send email', {
  to: user.email,
  template: 'welcome',
  error: err.message,
  stack: err.stack,
});
```

### DO NOT Log:

```js
// NEVER log sensitive data
logger.info('User login', { password: req.body.password });      // NEVER
logger.info('Payment', { creditCard: req.body.cardNumber });      // NEVER
logger.debug('Token generated', { token: jwt });                  // NEVER
logger.info('Request body', { body: req.body });                  // risky — may contain passwords
```

### Sensitive Data Redaction

```js
// If you must log request bodies, redact sensitive fields
const redactFields = ['password', 'confirmPassword', 'token', 'creditCard', 'ssn'];

const redact = (obj) => {
  const clean = { ...obj };
  for (const field of redactFields) {
    if (clean[field]) clean[field] = '***REDACTED***';
  }
  return clean;
};

logger.debug('Request body:', redact(req.body));
```

---

## Pino — High-Performance Alternative

If performance matters (high-throughput APIs), Pino is 5x faster than Winston:

```bash
npm install pino pino-pretty
```

```js
const pino = require('pino');

const logger = pino({
  level: process.env.NODE_ENV === 'production' ? 'info' : 'debug',
  transport:
    process.env.NODE_ENV === 'development'
      ? { target: 'pino-pretty', options: { colorize: true } }
      : undefined,
});

module.exports = logger;
```

Pino outputs JSON by default and defers formatting to a separate process, which is why it's faster.

---

## Log Levels — When to Use Each

| Level | When to Use | Example |
|-------|-------------|---------|
| `error` | Something broke and needs attention | Database connection failed, unhandled exception |
| `warn` | Something unexpected but not broken | Deprecated API used, retry attempt, slow query |
| `info` | Normal operation milestones | Server started, user registered, order placed |
| `http` | Every HTTP request/response | GET /api/v1/users 200 45ms |
| `debug` | Developer details (disabled in prod) | Variable values, function entry/exit |

---

## Key Takeaways

1. **Replace `console.log` with a real logger** — Winston or Pino
2. **Use log levels** — error, warn, info in production; add debug in development
3. **Structure logs as JSON** — for machine parsing and log aggregation
4. **Add request IDs** — trace a single request across all log lines
5. **Never log secrets** — passwords, tokens, credit cards, PII
6. **Log business events** — not just errors, but significant operations (user signup, order placed)
