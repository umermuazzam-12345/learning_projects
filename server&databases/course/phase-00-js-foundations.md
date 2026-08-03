# Module 00 — JavaScript & Async Foundations

**Goal:** understand the runtime well enough that async behavior is never a mystery.
**Time:** ~2 weeks · **Prereq:** basic JS.

---

## Lesson 0.1 — The Event Loop

Node is single-threaded for *your* JS, but offloads I/O to the system (libuv). The event loop decides *when* your callbacks run. It runs in **phases**, looping forever:

```
   ┌───────────────────────────┐
┌─>│           timers          │  setTimeout, setInterval callbacks
│  ├───────────────────────────┤
│  │     pending callbacks     │  some system callbacks (e.g. TCP errors)
│  ├───────────────────────────┤
│  │       idle, prepare       │  internal
│  ├───────────────────────────┤
│  │           poll            │  retrieve I/O events; execute I/O callbacks
│  ├───────────────────────────┤
│  │           check           │  setImmediate callbacks
│  ├───────────────────────────┤
│  │      close callbacks      │  socket.on('close', ...)
└──┴───────────────────────────┘
```

**The crucial part — microtasks run *between* every phase and after each callback:**
- `process.nextTick()` queue drains first (highest priority).
- Then the Promise microtask queue (`.then`, `await` continuations).
- Only then does the loop move to the next macrotask.

### Predict the output

```js
console.log('1: sync start');

setTimeout(() => console.log('2: setTimeout'), 0);
setImmediate(() => console.log('3: setImmediate'));

Promise.resolve().then(() => console.log('4: promise'));
process.nextTick(() => console.log('5: nextTick'));

console.log('6: sync end');
```

**Output:**
```
1: sync start
6: sync end
5: nextTick      <- microtask, nextTick queue first
4: promise       <- microtask, promise queue second
2: setTimeout    <- timers phase (order vs setImmediate not guaranteed from main module)
3: setImmediate
```

Why: all synchronous code runs first. When the call stack empties, microtasks drain (`nextTick` before promises). Then the loop enters its phases.

> **Mental model:** "Sync code → drain all microtasks → one macrotask → drain all microtasks → next macrotask…"

### The blocking trap

```js
// BAD: blocks the event loop for ~2s. No other request can be served.
app.get('/hash', (req, res) => {
  let result = 0;
  for (let i = 0; i < 5e9; i++) result += i;   // CPU-bound, synchronous
  res.json({ result });
});
```
A single synchronous CPU loop freezes *every* concurrent client. Remember this for Module 01 (Worker Threads).

---

## Lesson 0.2 — Promises & async/await

`async/await` is syntax sugar over promises. These are equivalent:

```js
// Promise chain
function getUser(id) {
  return fetchUser(id)
    .then(user => fetchPosts(user.id))
    .then(posts => ({ posts }))
    .catch(err => { throw new Error('failed: ' + err.message); });
}

// async/await
async function getUser(id) {
  try {
    const user = await fetchUser(id);
    const posts = await fetchPosts(user.id);
    return { posts };
  } catch (err) {
    throw new Error('failed: ' + err.message);
  }
}
```

### Sequential vs parallel — a common performance bug

```js
// SLOW: 300ms — each await waits for the previous (they're independent!)
const a = await getA();   // 100ms
const b = await getB();   // 100ms
const c = await getC();   // 100ms

// FAST: ~100ms — kick them off together
const [a, b, c] = await Promise.all([getA(), getB(), getC()]);
```

### Choosing the right combinator

| Need | Use |
|------|-----|
| All must succeed; fail fast on first rejection | `Promise.all` |
| Want every result incl. failures | `Promise.allSettled` |
| First to settle (resolve OR reject) | `Promise.race` |
| First to *succeed*; ignore rejections unless all fail | `Promise.any` |

```js
const results = await Promise.allSettled([getA(), getB(), getC()]);
// [{status:'fulfilled', value:...}, {status:'rejected', reason:...}, ...]
const ok = results.filter(r => r.status === 'fulfilled').map(r => r.value);
```

### The unhandled rejection gotcha

```js
// If getB() rejects, getA() is still running but its result is lost,
// and the rejection may crash the process if unhandled.
async function risky() {
  const p = doSomething();  // forgot to await or catch
  // ...
}
process.on('unhandledRejection', (reason) => {
  console.error('Unhandled:', reason);
  // log, then in production: graceful shutdown
});
```

---

## Lesson 0.3 — Modules: CommonJS vs ESM

```js
// CommonJS (default in .js when no "type":"module") — synchronous, dynamic
const fs = require('fs');
module.exports = { foo };

// ESM (".mjs" or "type":"module" in package.json) — async, static, tree-shakeable
import fs from 'node:fs';
export const foo = () => {};
```

Key differences:
- ESM imports are **hoisted and static** — you can't conditionally `import` at top level (use dynamic `await import()`).
- `__dirname`/`__filename` don't exist in ESM — use `import.meta.url`.
- Prefer the `node:` prefix for built-ins (`node:fs`) — explicit and future-proof.

```js
// ESM equivalent of __dirname
import { fileURLToPath } from 'node:url';
import { dirname } from 'node:path';
const __dirname = dirname(fileURLToPath(import.meta.url));
```

---

## Lesson 0.4 — Memory & leaks

Node uses V8's garbage collector. An object is freed when nothing reachable references it. **Leaks happen when you keep references alive unintentionally.**

Common leak sources:

```js
// 1. Listeners never removed (grows forever on repeated calls)
function subscribe() {
  emitter.on('data', handler);   // add without remove
}

// 2. Module-level cache that never evicts
const cache = {};
function remember(key, bigObject) { cache[key] = bigObject; }  // unbounded

// 3. Closures capturing large objects
function makeHandler(hugeBuffer) {
  return () => console.log('done');   // hugeBuffer captured even if unused
}

// 4. Timers holding references
const data = loadHuge();
setInterval(() => use(data), 1000);   // data never collected while interval lives
```

Fixes: remove listeners (`emitter.off`), use bounded caches (LRU, or a `Map` with eviction), clear timers (`clearInterval`), and avoid capturing large objects in long-lived closures.

Inspect memory:
```bash
node --inspect app.js   # open chrome://inspect → take heap snapshots, compare over time
```

---

## Practice

1. **Event loop ordering.** Without running it, predict the output, then verify:
   ```js
   setTimeout(() => console.log('A'), 0);
   Promise.resolve().then(() => console.log('B')).then(() => console.log('C'));
   process.nextTick(() => console.log('D'));
   console.log('E');
   ```
2. **Parallelize.** You have `fetchProfile(id)`, `fetchOrders(id)`, `fetchPrefs(id)`, each ~120ms and independent. Write `getDashboard(id)` that returns all three in ~120ms total.
3. **Resilient fan-out.** Given 5 URLs, fetch all; return the successful bodies and a count of failures (don't let one failure kill the rest).
4. **Find the leak.** This grows unbounded under load — fix it:
   ```js
   const sessions = {};
   app.post('/login', (req, res) => {
     sessions[req.body.user] = { token: crypto.randomUUID(), data: bigUserObject };
     res.json({ ok: true });
   });
   ```

---

## Solutions

**1.** `E, D, B, C, A` — sync first, then nextTick, then promise chain (B then C as a microtask each), then the timer.

**2.**
```js
async function getDashboard(id) {
  const [profile, orders, prefs] = await Promise.all([
    fetchProfile(id), fetchOrders(id), fetchPrefs(id),
  ]);
  return { profile, orders, prefs };
}
```

**3.**
```js
async function fetchAll(urls) {
  const results = await Promise.allSettled(urls.map(u => fetch(u).then(r => r.text())));
  const bodies = results.filter(r => r.status === 'fulfilled').map(r => r.value);
  const failures = results.filter(r => r.status === 'rejected').length;
  return { bodies, failures };
}
```

**4.** The `sessions` object grows forever and pins `bigUserObject`. Use a store with expiry (Redis in Module 04) or a bounded LRU; store only the minimum (an id, not the whole user); and remove on logout/expiry.

---

## ✅ Checkpoint

You can move on when you can:
- [ ] Explain why a resolved promise's `.then` runs before a `setTimeout(fn, 0)`.
- [ ] Spot and fix a "sequential await that should be parallel" bug on sight.
- [ ] Name three concrete causes of a memory leak in a Node service.
- [ ] Convert a CommonJS module to ESM, including the `__dirname` shim.

Next → [Module 01 — Advanced Node.js](phase-01-advanced-node.md)
