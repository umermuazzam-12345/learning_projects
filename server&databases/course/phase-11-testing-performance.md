# Module 11 — Testing & Performance Engineering

**Goal:** ship with confidence (tests) and quantify performance (load testing + tuning).
**Time:** ~3 weeks · weave testing throughout earlier modules · **Prereq:** Modules 02–10.

---

## Lesson 11.1 — The test pyramid

```
        /\        E2E (few)        — full stack, slow, brittle; cover critical journeys only
       /  \
      /----\      Integration (some) — service + real DB/queue; catch wiring bugs
     /      \
    /--------\    Unit (many)       — pure functions/services, fast, isolated
```
Most tests are unit; fewer integration; fewest E2E. Inverting this (mostly E2E) is the "ice cream cone" anti-pattern — slow and flaky.

## Lesson 11.2 — Unit tests (Jest/Vitest)

Test the **service layer** with a fake repository — no DB needed. This is why Module 02's layering matters.

```js
// users.service.test.js
const service = require('./users.service');

test('getUser throws 404 when not found', async () => {
  const fakeRepo = { findById: jest.fn().mockResolvedValue(null) };
  service.__setRepo(fakeRepo);              // or inject via constructor (DI)
  await expect(service.getUser('x')).rejects.toMatchObject({ statusCode: 404 });
  expect(fakeRepo.findById).toHaveBeenCalledWith('x');
});
```

Principles: one behavior per test; arrange-act-assert; no shared mutable state; test behavior, not implementation. **Coverage is a smell detector, not a goal** — 100% coverage of trivial code proves little; cover the logic that can break.

## Lesson 11.3 — Integration tests with a real DB (Testcontainers)

Mocks lie. For repositories and routes, test against a real MongoDB in a throwaway container.

```js
const { MongoDBContainer } = require('@testcontainers/mongodb');
const request = require('supertest');

let container, app;
beforeAll(async () => {
  container = await new MongoDBContainer('mongo:7').start();
  process.env.MONGO_URL = container.getConnectionString();
  app = require('../src/app');               // connects using the env var
}, 60_000);
afterAll(() => container.stop());

test('POST /tasks creates a task', async () => {
  const res = await request(app).post('/tasks').send({ title: 'learn testing' }).expect(201);
  expect(res.body).toMatchObject({ title: 'learn testing', done: false });
});
```

Also worth knowing: **contract testing** (Pact) verifies that a producer and consumer agree on an API shape — important across microservices.

## Lesson 11.4 — TDD in one paragraph
Red → Green → Refactor: write a failing test for the next small behavior, write the minimum code to pass, then clean up with the test as a safety net. You don't have to TDD everything, but practicing it sharpens design (testable code is decoupled code).

---

## Lesson 11.5 — Load & stress testing

Functional tests say "it's correct." Load tests say "it's correct *under traffic*."
- **Load test**: expected traffic — does it meet latency/throughput SLOs?
- **Stress test**: push past the limit — where does it break, and how (gracefully)?
- **Soak test**: sustained traffic for hours — memory leaks, resource exhaustion.

### k6 example

```js
// load.js
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '30s', target: 50 },   // ramp to 50 virtual users
    { duration: '1m',  target: 50 },   // hold
    { duration: '30s', target: 0 },    // ramp down
  ],
  thresholds: { http_req_duration: ['p(95)<300'], http_req_failed: ['rate<0.01'] },  // SLOs as pass/fail
};

export default function () {
  const res = http.get('http://localhost:3000/tasks');
  check(res, { 'status 200': (r) => r.status === 200 });
  sleep(1);
}
```
```bash
k6 run load.js        # fails the run if p95 > 300ms or error rate > 1%
```

---

## Lesson 11.6 — Performance tuning workflow

1. **Measure first** (load test + profile from Module 01). Never optimize on a hunch.
2. **Find the bottleneck** — usually one of:
   - **N+1 queries** → batch / join / `$lookup`.
   - **Missing index** → `explain()` (Module 03), add the ESR index.
   - **No caching** → cache-aside hot reads (Module 04).
   - **Blocking the event loop** → Worker Threads (Module 01).
   - **Connection pool too small** → tune `maxPoolSize`.
   - **Huge payloads** → paginate, `select` fields, enable compression.
3. **Change one thing, re-measure** — prove the win with numbers.
4. **Repeat** until you hit the SLO; then stop (YAGNI).

> Order of impact (usually): fix N+1 / add index ≫ add caching ≫ scale horizontally ≫ micro-optimize code.

---

## Practice

1. **Unit.** Achieve meaningful coverage of your service layer using fake repositories; test the error paths (404, 403, validation), not just the happy path.
2. **Integration.** Use Testcontainers + supertest to test your Tasks/Auth routes against a real Mongo + Redis. Cover auth flows (login → access protected route → refresh → logout).
3. **Load.** Write a k6 script with thresholds for a key endpoint. Run it; record p95 and error rate.
4. **Tune.** Deliberately introduce an N+1 (or remove an index); load-test to see the regression; fix it; re-test and quantify the improvement.
5. Add the test + load steps to your CI pipeline (Module 10).

---

## Solutions (sketches)

- **1.** Inject the repo (constructor or a setter); mock `findById`/`create`; assert thrown `AppError` status codes.
- **4.** Add an unindexed `find({tenantId,status}).sort({updatedAt:-1})` over seeded data; k6 shows p95 spike; add the compound index; p95 drops; capture both numbers in your notes.

---

## ✅ Checkpoint

- [ ] Your service layer has fast unit tests covering error paths.
- [ ] Integration tests run against real Mongo/Redis via Testcontainers in CI.
- [ ] You can write a k6 test with SLO thresholds and read the results.
- [ ] You can find a bottleneck, fix it, and quantify the improvement with before/after numbers.
- [ ] You can explain the test pyramid and why mostly-E2E is an anti-pattern.

Next → [Module 12 — Capstone Projects](phase-12-capstone.md)
