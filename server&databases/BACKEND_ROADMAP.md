# Backend Engineering Roadmap — Node.js, Express, MongoDB → Senior Backend Engineer

> Starting point: comfortable with Node.js, Express, and MongoDB basics.
> Goal: intermediate → advanced backend engineer with system design, cloud, and DevOps skills.
> Estimated total time: 9–14 months at ~10–15 hrs/week. Adjust freely.

**How to use this roadmap**
- Each phase has *Learn* (concepts), *Do* (hands-on), and *Done when* (objective checkpoints).
- Build the project at the end of each phase. Reading without building will not stick.
- Don't skip Phase 0 — it removes habits that will hurt you later.
- Track progress by checking the boxes.

---

## Phase 0 — JavaScript & Async Foundations (refresh) · ~2 weeks

You can't write advanced Node without truly understanding the runtime.

**Learn**
- [ ] The event loop in depth: macrotasks vs microtasks, `process.nextTick`, `setImmediate`, phases (timers, pending, poll, check, close).
- [ ] Promises internals, `async/await` desugaring, error propagation, `Promise.all` vs `allSettled` vs `race` vs `any`.
- [ ] Closures, `this` binding, prototypal inheritance, modules (CommonJS vs ESM, `import`/`export`, dual packages).
- [ ] Memory model: stack vs heap, garbage collection, common leak sources (timers, listeners, closures over large objects).

**Do**
- [ ] Predict the output of 10 tricky event-loop ordering snippets, then verify.
- [ ] Convert a callback-based module to promises, then to async/await.

**Done when** you can explain why `setTimeout(fn, 0)` runs after a resolved promise's `.then`.

---

## Phase 1 — Advanced Node.js · ~4 weeks

**Learn**
- [ ] Streams: Readable, Writable, Duplex, Transform; backpressure; piping; when streams beat buffering.
- [ ] Buffers and binary data; encoding/decoding.
- [ ] `EventEmitter` and building event-driven modules.
- [ ] Worker Threads vs Child Processes vs Cluster — when to use each; the `cluster` module and `pm2`.
- [ ] Error handling strategy: operational vs programmer errors, `uncaughtException`, `unhandledRejection`, graceful shutdown (SIGTERM/SIGINT, draining connections).
- [ ] Performance: CPU profiling (`--prof`, `clinic.js`), flame graphs, the `perf_hooks` module, avoiding event-loop blocking.
- [ ] Native debugging with `node --inspect` + Chrome DevTools.
- [ ] Package management deep-dive: semver, lockfiles, `npm` vs `pnpm`, monorepos (workspaces), publishing a package.

**Do**
- [ ] Build a CLI tool that processes a large (>1GB) file using streams without loading it into memory.
- [ ] Build a CPU-bound task (e.g. image resize / hashing) offloaded to Worker Threads, benchmark vs blocking version.
- [ ] Add graceful shutdown to an existing Express app.

**Done when** you can take a slow endpoint, profile it, and identify whether it's I/O-bound or CPU-bound.

---

## Phase 2 — Advanced Express.js & API Design · ~4 weeks

**Learn**
- [ ] Middleware architecture deeply: order, error-handling middleware (4-arg), `next(err)`, async error wrappers.
- [ ] Structuring large apps: layered architecture (routes → controllers → services → repositories/models), dependency injection.
- [ ] Request validation (Zod / Joi / express-validator), centralized error handling, consistent error response shape.
- [ ] Rate limiting, request throttling, CORS, compression, helmet, body-size limits.
- [ ] File uploads (multer, streaming to storage), pagination strategies (offset vs cursor/keyset).
- [ ] API design: REST maturity, resource modeling, status codes, idempotency, versioning, HATEOAS basics.
- [ ] OpenAPI/Swagger documentation; contract-first design.
- [ ] Alternatives & when to use them: GraphQL (Apollo), gRPC, tRPC, WebSockets (Socket.IO).
- [ ] Consider **NestJS** here — it formalizes the architecture patterns above and is widely used in industry.

**Do**
- [ ] Refactor a flat Express app into a clean layered architecture with services and repositories.
- [ ] Add full input validation + a global error handler returning RFC 7807-style problem details.
- [ ] Generate OpenAPI docs and serve Swagger UI.
- [ ] Implement cursor-based pagination on a MongoDB collection.

**Done when** a new endpoint follows a clear, repeatable pattern and validation/errors are centralized.

---

## Phase 3 — MongoDB Intermediate → Advanced & Data Modeling · ~5 weeks

**Learn — Modeling**
- [ ] Schema design patterns: embedding vs referencing, one-to-few/many/squillions, the extended-reference, subset, computed, bucket, outlier, and schema-versioning patterns.
- [ ] Denormalization trade-offs; designing for your query patterns, not your entities.
- [ ] Data consistency without joins; when to duplicate data.

**Learn — Aggregation & Queries**
- [ ] Aggregation framework in depth: `$match`, `$group`, `$project`, `$lookup`, `$unwind`, `$facet`, `$bucket`, `$graphLookup`, `$merge`/`$out`, window functions.
- [ ] Indexing: single/compound/multikey/text/geo/wildcard; the ESR rule (Equality, Sort, Range); covered queries; partial & TTL indexes.
- [ ] `explain()` and query planning — reading `executionStats`, spotting COLLSCAN.

**Learn — Operations**
- [ ] Transactions (multi-document ACID), read/write concerns, read preferences.
- [ ] Replica sets (high availability) and sharding (horizontal scaling) — concepts and when each matters.
- [ ] Change Streams for event-driven reactions.
- [ ] Mongoose advanced: discriminators, virtuals, middleware/hooks, lean queries, `populate` performance, connection pooling.

**Do**
- [ ] Take a relational-style schema and redesign it idiomatically for MongoDB.
- [ ] Build a reporting endpoint powered by a multi-stage aggregation pipeline.
- [ ] Find a slow query, add the right compound index using ESR, and prove the improvement with `explain()`.
- [ ] Implement a transaction (e.g. transfer / order placement) with proper rollback.

**Done when** you choose embed vs reference by query pattern and can optimize a query from `explain` output.

---

## Phase 4 — Database Design & Optimization (incl. SQL) · ~3 weeks

> Real backend roles expect relational knowledge too. Don't skip this.

**Learn**
- [ ] Relational fundamentals: normalization (1NF–3NF) and deliberate denormalization, primary/foreign keys, joins.
- [ ] SQL proficiency: complex queries, subqueries, CTEs, window functions, indexes, `EXPLAIN ANALYZE`.
- [ ] ACID, transaction isolation levels (read committed, repeatable read, serializable) and the anomalies they prevent.
- [ ] Connection pooling, N+1 query problem, query optimization.
- [ ] SQL vs NoSQL trade-offs; polyglot persistence; CAP theorem; when to pick which database.
- [ ] **Caching with Redis**: cache-aside, read/write-through, TTL/eviction, cache invalidation, distributed locks, rate limiting, sessions, pub/sub.

**Do**
- [ ] Model the same domain in PostgreSQL and MongoDB; write the same 5 queries in each and compare.
- [ ] Add a Redis cache-aside layer to an existing MongoDB-backed endpoint; measure latency before/after.

**Done when** you can justify a database choice for a given workload and explain an isolation-level bug.

---

## Phase 5 — Authentication, Authorization & Security · ~4 weeks

**Learn**
- [ ] Password storage: bcrypt/argon2, salting, never rolling your own crypto.
- [ ] Sessions vs JWT: trade-offs, where to store tokens (httpOnly cookies vs localStorage), access + refresh token rotation, revocation strategies.
- [ ] OAuth 2.0 & OpenID Connect flows; social login; SSO.
- [ ] Authorization models: RBAC, ABAC, scopes/permissions.
- [ ] OWASP Top 10 hands-on: injection (NoSQL injection too), XSS, CSRF, SSRF, broken access control, security misconfiguration.
- [ ] HTTPS/TLS, secrets management (env vars → vaults), secure headers, CORS done right.
- [ ] API security: API keys, rate limiting against abuse, input sanitization, mass-assignment protection.
- [ ] Auditing & dependency security: `npm audit`, Snyk, supply-chain awareness.

**Do**
- [ ] Build a complete auth system: register/login, hashed passwords, access+refresh JWTs in httpOnly cookies with rotation and logout/revocation.
- [ ] Add RBAC middleware (e.g. user/admin) protecting routes.
- [ ] Deliberately introduce and then fix a NoSQL injection and a broken-access-control bug.

**Done when** you can defend each item in the OWASP Top 10 in your own app.

---

## Phase 6 — API Architecture, Messaging & Microservices · ~4 weeks

**Learn**
- [ ] Monolith vs modular monolith vs microservices — and why "start with a monolith" is usually right.
- [ ] Service communication: synchronous (REST/gRPC) vs asynchronous (message queues/events).
- [ ] Message brokers: RabbitMQ (queues) and Kafka (event streaming/log) — concepts, when each fits.
- [ ] Patterns: API gateway, BFF, service discovery, circuit breaker, retry with backoff, idempotency keys, outbox pattern, saga (distributed transactions), CQRS & event sourcing (awareness level).
- [ ] Background jobs & scheduling: BullMQ/Redis queues, cron, retries, dead-letter queues.
- [ ] Webhooks: producing and consuming reliably (signatures, retries, idempotency).

**Do**
- [ ] Split one capability (e.g. notifications/email) out of a monolith into a worker consuming a queue.
- [ ] Implement a job queue with BullMQ that processes tasks with retries and a dead-letter queue.
- [ ] Add a circuit breaker + retry/backoff around an unreliable external API call.

**Done when** you can decide sync vs async for a given inter-service interaction and justify it.

---

## Phase 7 — System Design: LLD & HLD · ~6 weeks (ongoing thereafter)

**Learn — Low-Level Design (LLD)**
- [ ] SOLID principles, DRY/KISS/YAGNI.
- [ ] Design patterns that matter for backend: Factory, Strategy, Repository, Adapter, Observer, Singleton (and its dangers), Dependency Injection.
- [ ] Clean/Hexagonal architecture, separation of concerns, writing testable code.
- [ ] Practice: design a rate limiter, a parking lot, a notification service, a URL shortener class model.

**Learn — High-Level Design (HLD)**
- [ ] Scalability: vertical vs horizontal, stateless services, load balancing (L4/L7), reverse proxies (Nginx).
- [ ] Caching layers (client, CDN, app, DB), cache invalidation strategies.
- [ ] Database scaling: replication, sharding/partitioning, read replicas, leader-follower.
- [ ] Consistency models: strong vs eventual; CAP and PACELC.
- [ ] Async processing, message queues, idempotency, backpressure at scale.
- [ ] Estimation: back-of-envelope (QPS, storage, bandwidth), latency numbers every engineer should know.
- [ ] Rate limiting algorithms (token bucket, leaky bucket, sliding window).
- [ ] Search (Elasticsearch), object storage (S3), CDNs.
- [ ] Observability, fault tolerance, graceful degradation, single points of failure.

**Do (design these end-to-end with diagrams + trade-offs)**
- [ ] URL shortener (TinyURL)
- [ ] Rate limiter
- [ ] News feed / timeline
- [ ] Chat system (WhatsApp-lite)
- [ ] Notification service
- [ ] A design relevant to your domain

**Resources**: *Designing Data-Intensive Applications* (Kleppmann) — the single most valuable book here; "System Design Primer" (GitHub); Hello Interview / ByteByteGo for structure.

**Done when** you can run a 45-minute system design discussion: requirements → estimates → API → data model → architecture → bottlenecks → trade-offs.

---

## Phase 8 — Containers: Docker & Kubernetes · ~4 weeks

**Learn — Docker**
- [ ] Images vs containers, Dockerfile, layers & caching, multi-stage builds, small/secure images (distroless/alpine), non-root user.
- [ ] Volumes, networks, environment/secrets, `docker compose` for local multi-service dev.
- [ ] Registries; image scanning.

**Learn — Kubernetes**
- [ ] Why orchestration; Pods, Deployments, ReplicaSets, Services, Ingress.
- [ ] ConfigMaps & Secrets, liveness/readiness probes, resource requests/limits.
- [ ] Horizontal Pod Autoscaler, rolling updates & rollbacks, namespaces.
- [ ] Helm basics; awareness of service mesh (Istio) and managed K8s (EKS/AKS/GKE).

**Do**
- [ ] Containerize your Node app with a multi-stage Dockerfile (<150MB, non-root).
- [ ] Run app + MongoDB + Redis locally with `docker compose`.
- [ ] Deploy the app to a local cluster (kind/minikube) with Deployment, Service, Ingress, ConfigMap, Secret, and probes.

**Done when** you can containerize, compose, and deploy your stack to Kubernetes from scratch.

---

## Phase 9 — Cloud Platforms · ~4 weeks (pick ONE primary)

> Recommendation: **AWS** for breadth/jobs. Concepts transfer to Azure/GCP.

**Learn — core cloud concepts (provider-agnostic)**
- [ ] IAM (least privilege, roles vs users), regions/AZs, VPC/networking, security groups.
- [ ] Compute options: VMs (EC2), containers (ECS/Fargate, EKS), serverless (Lambda).
- [ ] Managed databases (RDS/PostgreSQL, DynamoDB), MongoDB Atlas.
- [ ] Object storage (S3), CDN (CloudFront), DNS (Route 53), load balancers (ALB/NLB).
- [ ] Queues/streaming (SQS, SNS, Kinesis), secrets (Secrets Manager/SSM).
- [ ] Infrastructure as Code: Terraform (preferred, multi-cloud) and/or CloudFormation.
- [ ] Cost awareness and the well-architected pillars.

**Do**
- [ ] Deploy your containerized app to the cloud (ECS Fargate or a managed K8s) behind a load balancer with HTTPS.
- [ ] Use a managed database (RDS or MongoDB Atlas) and store secrets in a secrets manager.
- [ ] Provision the above with Terraform so it's reproducible.

**Done when** you can stand up a production-shaped deployment from code, not clicks.

---

## Phase 10 — CI/CD, Monitoring, Logging & Reliability · ~3 weeks

**Learn — CI/CD**
- [ ] Pipeline stages: lint → test → build → scan → deploy.
- [ ] GitHub Actions (or GitLab CI): caching, matrices, secrets, environments, manual approvals.
- [ ] Build & push Docker images, automated deploys, rollback strategy.
- [ ] Deployment strategies: blue-green, canary, rolling; feature flags; database migrations in pipelines.

**Learn — Observability**
- [ ] The three pillars: logs, metrics, traces.
- [ ] Structured logging (pino/winston), correlation/request IDs, log levels, centralized logs (ELK / Loki / CloudWatch).
- [ ] Metrics with Prometheus + dashboards in Grafana (RED/USE methods).
- [ ] Distributed tracing (OpenTelemetry, Jaeger).
- [ ] Alerting & on-call basics, SLI/SLO/SLA, error budgets, health checks.

**Do**
- [ ] Build a GitHub Actions pipeline that tests, builds a Docker image, and deploys on merge to main.
- [ ] Add structured logging with request IDs and ship to a central place.
- [ ] Expose Prometheus metrics, build a Grafana dashboard, and set one alert.

**Done when** a push to main safely ships to production and you can observe its health afterward.

---

## Phase 11 — Testing & Performance Engineering · ~3 weeks (weave throughout, formalize here)

**Learn**
- [ ] Test pyramid: unit (Jest/Vitest), integration (supertest + test DB / Testcontainers), e2e.
- [ ] Mocking, fixtures, factories, test isolation, coverage (and its limits).
- [ ] TDD basics; contract testing for services.
- [ ] Load & stress testing: k6 / Artillery; finding breaking points.
- [ ] Performance: profiling under load, connection pool tuning, N+1 elimination, caching, pagination, payload size, compression, DB index review.

**Do**
- [ ] Reach meaningful coverage on a service layer with unit + integration tests using a real test DB (Testcontainers).
- [ ] Load test an endpoint with k6, find the bottleneck, fix it, and re-test to prove improvement.

**Done when** you ship changes with confidence because tests catch regressions, and you can quantify performance wins.

---

## Phase 12 — Capstone Projects & Best Practices · ongoing

Build 2–3 of these end-to-end, production-grade. These are your portfolio.

**Project ideas (pick by interest; each should hit auth, DB design, caching, queue, tests, Docker, CI/CD, cloud deploy, observability):**
- [ ] **E-commerce backend** — products, cart, orders, payments (Stripe), inventory with transactions, order events via queue, admin RBAC.
- [ ] **Real-time chat / collaboration** — WebSockets, presence, message history, horizontal scaling with Redis pub/sub.
- [ ] **Multi-tenant SaaS API** — tenant isolation, billing, usage metering, rate limiting per plan.
- [ ] **Video/file processing service** — uploads to S3, background workers, status via webhooks/SSE.
- [ ] **URL shortener at scale** — the system-design classic, actually built with analytics.

**Engineering best practices to apply on every project**
- [ ] Clean architecture, env-based config, 12-factor app principles.
- [ ] Meaningful README, API docs (OpenAPI), and an architecture diagram.
- [ ] Conventional commits, PR reviews, branch protection.
- [ ] Secrets never in git; `.env.example` committed.
- [ ] Linting + formatting (ESLint, Prettier) and TypeScript (strongly recommended — adopt it by now if you haven't).
- [ ] Graceful shutdown, health endpoints, structured logs, metrics.

---

## Cross-cutting: adopt TypeScript

Strongly recommended to migrate to **TypeScript** around Phase 2–3 and use it for everything afterward. It is effectively the industry standard for serious Node backends and will make every later phase (large apps, microservices, refactoring) safer.

---

## Suggested learning rhythm

- **Theory : practice ≈ 30 : 70.** Always end a topic by building something.
- **Keep a learning log / blog.** Explaining a concept proves you understand it.
- **Read source code** of popular libraries (Express, Fastify, BullMQ) once you're comfortable.
- **Revisit System Design (Phase 7) continuously** — it's a skill that compounds, not a one-time unit.

## Key resources (curated, not exhaustive)
- **Book:** *Designing Data-Intensive Applications* — Martin Kleppmann (essential).
- **Book:** *Node.js Design Patterns* — Casciaro & Mammino.
- **Docs:** Node.js, MongoDB University (free M-series courses), Kubernetes, AWS Skill Builder.
- **System design:** github.com/donnemartin/system-design-primer, ByteByteGo.
- **Practice:** Build, don't just watch. Ship to a real cloud with a real domain.

---

*Checkboxes are yours to tick. Revisit and re-scope this every 4–6 weeks based on what you find hard or interesting.*
