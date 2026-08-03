# Node.js Best Practices Guide

A living reference guide for building production-ready Node.js applications.  
Covers architecture, security, performance, testing, deployment, and more.

---

## Table of Contents

| # | Topic | Description |
|---|-------|-------------|
| 01 | [Project Structure](01-project-structure.md) | Folder organization, layered architecture, module boundaries |
| 02 | [Environment & Configuration](02-environment-config.md) | Env variables, config management, secrets handling |
| 03 | [API Design & Versioning](03-api-design-versioning.md) | RESTful conventions, route versioning, response formats |
| 04 | [Error Handling](04-error-handling.md) | Centralized errors, async error catching, operational vs programmer errors |
| 05 | [Authentication & Security](05-authentication-security.md) | JWT, bcrypt, helmet, rate limiting, CORS, OWASP protections |
| 06 | [Database Patterns (MongoDB)](06-database-patterns.md) | Mongoose modeling, indexing, transactions, connection management |
| 07 | [Validation & Sanitization](07-validation-sanitization.md) | Joi/Zod schemas, input cleaning, request validation middleware |
| 08 | [Logging & Monitoring](08-logging-monitoring.md) | Structured logging with Winston/Pino, log levels, request tracing |
| 09 | [Testing Strategies](09-testing.md) | Unit, integration, e2e tests with Jest and Supertest |
| 10 | [Performance & Scalability](10-performance.md) | Caching, clustering, async patterns, memory management |
| 11 | [Deployment & CI/CD](11-deployment.md) | Docker, PM2, GitHub Actions, health checks, graceful shutdown |
| 12 | [Code Quality & Standards](12-code-quality.md) | ESLint, Prettier, Husky, commit conventions, PR hygiene |

---

## How to Use This Guide

- **Learning**: Read from start to finish for a comprehensive overview.
- **Reference**: Jump to any section when you need a quick refresher.
- **Updating**: Each file is self-contained — update or add sections as you learn new patterns.

## Quick-Start Checklist

When starting a new Node.js project, make sure you have:

- [ ] Layered folder structure (routes → controllers → services → models)
- [ ] `.env` file with a validated config module
- [ ] Centralized error handling middleware
- [ ] Request validation on all endpoints
- [ ] Authentication & authorization middleware
- [ ] Structured logging (not `console.log`)
- [ ] At least integration tests for critical paths
- [ ] Linting + formatting + pre-commit hooks
- [ ] Dockerfile + docker-compose for local dev
- [ ] README with setup instructions
