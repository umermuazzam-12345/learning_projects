# Module 01 — Advanced Node.js

**Goal:** master streams, concurrency primitives, profiling, and production lifecycle.
**Time:** ~4 weeks · **Prereq:** Module 00.

---

## Lesson 1.1 — Streams & Backpressure

Streams process data **in chunks** instead of loading everything into memory. Four types:

| Type | Example |
|------|---------|
| Readable | `fs.createReadStream`, HTTP request |
| Writable | `fs.createWriteStream`, HTTP response |
| Duplex | TCP socket (read + write) |
| Transform | gzip, encryption (read in → transform → write out) |

### The problem streams solve

```js
// BAD: loads entire (maybe 2GB) file into RAM before sending
const data = await fs.promises.readFile('huge.log');
res.send(data);

// GOOD: streams chunks; constant memory regardless of file size
fs.createReadStream('huge.log').pipe(res);
```

### Backpressure

If a fast Readable feeds a slow Writable, chunks pile up in memory. `.pipe()` handles this automatically — it pauses the Readable when the Writable's buffer is full and resumes when drained. **This is the main reason to prefer `pipe`/`pipeline` over manual `.on('data')` writes.**

```js
const { pipeline } = require('node:stream/promises');
const fs = require('node:fs');
const zlib = require('node:zlib');

// Read → gzip → write, with backpressure + error handling handled for you
await pipeline(
  fs.createReadStream('input.log'),
  zlib.createGzip(),
  fs.createWriteStream('input.log.gz')
);
```

### Writing a Transform stream

```js
const { Transform } = require('node:stream');

const upperCase = new Transform({
  transform(chunk, encoding, callback) {
    callback(null, chunk.toString().toUpperCase());
  }
});

process.stdin.pipe(upperCase).pipe(process.stdout);
```

---

## Lesson 1.2 — CPU-bound work: Worker Threads

Recall Module 00: synchronous CPU work blocks the event loop. Offload it.

| Tool | Use for |
|------|---------|
| `cluster` | Scale I/O-bound app across CPU cores (multiple processes, shared port) |
| `child_process` | Run external programs / scripts |
| `worker_threads` | CPU-bound JS work in-process, shared memory possible |

```js
// worker.js
const { parentPort, workerData } = require('node:worker_threads');
function heavyHash(n) {
  let h = 0;
  for (let i = 0; i < n; i++) h = (h * 31 + i) % 1e9;   // CPU-bound
  return h;
}
parentPort.postMessage(heavyHash(workerData.n));
```

```js
// main.js — event loop stays free while the worker computes
const { Worker } = require('node:worker_threads');

function runHeavy(n) {
  return new Promise((resolve, reject) => {
    const w = new Worker('./worker.js', { workerData: { n } });
    w.on('message', resolve);
    w.on('error', reject);
    w.on('exit', code => { if (code !== 0) reject(new Error('worker exit ' + code)); });
  });
}

app.get('/compute', async (req, res) => {
  const result = await runHeavy(5e8);   // doesn't block other requests
  res.json({ result });
});
```

> In production, use a **worker pool** (e.g. `piscina`) instead of spawning a worker per request — thread creation is expensive.

### Scaling across cores with cluster (or just use PM2)

```js
const cluster = require('node:cluster');
const os = require('node:os');
if (cluster.isPrimary) {
  for (let i = 0; i < os.availableParallelism(); i++) cluster.fork();
} else {
  require('./server');   // each worker runs the server, OS load-balances the shared port
}
```
In practice, run `pm2 start server.js -i max` — it does clustering, restarts, and logs for you.

---

## Lesson 1.3 — Error handling strategy

Distinguish two error classes:

- **Operational errors** — expected runtime failures (bad input, DB down, 404). *Handle them.*
- **Programmer errors** — bugs (undefined is not a function). *Let them crash; fix the code.*

```js
// A typed operational error
class AppError extends Error {
  constructor(message, statusCode) {
    super(message);
    this.statusCode = statusCode;
    this.isOperational = true;
    Error.captureStackTrace(this, this.constructor);
  }
}

// Last-resort handlers — log and shut down cleanly on the unexpected
process.on('uncaughtException', (err) => {
  console.error('FATAL uncaughtException', err);
  process.exit(1);     // let the orchestrator restart a clean process
});
process.on('unhandledRejection', (reason) => {
  throw reason;        // convert to uncaughtException → above handler
});
```

---

## Lesson 1.4 — Graceful shutdown

When Kubernetes/PM2 sends `SIGTERM`, you must stop accepting new requests, finish in-flight ones, close DB connections, then exit. Otherwise you drop live requests on every deploy.

```js
const server = app.listen(3000);

async function shutdown(signal) {
  console.log(`${signal} received, shutting down...`);
  server.close(async () => {            // stop accepting new connections
    try {
      await mongoose.connection.close(); // close DB
      await redis.quit();
      console.log('clean shutdown');
      process.exit(0);
    } catch (e) {
      process.exit(1);
    }
  });
  // safety net: force-exit if draining hangs
  setTimeout(() => process.exit(1), 10_000).unref();
}

process.on('SIGTERM', () => shutdown('SIGTERM'));
process.on('SIGINT', () => shutdown('SIGINT'));
```

---

## Lesson 1.5 — Profiling & finding bottlenecks

First question for any slow endpoint: **is it I/O-bound or CPU-bound?**

```bash
# Quick CPU profile → loads into Chrome DevTools (Performance tab → Load profile)
node --prof app.js          # produces isolate-*.log
node --prof-process isolate-*.log > processed.txt

# Better: clinic.js gives flame graphs and diagnoses event-loop blocking
npx clinic doctor -- node app.js
npx clinic flame  -- node app.js
```

Built-in timing:
```js
const { performance } = require('node:perf_hooks');
const start = performance.now();
await doWork();
console.log(`took ${(performance.now() - start).toFixed(1)}ms`);
```

Rule of thumb: if a flame graph shows wide synchronous JS frames → CPU-bound (→ Worker Threads / optimize the algorithm). If the process is mostly idle but latency is high → I/O-bound (→ parallelize, add caching, fix N+1 queries).

---

## Practice

1. **Streaming CSV.** Write a script that reads a multi-GB CSV with `createReadStream`, counts rows where column 3 > 100, and never uses more than a few MB of memory. (Hint: `readline` or a CSV transform stream.)
2. **Offload.** Take the blocking `/hash` endpoint from Module 00 and move the computation to a Worker Thread so concurrent requests aren't blocked. Prove it by hitting `/hash` and `/ping` simultaneously.
3. **Graceful shutdown.** Add SIGTERM handling to an Express + Mongoose app that drains in-flight requests and closes the DB before exiting.
4. **Bottleneck hunt.** Given an endpoint that does `await getUser()` then `await getOrders()` then `await getRecommendations()` (all independent, 150ms each), profile it, identify the issue, and cut latency to ~150ms.

---

## Solutions (sketches)

**1.**
```js
const fs = require('node:fs');
const readline = require('node:readline');
const rl = readline.createInterface({ input: fs.createReadStream('big.csv') });
let count = 0;
for await (const line of rl) {
  const col3 = Number(line.split(',')[2]);
  if (col3 > 100) count++;
}
console.log(count);
```
Memory stays flat because lines are processed one at a time.

**2.** See Lesson 1.2 `runHeavy` + `worker.js`. Hitting `/ping` while `/compute` runs should return instantly — proving the loop is free.

**3.** See Lesson 1.4 verbatim.

**4.** The three awaits are sequential but independent → `Promise.all`. Profiling (clinic doctor) shows the process idle-waiting on I/O, confirming I/O-bound, not CPU.

---

## ✅ Checkpoint

- [ ] You can process a file larger than RAM using streams + `pipeline`.
- [ ] You can explain backpressure and why `pipe` handles it.
- [ ] You can move CPU work off the event loop with Worker Threads.
- [ ] Your app shuts down gracefully on SIGTERM.
- [ ] Given a slow endpoint, you can classify it as CPU- or I/O-bound from a profile.

Next → [Module 02 — Advanced Express & API Design](phase-02-express-api.md)
