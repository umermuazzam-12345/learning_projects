# Module 07 — System Design (LLD + HLD)

**Goal:** design maintainable code (LLD) and scalable systems (HLD); pass design interviews.
**Time:** ~6 weeks, then revisit forever · **Prereq:** Modules 02–06.

> Anchor book: **Designing Data-Intensive Applications** (Kleppmann). Read it across this module.

---

# Part A — Low-Level Design (LLD)

## Lesson 7.1 — SOLID

- **S**ingle Responsibility — a class has one reason to change.
- **O**pen/Closed — open to extension, closed to modification (add a new strategy, don't edit existing).
- **L**iskov Substitution — subtypes must be usable wherever the base type is.
- **I**nterface Segregation — many small interfaces over one fat one.
- **D**ependency Inversion — depend on abstractions, not concretions (inject the repo, don't `require` it directly).

Your Module 02 layering already applies SRP (controller vs service vs repo) and DIP (service depends on a repo interface).

## Lesson 7.2 — Patterns that earn their keep

```js
// Strategy — swap algorithms behind a common interface (e.g. payment providers)
class PaymentService {
  constructor(provider) { this.provider = provider; }   // inject Stripe/PayPal strategy
  pay(amount) { return this.provider.charge(amount); }
}

// Repository — abstract data access (already used). Lets you swap Mongo↔Postgres.
// Factory — centralize object creation. Adapter — wrap a 3rd-party API to your interface.
// Observer — pub/sub within a process (EventEmitter). Singleton — one DB pool (use carefully).
```

Also know: Clean/Hexagonal architecture (domain core independent of frameworks & DB), DRY/KISS/YAGNI.

## Lesson 7.3 — LLD practice problems
Design the classes/interfaces (not full code) for: a **rate limiter**, a **parking lot**, a **notification service** (email/SMS/push via Strategy), an **elevator system**, a **URL shortener** (encoding service + repo). For each: entities, responsibilities, key methods, and which patterns apply.

---

# Part B — High-Level Design (HLD)

## Lesson 7.4 — The building blocks

- **Load balancer** (L4 transport / L7 application) spreads traffic across stateless app instances. Make services **stateless** (no in-memory sessions → use Redis) so you can scale horizontally.
- **Caching layers**: client → CDN (static/edge) → application (Redis) → database. Each cuts load on the next.
- **Database scaling**:
  - **Replication** (leader-follower): one writer, many read replicas → scale reads + HA.
  - **Sharding/partitioning**: split data across nodes by a shard key → scale writes + storage. Choose the shard key carefully (avoid hot shards).
- **Async processing**: queues smooth spikes and decouple (Module 06).
- **Search**: Elasticsearch for full-text/faceted search. **Object storage**: S3 for files/images. **CDN**: cache static + offload bandwidth.

## Lesson 7.5 — Consistency & the hard parts

- **Strong consistency**: every read sees the latest write (costly across nodes).
- **Eventual consistency**: replicas converge over time (cheaper, higher availability) — fine for feeds, counts.
- **CAP**: under partition, choose C or A. **PACELC**: else, latency vs consistency.
- **Idempotency & exactly-once**: networks retry → design operations to be safe to repeat.

## Lesson 7.6 — Estimation (back-of-the-envelope)

Practice sizing before designing:
- **QPS**: 100M requests/day ÷ 86,400 s ≈ ~1,160 avg QPS; peak ≈ 2–3×.
- **Storage**: 1M new items/day × 1KB = 1GB/day ≈ 365GB/yr (before replication).
- **Latency numbers** to internalize: memory ~100ns, SSD read ~150µs, intra-DC round trip ~0.5ms, disk seek ~10ms, cross-continent RTT ~150ms.

## Lesson 7.7 — Rate limiting algorithms
Token bucket (allow bursts up to bucket size, refill at rate R), leaky bucket (smooth constant output), fixed window (simple, boundary spikes), sliding window log/counter (accurate, more memory). Implement token bucket in Redis as practice.

---

## Worked design 1 — URL Shortener (TinyURL)

1. **Requirements**: shorten a long URL → short code; redirect; ~100:1 read:write; analytics (optional). Scale: 100M new URLs/month.
2. **Estimate**: 100M/mo ≈ 40 writes/s; reads ≈ 4,000/s. 6-char base62 = 62⁶ ≈ 56B codes — plenty.
3. **API**: `POST /shorten {url} → {code}`; `GET /:code → 301 redirect`.
4. **Data**: `{ code (PK), longUrl, createdAt, ownerId }`. Store in a KV/DB; reads dominate.
5. **Code generation**: hash + truncate (collision check) OR a counter encoded in base62 (no collisions; use a distributed counter / range-allocation per node).
6. **Scale the reads**: cache hot codes in Redis (cache-aside); CDN/edge for redirects; read replicas.
7. **Bottlenecks/trade-offs**: counter is a hotspot → pre-allocate id ranges per app server. 301 (cached by browser, fewer hits) vs 302 (lets you keep counting analytics).

## Worked design 2 — News Feed
- **Fan-out on write** (push): precompute each follower's feed on post → fast reads, expensive for celebrities. **Fan-out on read** (pull): assemble feed at request time → cheap writes, slower reads. **Hybrid**: push for normal users, pull for celebrities. Cache feeds in Redis; store posts in a scalable store; rank with a scoring service.

---

## Practice

1. **LLD**: fully design (entities + methods + patterns) a notification service supporting email/SMS/push with retry and user preferences.
2. **HLD**: design a rate limiter as a shared service (algorithm, storage, where it sits, multi-instance correctness).
3. **HLD**: design a chat system (1:1 + groups): connection handling (WebSockets), message storage, delivery/read receipts, online presence, scaling across servers (Redis pub/sub).
4. **Estimation drill**: size storage + QPS + cache memory for a photo-sharing service with 10M DAU posting 2 photos/day at 2MB each.
5. Write each design as a 1-page doc: requirements → estimates → API → data model → architecture diagram → bottlenecks → trade-offs.

---

## ✅ Checkpoint

- [ ] You can apply SOLID and name the pattern that fits a given problem.
- [ ] You can run a 45-min design: requirements → estimates → API → data → architecture → bottlenecks → trade-offs.
- [ ] You can explain replication vs sharding and pick a shard key.
- [ ] You can reason about strong vs eventual consistency and cite CAP/PACELC.
- [ ] You can do back-of-envelope QPS/storage estimates.

Next → [Module 08 — Docker & Kubernetes](phase-08-docker-kubernetes.md)
