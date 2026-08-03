# Module 06 — API Architecture, Messaging & Microservices

**Goal:** decouple with queues, understand microservices, and build resilient inter-service comms.
**Time:** ~4 weeks · **Prereq:** Modules 02–05.

---

## Lesson 6.1 — Monolith → microservices (and why not to rush)

- **Monolith**: one deployable. Simple, fast to build, easy transactions. The right start for almost everything.
- **Modular monolith**: one deployable, clear internal module boundaries. Get this right before splitting.
- **Microservices**: many deployables by domain. Independent scaling/deploys — but you pay with network failures, distributed transactions, observability complexity, and ops overhead.

> Advice: start monolith, extract a service only when a clear seam + scaling/team reason exists. "Distributed monolith" (microservices that must deploy together) is the worst of both worlds.

---

## Lesson 6.2 — Sync vs async communication

| | Synchronous (REST/gRPC) | Asynchronous (queue/event) |
|---|---|---|
| Caller waits? | Yes | No (fire-and-forget / eventual) |
| Coupling | Tighter (callee must be up) | Looser (broker buffers) |
| Use for | Need an answer now (read a user) | Background work, fan-out, decoupling |

- **gRPC**: fast binary RPC over HTTP/2 with protobuf contracts — great between internal services.
- **Message queue (RabbitMQ)**: work distribution; one consumer processes each message.
- **Event log (Kafka)**: durable, replayable event stream; many consumers read independently.

---

## Lesson 6.3 — Background jobs with BullMQ (Redis)

Move slow work (email, image processing, reports) out of the request path.

```js
// queue.js — producer
const { Queue } = require('bullmq');
const emailQueue = new Queue('email', { connection: { host: '127.0.0.1', port: 6379 } });

// In your request handler: return fast, do work later
await emailQueue.add('welcome', { userId: user.id }, {
  attempts: 5,                                   // retry on failure
  backoff: { type: 'exponential', delay: 1000 }, // 1s, 2s, 4s...
  removeOnComplete: 1000, removeOnFail: 5000,
});
res.status(202).json({ status: 'queued' });
```

```js
// worker.js — consumer (separate process / container)
const { Worker } = require('bullmq');
new Worker('email', async (job) => {
  if (job.name === 'welcome') await sendWelcomeEmail(job.data.userId);
}, { connection: { host: '127.0.0.1', port: 6379 }, concurrency: 5 });
```

**Dead-letter handling**: after `attempts` are exhausted, the job lands in the failed set — monitor it and/or move to a dedicated DLQ for inspection/replay. Jobs must be **idempotent** (a retry must not double-send).

---

## Lesson 6.4 — Resilience patterns

### Retry with exponential backoff + jitter
```js
async function withRetry(fn, { retries = 3, base = 200 } = {}) {
  for (let attempt = 0; ; attempt++) {
    try { return await fn(); }
    catch (err) {
      if (attempt >= retries) throw err;
      const delay = base * 2 ** attempt + Math.floor(Math.random() * 100); // jitter avoids thundering herd
      await new Promise(r => setTimeout(r, delay));
    }
  }
}
```

### Circuit breaker
Stop hammering a failing dependency. After N failures, "open" the circuit (fail fast for a cooldown), then "half-open" to test recovery. Use `opossum`:
```js
const CircuitBreaker = require('opossum');
const breaker = new CircuitBreaker(callPaymentApi, { timeout: 3000, errorThresholdPercentage: 50, resetTimeout: 10000 });
breaker.fallback(() => ({ status: 'queued_for_retry' }));
const result = await breaker.fire(order);
```

### Idempotency keys
For unsafe operations (payments), the client sends a unique `Idempotency-Key`. Store it; if you've seen it, return the previous result instead of re-executing.

### Outbox pattern (reliable "save + publish")
Writing to the DB and publishing an event are two systems → can fail between them. Instead, write the event to an `outbox` table **in the same DB transaction** as your business change; a separate poller/CDC publishes outbox rows to the broker. Guarantees the event is sent iff the data was committed.

### Saga (distributed transactions)
No 2-phase commit across services. Model a business transaction as a sequence of local transactions, each with a **compensating action** to undo it if a later step fails (e.g. order → reserve stock → charge card; if charge fails, release stock).

---

## Lesson 6.5 — Webhooks (produce & consume reliably)

**Consuming**: verify the signature, respond fast (202), process async.
```js
app.post('/webhooks/stripe', express.raw({ type: 'application/json' }), (req, res) => {
  const sig = req.headers['stripe-signature'];
  const expected = crypto.createHmac('sha256', SECRET).update(req.body).digest('hex');
  if (!crypto.timingSafeEqual(Buffer.from(sig), Buffer.from(expected))) return res.sendStatus(400);
  webhookQueue.add('process', { payload: req.body.toString() });  // ack fast, process later
  res.sendStatus(202);
});
```
**Producing**: sign payloads, retry with backoff on non-2xx, and make delivery idempotent (include an event id).

---

## Practice

1. **Extract a worker.** Take your Tasks/Auth app. When a user registers, enqueue a "welcome email" job (BullMQ) instead of sending inline. Build a separate worker process; add retries + backoff; make it idempotent.
2. **DLQ + replay.** Make the email job fail randomly; verify retries, then inspect failed jobs and replay one.
3. **Circuit breaker.** Wrap a flaky external API call with `opossum`; simulate failures and observe open/half-open/closed transitions and the fallback.
4. **Outbox (design + minimal impl).** Add an `outbox` collection/table written in the same transaction as an order; a poller publishes pending rows to BullMQ and marks them sent.
5. **Saga (design).** On paper, design place-order as a saga across order/inventory/payment services with compensations.

---

## Solutions (sketches)

**1.** Producer `emailQueue.add('welcome', { userId }, { attempts: 5, backoff:{type:'exponential',delay:1000} })`; worker checks "already sent?" flag (idempotency) before sending.

**2.** Throw in the worker ~50% of the time; watch attempts climb; use BullMQ's API/`bull-board` UI to view and retry failed jobs.

**3.** See Lesson 6.4; force `callPaymentApi` to reject; after the threshold the breaker opens and `fire` returns the fallback immediately.

**4.** Order write + `outbox.insert({ type:'OrderPlaced', payload, status:'pending' })` in one transaction; poller: `find({status:'pending'})` → publish → `update status:'sent'`.

---

## ✅ Checkpoint

- [ ] You can decide sync vs async for an interaction and justify it.
- [ ] Slow work runs in a background worker with retries, backoff, and idempotency.
- [ ] You can implement retry-with-jitter and a circuit breaker.
- [ ] You can explain outbox and saga and when each is needed.
- [ ] You consume webhooks securely (verify signature, ack fast, process async).

Next → [Module 07 — System Design](phase-07-system-design.md)
