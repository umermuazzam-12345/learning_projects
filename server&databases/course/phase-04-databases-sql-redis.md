# Module 04 — Database Design, SQL & Redis Caching

**Goal:** become database-literate beyond MongoDB; cache effectively.
**Time:** ~3 weeks · **Prereq:** Module 03.

> Why SQL if you use MongoDB? Most companies run relational databases. Understanding both makes you choose correctly — and interviews expect it.

---

## Lesson 4.1 — Relational fundamentals

**Normalization** removes redundancy by splitting data into related tables:
- **1NF**: atomic columns, no repeating groups.
- **2NF**: no partial dependency on part of a composite key.
- **3NF**: no transitive dependency (non-key depends only on the key).

```sql
-- Normalized: users and orders separated, joined by foreign key
CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  created_at TIMESTAMPTZ DEFAULT now()
);
CREATE TABLE orders (
  id SERIAL PRIMARY KEY,
  user_id INT NOT NULL REFERENCES users(id),
  total NUMERIC(10,2) NOT NULL,
  created_at TIMESTAMPTZ DEFAULT now()
);
```

**Denormalize deliberately** (e.g. store an `order_count` on users) only when read performance demands it — and accept the update cost.

---

## Lesson 4.2 — SQL you actually need

```sql
-- Join + aggregate: revenue per user
SELECT u.email, COUNT(o.id) AS orders, COALESCE(SUM(o.total), 0) AS revenue
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
GROUP BY u.id
HAVING SUM(o.total) > 1000
ORDER BY revenue DESC;

-- CTE + window function: rank orders per user by amount
WITH ranked AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY total DESC) AS rn
  FROM orders
)
SELECT * FROM ranked WHERE rn <= 3;   -- top 3 orders per user

-- Always read the plan for slow queries
EXPLAIN ANALYZE SELECT * FROM orders WHERE user_id = 42;
```
Add indexes on foreign keys and columns in `WHERE`/`JOIN`/`ORDER BY`. A `Seq Scan` on a big table in `EXPLAIN` is the SQL equivalent of `COLLSCAN`.

---

## Lesson 4.3 — ACID & isolation levels

**ACID**: Atomicity, Consistency, Isolation, Durability.

Isolation levels trade correctness for concurrency. Each prevents more anomalies:

| Level | Prevents | Allows |
|-------|----------|--------|
| Read Uncommitted | — | dirty reads |
| Read Committed (PG default) | dirty reads | non-repeatable reads, phantoms |
| Repeatable Read | + non-repeatable reads | phantoms (PG also blocks these via MVCC) |
| Serializable | everything (acts as if serial) | lowest concurrency |

```sql
-- Classic lost-update bug under Read Committed:
-- two txns both read balance=100, both write 100-10 → final 90 instead of 80.
-- Fix: SELECT ... FOR UPDATE (row lock) or use atomic UPDATE balance = balance - 10.
BEGIN;
UPDATE accounts SET balance = balance - 10 WHERE id = 1;  -- atomic, no read-modify-write
COMMIT;
```

**N+1 query problem** (the cross-DB classic): fetching a list, then a query per item.
```js
const posts = await db.posts.findAll();              // 1 query
for (const p of posts) p.author = await db.users.find(p.authorId);  // N queries — BAD
// Fix: one join, or fetch all author ids then one IN query.
```

---

## Lesson 4.4 — SQL vs NoSQL & CAP

| Choose relational (Postgres) when… | Choose document (MongoDB) when… |
|---|---|
| Strong relations, complex joins, reporting | Flexible/evolving schema, document-shaped data |
| Multi-row transactions are central | Horizontal scale & high write throughput |
| Strong consistency required | Read patterns map to single documents |

**CAP theorem**: in a network partition you can keep **Consistency** OR **Availability**, not both. (PACELC adds: else, latency vs consistency.) Most systems are tunable — e.g. MongoDB write concern, Postgres sync replication.

**Polyglot persistence**: real systems mix stores — Postgres for transactions, MongoDB for catalog, Redis for cache/sessions, Elasticsearch for search.

---

## Lesson 4.5 — Redis: caching & more

Redis is an in-memory key-value store: microsecond reads, perfect for caching, sessions, rate limiting, queues, pub/sub.

### Cache-aside (the default pattern)

```js
const Redis = require('ioredis');
const redis = new Redis();

async function getProduct(id) {
  const key = `product:${id}`;
  const cached = await redis.get(key);
  if (cached) return JSON.parse(cached);            // cache hit

  const product = await Product.findById(id).lean(); // cache miss → DB
  if (product) await redis.set(key, JSON.stringify(product), 'EX', 300); // TTL 5 min
  return product;
}

// Invalidate on write — the hard part of caching
async function updateProduct(id, data) {
  const updated = await Product.findByIdAndUpdate(id, data, { new: true });
  await redis.del(`product:${id}`);                 // evict stale entry
  return updated;
}
```

Other strategies: **write-through** (write cache + DB together), **read-through** (cache loads from DB itself). Eviction: set `maxmemory` + policy (`allkeys-lru`).

> "There are only two hard things in CS: cache invalidation and naming things." Always set a TTL as a safety net even with explicit invalidation.

### Other Redis uses
```js
// Rate limiting (fixed window)
const n = await redis.incr(`rate:${ip}`);
if (n === 1) await redis.expire(`rate:${ip}`, 60);
if (n > 100) throw new AppError('Too many requests', 429);

// Sessions: store session blob with TTL (see Module 05)
// Distributed lock (simplified): SET key val NX PX 30000
// Pub/Sub: redis.publish('channel', msg) / redis.subscribe(...)
```

---

## Practice

1. **Dual model.** Model a blog (users, posts, comments) in **PostgreSQL** and in **MongoDB**. Write these in both: (a) post with author + comment count, (b) top 5 authors by post count, (c) recent comments across all posts.
2. **Isolation bug.** Reproduce a lost update with two concurrent transactions, then fix it two ways (atomic `UPDATE`, and `SELECT ... FOR UPDATE`).
3. **Cache layer.** Add cache-aside Redis caching to your Module 02 Tasks API `GET /tasks/:id`. Measure latency with and without the cache (use `performance.now()` or `autocannon`). Invalidate on update/delete.
4. **Rate limit with Redis.** Replace in-memory `express-rate-limit` with a Redis-backed limiter so it works across multiple instances.

---

## Solutions (sketches)

**2.** Atomic: `UPDATE accounts SET balance = balance - 10 WHERE id=1 AND balance >= 10;` check affected rows. Lock: `BEGIN; SELECT balance FROM accounts WHERE id=1 FOR UPDATE; ... COMMIT;`.

**3.** First call hits DB (~tens of ms incl. network), subsequent calls hit Redis (sub-ms). On `PATCH /tasks/:id`, call `redis.del('task:'+id)`.

**4.** Use the `incr`+`expire` snippet keyed by `ip:route`; this shares state across instances because Redis is central — in-memory limiters don't.

---

## ✅ Checkpoint

- [ ] You can write joins, CTEs, and window functions in SQL and read `EXPLAIN ANALYZE`.
- [ ] You can explain a lost update and which isolation level / technique prevents it.
- [ ] You can justify SQL vs NoSQL for a given workload and reference CAP.
- [ ] You implemented cache-aside with TTL and correct invalidation, and measured the win.

Next → [Module 05 — Auth & Security](phase-05-auth-security.md)
