# Module 12 — Capstone Projects & Best Practices

**Goal:** combine everything into production-grade systems that prove your skills.
**Time:** ongoing · **Prereq:** Modules 00–11.

Build **2–3** of these end-to-end. These are your portfolio and your interview talking points. Each must exercise the full stack of skills below.

---

## What "production-grade" means (apply to every project)

- [ ] **Architecture**: clean layered structure (routes/controllers/services/repos), 12-factor config, env validation at startup.
- [ ] **Auth & security**: JWT (access+refresh, rotation), RBAC + ownership checks, OWASP baseline (helmet, sanitize, CORS allowlist), secrets in a manager.
- [ ] **Data**: deliberate schema design, correct indexes (proven via `explain`), transactions where needed.
- [ ] **Caching**: Redis cache-aside on hot reads with invalidation.
- [ ] **Async**: a background worker (BullMQ) for slow work, with retries + idempotency + DLQ.
- [ ] **API quality**: validation (Zod), consistent error shape, cursor pagination, OpenAPI docs.
- [ ] **Tests**: unit (services) + integration (Testcontainers) + a k6 load test, in CI.
- [ ] **Containers**: multi-stage Dockerfile + docker-compose for local; deployable to K8s.
- [ ] **CI/CD**: GitHub Actions — lint, test, build, scan, deploy.
- [ ] **Observability**: structured logs w/ correlation ids, Prometheus metrics, a Grafana dashboard, health endpoints, graceful shutdown.
- [ ] **Cloud**: deployed to AWS (ECS/EKS) with managed DB + Redis; provisioned with Terraform.
- [ ] **Docs**: README (run/deploy instructions), architecture diagram, `.env.example`, API docs.

---

## Project 1 — E-commerce Backend (recommended first)

**Why**: touches transactions, payments, inventory, async, and RBAC — the most well-rounded.

**Core features**
- Catalog: products, categories, search + filter, cursor pagination, Redis-cached product reads.
- Cart & checkout: add/remove items, stock validation.
- Orders: place order in a **transaction** (decrement stock + create order atomically); idempotency key on checkout.
- Payments: Stripe integration; verify webhooks (signature) and process them via a queue.
- Inventory & fulfillment: order status state machine; "order placed/paid/shipped" events via BullMQ → email worker.
- Admin: RBAC-protected product/order management.

**Stretch**: split the email/notification worker into its own service; add the outbox pattern for reliable event publishing.

---

## Project 2 — Real-time Chat / Collaboration

**Why**: teaches WebSockets, presence, and horizontal scaling of stateful connections.

**Core features**
- Auth'd WebSocket connections (Socket.IO); 1:1 and group rooms.
- Message persistence (MongoDB) with history pagination; delivery + read receipts.
- Online presence; typing indicators.
- **Scale across instances** using the Redis adapter (Socket.IO pub/sub) so users on different servers can chat.
- Rate limiting per connection; message size limits.

**Stretch**: end-to-end delivery guarantees, message search (Elasticsearch), file attachments to S3.

---

## Project 3 — Multi-tenant SaaS API

**Why**: teaches tenant isolation, metering, and plan-based limits — very employable.

**Core features**
- Tenant model with strict data isolation (every query scoped by `tenantId`; enforce in the repo layer).
- Plans (free/pro/enterprise) with **per-plan rate limits** (Redis) and feature flags.
- Usage metering (count API calls / resources) for billing.
- Billing integration (Stripe subscriptions) + webhook handling.
- Admin + per-tenant RBAC.

**Stretch**: per-tenant data export (background job), audit log, soft-delete + data retention.

---

## Other strong options
- **URL shortener at scale** — implement Module 07's worked design for real, with analytics + caching + base62 id allocation.
- **Video/file processing service** — upload to S3, transcode/resize in a worker pool, notify via SSE/webhook.
- **Job board / API aggregator** — scheduled ingestion jobs, dedup, search, caching.

---

## Engineering practices to internalize (career-long)

- **12-Factor App**: config in env, stateless processes, logs as streams, dev/prod parity, disposability.
- **Git hygiene**: feature branches, small PRs, conventional commits, branch protection, code review.
- **TypeScript** everywhere by now — strict mode; types are documentation that can't go stale.
- **Linting/formatting**: ESLint + Prettier in CI; fail the build on violations.
- **Secrets**: never in git; `.env.example` committed; rotate periodically.
- **Documentation**: a README that lets a stranger run it in 5 minutes; an architecture diagram; ADRs (Architecture Decision Records) for big choices.
- **Keep learning in public**: write up one design decision per project — explaining it cements it and builds your profile.

---

## ✅ Final Checkpoint — you're an intermediate→advanced backend engineer when you can:

- [ ] Take a vague feature request → design data model + API + architecture with trade-offs.
- [ ] Build it with clean layering, validation, auth, caching, and async processing.
- [ ] Prove correctness with unit + integration tests and performance with a load test.
- [ ] Containerize, deploy to the cloud via CI/CD + IaC, and operate it with logs/metrics/alerts.
- [ ] Diagnose a production issue: read logs/metrics/traces, find the bottleneck, fix it, verify.
- [ ] Explain every choice you made and what you'd do differently at 100× scale.

---

## Where to go next (advanced specialization)
- **Distributed systems** depth: consensus (Raft), event sourcing/CQRS in anger, Kafka streaming.
- **Platform/SRE**: deeper Kubernetes, service mesh (Istio), chaos engineering, advanced observability (OpenTelemetry everywhere).
- **Data engineering**: pipelines, warehouses, streaming analytics.
- **Staff-level system design**: lead designs, write RFCs, mentor.

Keep the [BACKEND_ROADMAP](../BACKEND_ROADMAP.md) checkboxes updated. Re-read *Designing Data-Intensive Applications* a year from now — you'll understand far more the second time.

**You've finished the course. Now go build and ship something real.**
