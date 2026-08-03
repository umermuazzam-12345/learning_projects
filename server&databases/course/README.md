# Backend Engineering — Full Course

A self-paced, build-as-you-learn course that implements the [BACKEND_ROADMAP](../BACKEND_ROADMAP.md).
Each module = **Lessons** (concept + annotated code) → **Practice** (exercises) → **Solutions** → **Checkpoint**.

## How to take this course

1. Read a lesson, then **type out** the code yourself (don't copy-paste). Run it.
2. Do the practice exercises *before* looking at solutions.
3. Don't move on until you pass the module's **Checkpoint**.
4. Keep a `notes.md` per module — write the answer to "what surprised me?".

## Setup (do this once)

```bash
# Node 20+ LTS recommended
node -v          # should be >= 20
npm -v

# We'll use these across modules — install as needed per module, not all at once.
# Editor: VS Code. Install REST Client or use curl/Postman for API testing.
```

Make a working folder per module: `mkdir m00 && cd m00 && npm init -y`.

## Modules

| # | File | Topic |
|---|------|-------|
| 00 | [phase-00-js-foundations.md](phase-00-js-foundations.md) | Event loop, promises, modules, memory |
| 01 | [phase-01-advanced-node.md](phase-01-advanced-node.md) | Streams, workers, profiling, graceful shutdown |
| 02 | [phase-02-express-api.md](phase-02-express-api.md) | Layered architecture, validation, API design |
| 03 | [phase-03-mongodb.md](phase-03-mongodb.md) | Modeling, aggregation, indexing, transactions |
| 04 | [phase-04-databases-sql-redis.md](phase-04-databases-sql-redis.md) | SQL, ACID, caching with Redis |
| 05 | [phase-05-auth-security.md](phase-05-auth-security.md) | JWT, OAuth, RBAC, OWASP |
| 06 | [phase-06-architecture-messaging.md](phase-06-architecture-messaging.md) | Queues, microservices, resilience patterns |
| 07 | [phase-07-system-design.md](phase-07-system-design.md) | LLD + HLD with worked designs |
| 08 | [phase-08-docker-kubernetes.md](phase-08-docker-kubernetes.md) | Containers & orchestration |
| 09 | [phase-09-cloud.md](phase-09-cloud.md) | AWS + Terraform (IaC) |
| 10 | [phase-10-cicd-observability.md](phase-10-cicd-observability.md) | CI/CD, logging, metrics, tracing |
| 11 | [phase-11-testing-performance.md](phase-11-testing-performance.md) | Test pyramid, load testing, tuning |
| 12 | [phase-12-capstone.md](phase-12-capstone.md) | Production-grade capstone projects |

> Tip: TypeScript is introduced as optional from Module 02 and recommended thereafter. Examples are in JS for accessibility, with TS notes where it matters.

Start here → [Module 00](phase-00-js-foundations.md).
