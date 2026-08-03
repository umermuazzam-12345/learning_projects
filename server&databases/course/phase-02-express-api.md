# Module 02 — Advanced Express & API Design

**Goal:** structure a maintainable API with clean layers, validation, and consistent errors.
**Time:** ~4 weeks · **Prereq:** Modules 00–01.

---

## Lesson 2.1 — Middleware, deeply

Middleware are functions `(req, res, next)` run in order. The flow stops unless you call `next()` or send a response.

```js
// Logging middleware
app.use((req, res, next) => {
  req.id = crypto.randomUUID();              // attach a request id (used for tracing later)
  const start = Date.now();
  res.on('finish', () => {
    console.log(`${req.id} ${req.method} ${req.url} ${res.statusCode} ${Date.now()-start}ms`);
  });
  next();
});
```

**Error-handling middleware has 4 args** and must be registered *last*:

```js
app.use((err, req, res, next) => {
  const status = err.statusCode || 500;
  if (!err.isOperational) console.error(err);   // log real bugs
  res.status(status).json({
    error: { message: err.isOperational ? err.message : 'Internal Server Error', requestId: req.id }
  });
});
```

### The async error trap

Express 4 does NOT catch errors thrown in async handlers — they become unhandled rejections. Wrap them:

```js
const asyncHandler = (fn) => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);

app.get('/users/:id', asyncHandler(async (req, res) => {
  const user = await service.getUser(req.params.id);   // if this throws, asyncHandler → next(err)
  res.json(user);
}));
```
> Express 5 handles async errors natively, but the wrapper pattern is still common and explicit.

---

## Lesson 2.2 — Layered architecture

Stop putting DB calls in routes. Separate responsibilities so code is testable and changeable:

```
HTTP → Route → Controller → Service → Repository → Database
       (wiring) (http I/O)  (business) (data access)
```

```
src/
  routes/users.routes.js       # path → controller mapping
  controllers/users.controller.js  # parse req, call service, shape res
  services/users.service.js    # business rules, orchestration (no req/res here!)
  repositories/users.repo.js   # the only place that talks to the DB
  models/user.model.js         # Mongoose schema
  middleware/                  # auth, validation, errors
  config/                      # env, db connection
  app.js                       # wires middleware + routes
  server.js                    # starts listening, graceful shutdown
```

```js
// repositories/users.repo.js — data access only
const User = require('../models/user.model');
exports.findById = (id) => User.findById(id).lean();
exports.create   = (data) => User.create(data);

// services/users.service.js — business logic, framework-agnostic
const repo = require('../repositories/users.repo');
const AppError = require('../lib/AppError');
exports.getUser = async (id) => {
  const user = await repo.findById(id);
  if (!user) throw new AppError('User not found', 404);
  return user;
};

// controllers/users.controller.js — HTTP glue
const service = require('../services/users.service');
exports.getUser = asyncHandler(async (req, res) => {
  res.json(await service.getUser(req.params.id));
});

// routes/users.routes.js
const router = require('express').Router();
const c = require('../controllers/users.controller');
router.get('/:id', c.getUser);
module.exports = router;
```

**Why it matters:** you can unit-test the service with a fake repo, swap MongoDB for Postgres by rewriting only the repo, and reason about business rules without HTTP noise.

---

## Lesson 2.3 — Validation with Zod

Never trust input. Validate at the edge and infer types (great with TypeScript).

```js
const { z } = require('zod');

const createUserSchema = z.object({
  body: z.object({
    email: z.string().email(),
    password: z.string().min(8),
    age: z.number().int().min(13).optional(),
  })
});

// Generic validation middleware
const validate = (schema) => (req, res, next) => {
  const result = schema.safeParse({ body: req.body, params: req.params, query: req.query });
  if (!result.success) {
    return next(new AppError('Validation failed: ' + result.error.issues.map(i=>i.message).join(', '), 422));
  }
  req.body = result.data.body;   // sanitized, typed data
  next();
};

router.post('/', validate(createUserSchema), c.createUser);
```

---

## Lesson 2.4 — API design essentials

**Resource modeling & status codes**
```
GET    /api/v1/users          200  list (paginated)
POST   /api/v1/users          201  create  (+ Location header)
GET    /api/v1/users/:id      200 / 404
PATCH  /api/v1/users/:id      200  partial update
DELETE /api/v1/users/:id      204  no content
```
- Use plural nouns, nest sparingly (`/users/:id/orders`), keep URLs about resources, not actions.
- 4xx = client's fault, 5xx = server's fault. Use 422 for validation, 409 for conflicts, 401 vs 403 correctly (401 = not authenticated, 403 = authenticated but not allowed).

**Idempotency**: PUT/DELETE should be idempotent. For non-idempotent POSTs (payments!), accept an `Idempotency-Key` header and dedupe.

**Versioning**: `/api/v1/...` (simple, common) or header-based. Pick one and be consistent.

**Pagination — prefer cursor (keyset) over offset at scale:**
```js
// Offset: simple but slow on deep pages, and items shift if data changes
GET /users?page=3&limit=20         // skip(40).limit(20)

// Cursor: stable + fast — "give me 20 after this id"
GET /users?limit=20&after=652f...   // find({ _id: { $gt: after } }).limit(20)
```
```js
exports.list = async ({ limit = 20, after }) => {
  const filter = after ? { _id: { $gt: after } } : {};
  const items = await User.find(filter).sort({ _id: 1 }).limit(limit + 1).lean();
  const hasMore = items.length > limit;
  const page = items.slice(0, limit);
  return { items: page, nextCursor: hasMore ? page[page.length-1]._id : null };
};
```

**Consistent error shape** (RFC 7807-ish):
```json
{ "error": { "code": "USER_NOT_FOUND", "message": "User not found", "requestId": "abc-123" } }
```

---

## Lesson 2.5 — Documentation & alternatives

- **OpenAPI/Swagger**: document contracts. Use `swagger-jsdoc` + `swagger-ui-express`, or write the spec first (contract-first).
- **When not REST?**
  - **GraphQL** — client-driven queries, avoids over/under-fetching; cost: complexity, caching, N+1 (use DataLoader).
  - **gRPC** — fast binary RPC between internal services (Module 06).
  - **WebSockets/Socket.IO** — real-time bidirectional (chat, live updates).
- **Consider NestJS** now: it formalizes modules/controllers/providers + DI + validation pipes — essentially this module's patterns, enforced. Worth learning; widely used in industry.

---

## Practice (build the "Tasks API")

Build a small but production-shaped Tasks API:
1. Layered structure (routes/controllers/services/repositories) for a `Task { title, done, dueDate, ownerId }`.
2. Zod validation on create/update; global error handler with consistent shape + requestId.
3. `helmet`, `cors`, `compression`, and `express-rate-limit` configured.
4. Cursor-based pagination on `GET /tasks`.
5. Swagger UI at `/docs`.
6. (Optional) Port it to TypeScript.

---

## Solution checklist

- Service throws `AppError`, never touches `req`/`res`.
- Repository is the only file importing the model.
- Every async route is wrapped (`asyncHandler`) or you're on Express 5.
- Validation rejects with 422 and a useful message.
- `GET /tasks?limit=20&after=<id>` returns `{ items, nextCursor }`.
- Rate limiter returns 429 when exceeded.

---

## ✅ Checkpoint

- [ ] A new endpoint follows one repeatable pattern across all four layers.
- [ ] All errors funnel through one handler with a consistent JSON shape.
- [ ] Input is validated before it reaches business logic.
- [ ] You can explain when to choose REST vs GraphQL vs gRPC vs WebSockets.
- [ ] You can implement cursor pagination and explain why it beats offset at scale.

Next → [Module 03 — MongoDB Intermediate→Advanced](phase-03-mongodb.md)
