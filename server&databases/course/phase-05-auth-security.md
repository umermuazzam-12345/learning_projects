# Module 05 — Authentication, Authorization & Security

**Goal:** build a real auth system and defend the OWASP Top 10.
**Time:** ~4 weeks · **Prereq:** Modules 02–04.

---

## Lesson 5.1 — Password storage

Never store plaintext. Never use fast hashes (MD5/SHA) for passwords — they're brute-forceable. Use a **slow, salted** hash: bcrypt or argon2.

```js
const bcrypt = require('bcrypt');

// Register
const hash = await bcrypt.hash(password, 12);   // 12 = cost factor (salt is automatic & per-hash)
await User.create({ email, passwordHash: hash });

// Login
const ok = await bcrypt.compare(password, user.passwordHash);  // constant-time compare
if (!ok) throw new AppError('Invalid credentials', 401);       // same message for bad user OR pass
```
> Don't reveal *which* field was wrong — it leaks valid emails. Add login rate limiting (Module 04).

---

## Lesson 5.2 — Sessions vs JWT

| | Sessions (stateful) | JWT (stateless) |
|---|---|---|
| Where state lives | Server (Redis/DB) | In the token itself |
| Revocation | Easy (delete session) | Hard (need blocklist/short TTL) |
| Scales horizontally | Needs shared store | Yes, no lookup |
| Best for | Web apps, need instant logout | APIs, microservices |

### JWT done right: short access token + rotating refresh token

```js
const jwt = require('jsonwebtoken');

const signAccess  = (u) => jwt.sign({ sub: u.id, role: u.role }, process.env.ACCESS_SECRET,  { expiresIn: '15m' });
const signRefresh = (u) => jwt.sign({ sub: u.id, jti: crypto.randomUUID() }, process.env.REFRESH_SECRET, { expiresIn: '7d' });

// On login: send tokens in httpOnly, Secure, SameSite cookies (NOT localStorage — XSS-safe)
res.cookie('access',  signAccess(user),  { httpOnly: true, secure: true, sameSite: 'strict', maxAge: 15*60*1000 });
res.cookie('refresh', signRefresh(user), { httpOnly: true, secure: true, sameSite: 'strict', path: '/auth/refresh' });
```

**Why httpOnly cookies, not localStorage?** localStorage is readable by any JS → any XSS steals the token. httpOnly cookies are invisible to JS. Trade-off: cookies need CSRF protection (SameSite=strict handles most of it).

**Refresh rotation + revocation:** store the refresh token's `jti` in Redis. On refresh, verify it's still valid, issue a new pair, and invalidate the old `jti`. On logout, delete the `jti`. This gives stateless access tokens with the ability to revoke sessions.

```js
// Auth middleware: verify the access token
const authenticate = (req, res, next) => {
  try {
    req.user = jwt.verify(req.cookies.access, process.env.ACCESS_SECRET);
    next();
  } catch {
    next(new AppError('Unauthenticated', 401));
  }
};
```

---

## Lesson 5.3 — OAuth 2.0 & OpenID Connect (concept)

- **OAuth 2.0** = delegated *authorization* ("let this app access my Google data").
- **OpenID Connect (OIDC)** = an identity layer on top → *authentication* ("log in with Google"), returns an `id_token`.
- **Authorization Code flow (+ PKCE)** is the one to use for web/mobile: app redirects to provider → user consents → provider returns a `code` → server exchanges `code` for tokens. PKCE protects public clients.

In practice use a library (Passport.js strategies, or the provider's SDK) — don't hand-roll the flow.

---

## Lesson 5.4 — Authorization: RBAC / ABAC

```js
// RBAC: role-based
const authorize = (...roles) => (req, res, next) => {
  if (!roles.includes(req.user.role)) return next(new AppError('Forbidden', 403));
  next();
};
router.delete('/users/:id', authenticate, authorize('admin'), c.deleteUser);

// ABAC / ownership check: attributes of user + resource
const ownsResource = async (req, res, next) => {
  const task = await taskRepo.findById(req.params.id);
  if (!task) return next(new AppError('Not found', 404));
  if (task.ownerId !== req.user.sub && req.user.role !== 'admin')
    return next(new AppError('Forbidden', 403));   // 403 not 401 — they ARE authenticated
  req.task = task;
  next();
};
```
> **Broken access control is OWASP #1.** Always check ownership server-side; never trust an id from the client to imply permission.

---

## Lesson 5.5 — OWASP Top 10 (hands-on highlights)

1. **Broken Access Control** — enforce authz on every endpoint; deny by default. (See 5.4.)
2. **Cryptographic failures** — TLS everywhere; bcrypt/argon2 for passwords; never log secrets.
3. **Injection** — including **NoSQL injection**:
   ```js
   // VULNERABLE: attacker sends { "email": { "$ne": null }, "password": {"$ne": null} }
   User.findOne({ email: req.body.email, password: req.body.password });
   // FIX: validate types (Zod → strings only), never pass raw objects as query operators,
   // use parameterized SQL ($1 placeholders), and sanitize with express-mongo-sanitize.
   ```
4. **Insecure design** — threat-model; rate limit; least privilege.
5. **Security misconfiguration** — `helmet()`, disable `x-powered-by`, no stack traces to clients, secure CORS (allowlist origins, not `*` with credentials).
6. **Vulnerable components** — `npm audit`, Snyk/Dependabot, pin & update deps.
7. **Auth failures** — strong password policy, lockout/rate-limit, secure session mgmt (above).
8. **Data integrity failures** — verify webhooks with signatures; sign/verify what matters.
9. **Logging/monitoring failures** — log auth events; alert on anomalies (Module 10).
10. **SSRF** — validate/allowlist outbound URLs; block requests to internal IP ranges.

```js
// A sane baseline
app.use(require('helmet')());
app.use(require('express-mongo-sanitize')());
app.use(require('cors')({ origin: ['https://app.example.com'], credentials: true }));
app.disable('x-powered-by');
```

**Secrets**: never commit them. Use env vars locally (`.env` in `.gitignore`, commit `.env.example`), and a secrets manager in production (Module 09). Validate required env at startup and crash if missing.

---

## Practice (build "Auth Service")

1. Register/login with bcrypt; same error for bad email vs bad password; login rate-limited.
2. Access (15m) + refresh (7d) JWTs in httpOnly Secure SameSite cookies.
3. Refresh rotation with `jti` stored in Redis; logout revokes; `/auth/refresh` issues a new pair.
4. `authenticate` + `authorize('admin')` + an ownership check on a user-owned resource.
5. Apply the security baseline (helmet, sanitize, CORS allowlist, env validation).
6. **Attack your own app**: craft a NoSQL-injection login payload and a broken-access-control request (access another user's resource). Then fix both and re-test.

---

## Solutions (sketches)

- **NoSQL injection** is defeated by Zod (`email: z.string().email()` forces a string, so `{$ne:null}` is rejected at validation) plus `express-mongo-sanitize` stripping `$`/`.` keys.
- **Broken access control**: the `ownsResource` middleware returns 403 when `task.ownerId !== req.user.sub`. Before the fix, `GET /tasks/:id` returned anyone's task — verify the difference.
- **Revocation**: store `jti` → set in Redis on login; `SISMEMBER`/`GET` check on refresh; `del` on logout.

---

## ✅ Checkpoint

- [ ] Passwords are bcrypt/argon2 hashed; login errors don't leak which field failed.
- [ ] Tokens live in httpOnly cookies; you can explain why not localStorage.
- [ ] Refresh tokens rotate and can be revoked.
- [ ] Every endpoint enforces authn + authz; ownership is checked server-side.
- [ ] You demonstrated and then fixed a NoSQL injection and a broken-access-control bug.

Next → [Module 06 — Architecture & Messaging](phase-06-architecture-messaging.md)
