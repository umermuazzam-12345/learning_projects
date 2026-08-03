# Chapter 3: Node.js & Express.js Interview Preparation

> For developers with 2+ years of experience. Covers core concepts, advanced patterns, security, performance, and real-world coding challenges.

---

## Table of Contents

1. [Node.js Core Concepts](#1-nodejs-core-concepts)
2. [Express.js](#2-expressjs)
3. [API Design](#3-api-design)
4. [Authentication & Authorization](#4-authentication--authorization)
5. [Security](#5-security)
6. [Performance](#6-performance)
7. [Real-time Communication](#7-real-time-communication)
8. [Common Interview Questions (30+)](#8-common-interview-questions)
9. [Coding Challenges](#9-coding-challenges)

---

## 1. Node.js Core Concepts

### 1.1 Event-Driven Architecture

Node.js is built on an event-driven, non-blocking architecture. At its heart is the **EventEmitter** class, which allows objects to emit named events and register listener functions.

```javascript
const EventEmitter = require('events');

class OrderService extends EventEmitter {
  placeOrder(order) {
    // Business logic
    console.log(`Order ${order.id} placed`);

    // Emit events for other parts of the system to react
    this.emit('orderPlaced', order);
  }
}

const orderService = new OrderService();

// Listener: send confirmation email
orderService.on('orderPlaced', (order) => {
  console.log(`Sending confirmation email for order ${order.id}`);
});

// Listener: update inventory
orderService.on('orderPlaced', (order) => {
  console.log(`Updating inventory for order ${order.id}`);
});

// Listener that fires only once
orderService.once('orderPlaced', (order) => {
  console.log(`First order bonus applied for ${order.id}`);
});

orderService.placeOrder({ id: 'ORD-001', item: 'Laptop' });
```

**Key points for interviews:**
- Events decouple producers from consumers (loose coupling).
- `on()` registers a persistent listener; `once()` registers a one-time listener.
- `removeListener()` / `off()` removes a specific listener.
- By default, Node warns if more than 10 listeners are attached to a single event (`emitter.setMaxListeners(n)` to adjust).
- Listeners execute synchronously in the order they were registered.
- Error events are special: if an `'error'` event is emitted with no listener, Node throws an uncaught exception.

```javascript
// Always handle error events
orderService.on('error', (err) => {
  console.error('Order service error:', err.message);
});
```

---

### 1.2 Non-Blocking I/O

Node.js uses **libuv** to delegate I/O operations (file system, network, DNS) to the operating system or a thread pool, keeping the main thread free.

```javascript
const fs = require('fs');

// BLOCKING (synchronous) - avoid in servers
const data = fs.readFileSync('/path/to/file.txt', 'utf8');
console.log(data);

// NON-BLOCKING (asynchronous) - preferred
fs.readFile('/path/to/file.txt', 'utf8', (err, data) => {
  if (err) throw err;
  console.log(data);
});
console.log('This runs BEFORE file read completes');

// NON-BLOCKING with promises
const fsPromises = require('fs').promises;

async function readFileAsync() {
  try {
    const data = await fsPromises.readFile('/path/to/file.txt', 'utf8');
    console.log(data);
  } catch (err) {
    console.error('Read failed:', err.message);
  }
}
```

**Why it matters:** A single blocking call in a server route blocks ALL incoming requests. Non-blocking I/O allows Node to handle thousands of concurrent connections on a single thread.

---

### 1.3 The Event Loop (Phases)

The event loop is what allows Node.js to perform non-blocking I/O despite JavaScript being single-threaded. It offloads operations to the system kernel or libuv thread pool whenever possible.

```
   ┌───────────────────────────┐
┌─>│         timers             │  setTimeout, setInterval callbacks
│  └─────────────┬─────────────┘
│  ┌─────────────┴─────────────┐
│  │     pending callbacks      │  I/O callbacks deferred to next loop
│  └─────────────┬─────────────┘
│  ┌─────────────┴─────────────┐
│  │       idle, prepare        │  internal use only
│  └─────────────┬─────────────┘
│  ┌─────────────┴─────────────┐
│  │          poll              │  retrieve new I/O events; execute I/O callbacks
│  └─────────────┬─────────────┘
│  ┌─────────────┴─────────────┐
│  │          check             │  setImmediate callbacks
│  └─────────────┬─────────────┘
│  ┌─────────────┴─────────────┐
│  │     close callbacks        │  e.g., socket.on('close', ...)
│  └─────────────┬─────────────┘
│                 │
└─────────────────┘
```

**Phase Details:**

| Phase | What Happens |
|-------|-------------|
| **Timers** | Executes callbacks scheduled by `setTimeout()` and `setInterval()`. The threshold is a *minimum* delay, not guaranteed exact. |
| **Pending Callbacks** | Executes I/O callbacks deferred from the previous iteration (e.g., TCP errors). |
| **Idle, Prepare** | Internal housekeeping (not user-facing). |
| **Poll** | Retrieves new I/O events. Executes I/O-related callbacks (almost all except close, timers, and `setImmediate`). Node may block here if there is nothing else to do. |
| **Check** | `setImmediate()` callbacks execute here. |
| **Close Callbacks** | Close event callbacks like `socket.on('close', ...)`. |

**Critical interview example:**

```javascript
setTimeout(() => console.log('timeout'), 0);
setImmediate(() => console.log('immediate'));

// Output order is NON-DETERMINISTIC in the main module
// because setTimeout(fn, 0) is actually setTimeout(fn, 1) internally,
// and whether 1ms has passed depends on system performance.

// BUT inside an I/O callback, setImmediate ALWAYS fires first:
const fs = require('fs');
fs.readFile(__filename, () => {
  setTimeout(() => console.log('timeout'), 0);
  setImmediate(() => console.log('immediate'));
});
// Output: immediate, timeout (always, because we are in the poll phase
// and check phase comes right after poll)
```

---

### 1.4 process.nextTick vs setImmediate

This is one of the most commonly asked Node.js interview questions.

```javascript
// process.nextTick - executes BEFORE the event loop continues to the next phase
// It is processed after the current operation completes, regardless of the current phase.
// It is NOT part of the event loop; it is a microtask.

// setImmediate - executes in the CHECK phase of the event loop

console.log('start');

process.nextTick(() => {
  console.log('nextTick 1');
});

setImmediate(() => {
  console.log('setImmediate 1');
});

Promise.resolve().then(() => {
  console.log('promise 1');
});

console.log('end');

// Output:
// start
// end
// nextTick 1
// promise 1
// setImmediate 1
```

**Execution priority (highest to lowest):**

1. Synchronous code (call stack)
2. `process.nextTick()` (microtask queue)
3. `Promise` callbacks / `queueMicrotask()` (microtask queue, after nextTick)
4. `setTimeout` / `setInterval` (timers phase)
5. I/O callbacks (poll phase)
6. `setImmediate` (check phase)
7. Close callbacks

**Warning about process.nextTick:**

```javascript
// This will STARVE the event loop - I/O will never be processed
function infiniteNextTick() {
  process.nextTick(infiniteNextTick);
}
infiniteNextTick(); // BAD: blocks everything
```

**When to use which:**
- `process.nextTick()`: When you need something to happen immediately after the current operation, before any I/O. Useful for ensuring consistency (e.g., emitting events after constructor returns).
- `setImmediate()`: When you want to yield to the event loop and let I/O be processed first. Safer for recursive calls.

---

### 1.5 Streams

Streams are collections of data that might not be available all at once. They allow you to process data piece by piece, which is memory-efficient for large datasets.

**Four types of streams:**

| Type | Description | Example |
|------|-------------|---------|
| **Readable** | Source of data | `fs.createReadStream()`, `http.IncomingMessage` |
| **Writable** | Destination for data | `fs.createWriteStream()`, `http.ServerResponse` |
| **Duplex** | Both readable and writable | TCP socket, `net.Socket` |
| **Transform** | Duplex stream that can modify data | `zlib.createGzip()`, `crypto.createCipher()` |

**Readable Stream:**

```javascript
const fs = require('fs');

// Reading a large file efficiently with streams
const readStream = fs.createReadStream('large-file.txt', {
  encoding: 'utf8',
  highWaterMark: 64 * 1024  // 64KB chunks (default is 64KB for files)
});

readStream.on('data', (chunk) => {
  console.log(`Received ${chunk.length} bytes`);
});

readStream.on('end', () => {
  console.log('Finished reading');
});

readStream.on('error', (err) => {
  console.error('Read error:', err.message);
});
```

**Writable Stream:**

```javascript
const fs = require('fs');

const writeStream = fs.createWriteStream('output.txt');

writeStream.write('Hello ');
writeStream.write('World\n');
writeStream.end('Done!'); // Final write + close

writeStream.on('finish', () => {
  console.log('All data written');
});

// Handle backpressure
const ok = writeStream.write('some data');
if (!ok) {
  // Buffer is full, wait for drain
  writeStream.once('drain', () => {
    console.log('Buffer drained, safe to write more');
  });
}
```

**Piping (connecting streams):**

```javascript
const fs = require('fs');
const zlib = require('zlib');

// Compress a file: readable -> transform -> writable
fs.createReadStream('input.txt')
  .pipe(zlib.createGzip())
  .pipe(fs.createWriteStream('input.txt.gz'))
  .on('finish', () => console.log('File compressed'));

// Pipeline (preferred - handles errors and cleanup automatically)
const { pipeline } = require('stream');

pipeline(
  fs.createReadStream('input.txt'),
  zlib.createGzip(),
  fs.createWriteStream('input.txt.gz'),
  (err) => {
    if (err) {
      console.error('Pipeline failed:', err);
    } else {
      console.log('Pipeline succeeded');
    }
  }
);

// Async pipeline with promises
const { pipeline: pipelinePromise } = require('stream/promises');

async function compressFile() {
  await pipelinePromise(
    fs.createReadStream('input.txt'),
    zlib.createGzip(),
    fs.createWriteStream('input.txt.gz')
  );
  console.log('Done');
}
```

**Custom Transform Stream:**

```javascript
const { Transform } = require('stream');

class UpperCaseTransform extends Transform {
  _transform(chunk, encoding, callback) {
    // Push the transformed data to the readable side
    this.push(chunk.toString().toUpperCase());
    callback(); // Signal that processing is complete
  }

  _flush(callback) {
    // Called when there is no more data to consume
    this.push('\n--- END OF STREAM ---\n');
    callback();
  }
}

const upperCase = new UpperCaseTransform();

process.stdin
  .pipe(upperCase)
  .pipe(process.stdout);

// Or with a file
const fs = require('fs');
fs.createReadStream('input.txt')
  .pipe(new UpperCaseTransform())
  .pipe(fs.createWriteStream('output.txt'));
```

**Practical example - CSV line parser:**

```javascript
const { Transform } = require('stream');

class CSVParser extends Transform {
  constructor(options) {
    super({ ...options, objectMode: true }); // Output objects, not buffers
    this.headers = null;
    this.remainder = '';
  }

  _transform(chunk, encoding, callback) {
    const data = this.remainder + chunk.toString();
    const lines = data.split('\n');
    this.remainder = lines.pop(); // Save incomplete line

    for (const line of lines) {
      if (!line.trim()) continue;
      const values = line.split(',').map(v => v.trim());

      if (!this.headers) {
        this.headers = values;
      } else {
        const obj = {};
        this.headers.forEach((header, i) => {
          obj[header] = values[i];
        });
        this.push(obj);
      }
    }
    callback();
  }

  _flush(callback) {
    if (this.remainder.trim()) {
      const values = this.remainder.split(',').map(v => v.trim());
      const obj = {};
      this.headers.forEach((header, i) => {
        obj[header] = values[i];
      });
      this.push(obj);
    }
    callback();
  }
}
```

---

### 1.6 Buffer

Buffers represent fixed-length sequences of bytes. They are used to handle binary data in Node.js (e.g., reading files, network protocols, image processing).

```javascript
// Creating Buffers
const buf1 = Buffer.alloc(10);           // 10 zero-filled bytes
const buf2 = Buffer.alloc(10, 0xFF);     // 10 bytes filled with 0xFF
const buf3 = Buffer.from('Hello');        // From a string (UTF-8 by default)
const buf4 = Buffer.from([72, 101, 108]); // From an array of bytes
const buf5 = Buffer.from('48656c6c6f', 'hex'); // From hex string

// Reading from Buffers
console.log(buf3.toString());        // 'Hello'
console.log(buf3.toString('hex'));    // '48656c6c6f'
console.log(buf3.toString('base64')); // 'SGVsbG8='
console.log(buf3[0]);                // 72 (ASCII for 'H')
console.log(buf3.length);            // 5

// Writing to Buffers
const buf = Buffer.alloc(256);
const len = buf.write('Hello World');
console.log(`${len} bytes written`);

// Comparing Buffers
const a = Buffer.from('ABC');
const b = Buffer.from('ABC');
console.log(a.equals(b)); // true
console.log(Buffer.compare(a, b)); // 0 (equal)

// Concatenating Buffers
const combined = Buffer.concat([Buffer.from('Hello '), Buffer.from('World')]);
console.log(combined.toString()); // 'Hello World'

// Slicing (shares memory with original!)
const original = Buffer.from('Hello World');
const slice = original.slice(0, 5);
console.log(slice.toString()); // 'Hello'
slice[0] = 74; // Modifying slice modifies original
console.log(original.toString()); // 'Jello World'

// Use subarray instead (same behavior but clearer intent)
// For a copy, use Buffer.from(original.subarray(0, 5))
```

**Security note:** `Buffer.allocUnsafe(size)` is faster but contains old memory data. Never use it for buffers that will be sent to users without filling them first.

---

### 1.7 Cluster Module and Child Processes

**Cluster Module:**

Node.js runs on a single thread. The cluster module allows you to fork multiple worker processes that share the same server port.

```javascript
const cluster = require('cluster');
const http = require('http');
const numCPUs = require('os').cpus().length;

if (cluster.isPrimary) { // cluster.isMaster is deprecated
  console.log(`Primary process ${process.pid} is running`);

  // Fork workers
  for (let i = 0; i < numCPUs; i++) {
    cluster.fork();
  }

  cluster.on('exit', (worker, code, signal) => {
    console.log(`Worker ${worker.process.pid} died (${signal || code})`);
    console.log('Forking a new worker...');
    cluster.fork(); // Restart dead workers
  });

  // Communicate with workers
  for (const id in cluster.workers) {
    cluster.workers[id].send({ type: 'config', data: { port: 3000 } });
  }
} else {
  // Workers share the TCP connection
  http.createServer((req, res) => {
    res.writeHead(200);
    res.end(`Handled by worker ${process.pid}\n`);
  }).listen(8000);

  process.on('message', (msg) => {
    console.log(`Worker ${process.pid} received:`, msg);
  });

  console.log(`Worker ${process.pid} started`);
}
```

**Child Processes:**

```javascript
const { exec, execFile, spawn, fork } = require('child_process');

// exec - runs a command in a shell, buffers output (small output)
exec('ls -la', (err, stdout, stderr) => {
  if (err) {
    console.error('Error:', err.message);
    return;
  }
  console.log(stdout);
});

// spawn - runs a command, streams output (large output)
const child = spawn('ls', ['-la']);
child.stdout.on('data', (data) => {
  console.log(`stdout: ${data}`);
});
child.stderr.on('data', (data) => {
  console.error(`stderr: ${data}`);
});
child.on('close', (code) => {
  console.log(`Process exited with code ${code}`);
});

// fork - special case of spawn for Node.js scripts with IPC channel
const worker = fork('./worker.js');
worker.send({ task: 'processData', payload: [1, 2, 3] });
worker.on('message', (result) => {
  console.log('Result from worker:', result);
});

// execFile - like exec but does not spawn a shell (safer)
execFile('node', ['--version'], (err, stdout) => {
  console.log('Node version:', stdout.trim());
});
```

| Method | Shell | Buffered | IPC | Use Case |
|--------|-------|----------|-----|----------|
| `exec` | Yes | Yes | No | Short commands with small output |
| `execFile` | No | Yes | No | Running executables safely |
| `spawn` | No | No (stream) | No | Long-running processes, large output |
| `fork` | No | No (stream) | Yes | Running Node.js scripts with messaging |

---

### 1.8 Worker Threads

Worker threads allow running JavaScript in parallel threads, sharing memory via `SharedArrayBuffer`. Unlike cluster/child_process, they run within the same process.

```javascript
// main.js
const { Worker, isMainThread, parentPort, workerData } = require('worker_threads');

if (isMainThread) {
  // Main thread
  function runWorker(data) {
    return new Promise((resolve, reject) => {
      const worker = new Worker(__filename, { workerData: data });
      worker.on('message', resolve);
      worker.on('error', reject);
      worker.on('exit', (code) => {
        if (code !== 0) reject(new Error(`Worker stopped with exit code ${code}`));
      });
    });
  }

  async function main() {
    const results = await Promise.all([
      runWorker({ start: 0, end: 25000000 }),
      runWorker({ start: 25000000, end: 50000000 }),
      runWorker({ start: 50000000, end: 75000000 }),
      runWorker({ start: 75000000, end: 100000000 }),
    ]);
    const total = results.reduce((sum, val) => sum + val, 0);
    console.log('Total sum:', total);
  }

  main();
} else {
  // Worker thread
  const { start, end } = workerData;
  let sum = 0;
  for (let i = start; i < end; i++) {
    sum += i;
  }
  parentPort.postMessage(sum);
}
```

**SharedArrayBuffer example:**

```javascript
const { Worker, isMainThread } = require('worker_threads');

if (isMainThread) {
  const sharedBuffer = new SharedArrayBuffer(4); // 4 bytes
  const sharedArray = new Int32Array(sharedBuffer);
  sharedArray[0] = 0;

  const worker = new Worker(__filename, {
    workerData: { sharedBuffer }
  });

  worker.on('exit', () => {
    console.log('Value after worker:', sharedArray[0]); // 1000
  });
} else {
  const { workerData } = require('worker_threads');
  const sharedArray = new Int32Array(workerData.sharedBuffer);

  for (let i = 0; i < 1000; i++) {
    Atomics.add(sharedArray, 0, 1); // Thread-safe increment
  }
}
```

**When to use Worker Threads vs Cluster:**
- **Worker Threads:** CPU-intensive tasks (image processing, crypto, parsing). Shared memory. Same process.
- **Cluster:** Scaling an HTTP server across CPU cores. Separate processes. No shared memory.

---

### 1.9 Module System (require Resolution Algorithm)

When you call `require('X')`, Node follows a specific resolution algorithm:

```
require('X') from module at path Y

1. If X is a core module (e.g., 'fs', 'path', 'http'):
   -> Return the core module. STOP.

2. If X begins with './' or '/' or '../':
   a. LOAD_AS_FILE(Y + X)
      - Try X, X.js, X.json, X.node (in that order)
   b. LOAD_AS_DIRECTORY(Y + X)
      - Look for X/package.json with "main" field
      - Try X/index.js, X/index.json, X/index.node

3. Otherwise (bare specifier like 'express'):
   LOAD_NODE_MODULES(X, dirname(Y))
   - Walk up directory tree looking for node_modules/X:
     ./node_modules/X
     ../node_modules/X
     ../../node_modules/X
     ... up to root
```

```javascript
// CommonJS (CJS)
const fs = require('fs');               // Core module
const myModule = require('./myModule'); // Local file
const express = require('express');     // node_modules

module.exports = { myFunction };        // Named export
module.exports = myFunction;            // Default export
exports.myFunction = myFunction;        // Named (shorthand)
// NOTE: exports = something DOES NOT WORK (breaks the reference)

// ES Modules (ESM)
import fs from 'fs';
import { readFile } from 'fs/promises';
import myModule from './myModule.js'; // Extension required in ESM
import express from 'express';

export const myFunction = () => {};   // Named export
export default myFunction;            // Default export
```

**CJS vs ESM Key Differences:**

| Feature | CommonJS | ES Modules |
|---------|----------|------------|
| Syntax | `require()` / `module.exports` | `import` / `export` |
| Loading | Synchronous | Asynchronous |
| Evaluation | Eager (whole file) | Static analysis possible |
| `this` at top level | `exports` object | `undefined` |
| File extension | `.js` (default) or `.cjs` | `.mjs` or `.js` with `"type": "module"` in package.json |
| Dynamic import | `require(variable)` | `await import(variable)` |
| Caching | Yes (`require.cache`) | Yes (per URL) |

**Module caching:**

```javascript
// Modules are cached after first load
const mod1 = require('./counter'); // Executes module code
const mod2 = require('./counter'); // Returns cached version
console.log(mod1 === mod2); // true

// Clear cache (useful in testing)
delete require.cache[require.resolve('./counter')];
```

---

### 1.10 Error Handling Patterns

```javascript
// 1. Try-Catch (synchronous code)
try {
  JSON.parse('invalid json');
} catch (err) {
  console.error('Parse error:', err.message);
}

// 2. Error-First Callbacks (traditional Node pattern)
const fs = require('fs');
fs.readFile('file.txt', (err, data) => {
  if (err) {
    console.error('Read failed:', err.message);
    return; // Always return after handling error
  }
  console.log(data.toString());
});

// 3. Promises
fetchUser(id)
  .then(user => fetchOrders(user.id))
  .then(orders => console.log(orders))
  .catch(err => console.error('Failed:', err.message));

// 4. Async/Await
async function getOrders(userId) {
  try {
    const user = await fetchUser(userId);
    const orders = await fetchOrders(user.id);
    return orders;
  } catch (err) {
    console.error('Failed:', err.message);
    throw err; // Re-throw if caller needs to know
  }
}

// 5. EventEmitter errors
const emitter = new EventEmitter();
emitter.on('error', (err) => {
  console.error('Emitter error:', err.message);
});

// 6. Custom Error Classes
class AppError extends Error {
  constructor(message, statusCode, isOperational = true) {
    super(message);
    this.name = this.constructor.name;
    this.statusCode = statusCode;
    this.isOperational = isOperational; // vs programmer errors
    Error.captureStackTrace(this, this.constructor);
  }
}

class NotFoundError extends AppError {
  constructor(resource = 'Resource') {
    super(`${resource} not found`, 404);
  }
}

class ValidationError extends AppError {
  constructor(message) {
    super(message, 400);
  }
}

// 7. Global unhandled rejection / uncaught exception handlers
process.on('unhandledRejection', (reason, promise) => {
  console.error('Unhandled Rejection:', reason);
  // Log the error, then gracefully shut down
  // In production, you should exit and let PM2/container restart
});

process.on('uncaughtException', (err) => {
  console.error('Uncaught Exception:', err);
  // MUST exit after uncaughtException - process state is unreliable
  process.exit(1);
});

// 8. Graceful shutdown
function gracefulShutdown(server) {
  process.on('SIGTERM', () => {
    console.log('SIGTERM received. Shutting down gracefully...');
    server.close(() => {
      // Close database connections
      // Flush logs
      console.log('Process terminated');
      process.exit(0);
    });

    // Force shutdown after timeout
    setTimeout(() => {
      console.error('Forced shutdown');
      process.exit(1);
    }, 10000);
  });
}
```

---

## 2. Express.js

### 2.1 Middleware Types

Middleware functions have access to the request object, response object, and the `next` function. They can execute code, modify req/res, end the request-response cycle, or call next().

```javascript
const express = require('express');
const app = express();

// ──────────────────────────────────────────
// 1. APPLICATION-LEVEL MIDDLEWARE
// ──────────────────────────────────────────

// Runs for ALL requests
app.use((req, res, next) => {
  req.requestTime = Date.now();
  console.log(`${req.method} ${req.url} at ${new Date().toISOString()}`);
  next();
});

// Runs only for specific path
app.use('/api', (req, res, next) => {
  console.log('API request received');
  next();
});

// ──────────────────────────────────────────
// 2. ROUTER-LEVEL MIDDLEWARE
// ──────────────────────────────────────────

const router = express.Router();

// Middleware specific to this router
router.use((req, res, next) => {
  console.log('User router middleware');
  next();
});

router.get('/', (req, res) => {
  res.json({ users: [] });
});

router.get('/:id', (req, res) => {
  res.json({ id: req.params.id });
});

app.use('/users', router);

// ──────────────────────────────────────────
// 3. ERROR-HANDLING MIDDLEWARE
// Must have exactly 4 parameters: (err, req, res, next)
// ──────────────────────────────────────────

app.use((err, req, res, next) => {
  console.error(err.stack);
  const statusCode = err.statusCode || 500;
  res.status(statusCode).json({
    status: 'error',
    message: err.isOperational ? err.message : 'Internal Server Error',
    ...(process.env.NODE_ENV === 'development' && { stack: err.stack })
  });
});

// ──────────────────────────────────────────
// 4. BUILT-IN MIDDLEWARE
// ──────────────────────────────────────────

app.use(express.json());                          // Parse JSON bodies
app.use(express.urlencoded({ extended: true }));   // Parse URL-encoded bodies
app.use(express.static('public'));                 // Serve static files

// ──────────────────────────────────────────
// 5. THIRD-PARTY MIDDLEWARE
// ──────────────────────────────────────────

const cors = require('cors');
const helmet = require('helmet');
const morgan = require('morgan');
const compression = require('compression');

app.use(cors());
app.use(helmet());
app.use(morgan('combined'));
app.use(compression());
```

---

### 2.2 Middleware Execution Order and next()

Middleware executes in the order it is defined. The `next()` function passes control to the next middleware.

```javascript
const express = require('express');
const app = express();

// Middleware 1
app.use((req, res, next) => {
  console.log('Middleware 1 - START');
  next(); // Pass to next middleware
  console.log('Middleware 1 - END (after response)');
});

// Middleware 2
app.use((req, res, next) => {
  console.log('Middleware 2 - START');
  next();
  console.log('Middleware 2 - END');
});

// Route handler
app.get('/', (req, res) => {
  console.log('Route handler');
  res.send('Hello');
});

// GET / produces:
// Middleware 1 - START
// Middleware 2 - START
// Route handler
// Middleware 2 - END
// Middleware 1 - END

// ──────────────────────────────────────────
// next('route') - skip remaining handlers in current route
// ──────────────────────────────────────────

app.get('/user/:id',
  (req, res, next) => {
    if (req.params.id === '0') {
      next('route'); // Skip to next app.get('/user/:id', ...)
    } else {
      next(); // Continue to next handler in this route
    }
  },
  (req, res) => {
    res.send('Regular user'); // Skipped if id === '0'
  }
);

app.get('/user/:id', (req, res) => {
  res.send('Special user with id 0');
});

// ──────────────────────────────────────────
// next(err) - skip to error handling middleware
// ──────────────────────────────────────────

app.get('/protected', (req, res, next) => {
  if (!req.headers.authorization) {
    const err = new Error('No token provided');
    err.statusCode = 401;
    return next(err); // Jumps directly to error handler
  }
  next();
});

// Async error handling (Express 5 auto-catches rejected promises,
// but for Express 4 you need explicit catching)
app.get('/data', async (req, res, next) => {
  try {
    const data = await fetchData();
    res.json(data);
  } catch (err) {
    next(err); // Forward to error handler
  }
});

// Or use a wrapper for Express 4
const asyncHandler = (fn) => (req, res, next) => {
  Promise.resolve(fn(req, res, next)).catch(next);
};

app.get('/data', asyncHandler(async (req, res) => {
  const data = await fetchData(); // Errors auto-forwarded to error handler
  res.json(data);
}));
```

---

### 2.3 Request/Response Lifecycle

```
Client sends HTTP request
         │
         ▼
┌─────────────────────┐
│  Express receives    │
│  the request         │
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Middleware stack     │  app.use() / router.use()
│  (top to bottom)     │  Each calls next() to continue
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Route matching      │  Method + Path matching
│                      │  First match wins
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Route handler(s)    │  May call next() or send response
│                      │
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Error middleware     │  If next(err) was called
│  (4 params)          │
└─────────┬───────────┘
          │
          ▼
    Response sent to client
```

**Key request properties:**

```javascript
app.post('/api/users/:id', (req, res) => {
  req.params.id;          // Route parameters (:id)
  req.query.sort;         // Query string (?sort=name)
  req.body;               // Parsed request body (needs middleware)
  req.headers;            // Request headers
  req.cookies;            // Cookies (needs cookie-parser)
  req.ip;                 // Client IP address
  req.method;             // HTTP method
  req.path;               // URL path
  req.originalUrl;        // Original URL (before rewrites)
  req.hostname;           // Hostname from Host header
  req.protocol;           // 'http' or 'https'
  req.secure;             // true if HTTPS
  req.get('Content-Type'); // Get a specific header
});
```

**Key response methods:**

```javascript
app.get('/example', (req, res) => {
  // Sending responses
  res.send('HTML string');           // Send string (HTML)
  res.json({ key: 'value' });       // Send JSON
  res.status(201).json({ id: 1 });  // Set status + JSON
  res.sendStatus(204);              // Send status code only
  res.sendFile('/path/to/file');    // Send a file

  // Headers
  res.set('X-Custom', 'value');     // Set a header
  res.type('json');                 // Set Content-Type

  // Redirects
  res.redirect('/other');           // 302 redirect
  res.redirect(301, '/new-url');    // 301 permanent redirect

  // Cookies
  res.cookie('name', 'value', { httpOnly: true, maxAge: 3600000 });
  res.clearCookie('name');

  // Download
  res.download('/path/to/file.pdf', 'report.pdf');
});
```

---

### 2.4 Router and Route Parameters

```javascript
const express = require('express');
const router = express.Router();

// Basic CRUD routes
router.get('/', listUsers);          // GET    /users
router.post('/', createUser);        // POST   /users
router.get('/:id', getUser);         // GET    /users/123
router.put('/:id', updateUser);      // PUT    /users/123
router.patch('/:id', patchUser);     // PATCH  /users/123
router.delete('/:id', deleteUser);   // DELETE /users/123

// Route chaining
router.route('/:id')
  .get(getUser)
  .put(updateUser)
  .delete(deleteUser);

// Parameter middleware - runs for any route with :id
router.param('id', (req, res, next, id) => {
  // Validate and fetch the user
  if (!/^\d+$/.test(id)) {
    return res.status(400).json({ error: 'Invalid ID format' });
  }
  // Attach user to request for downstream handlers
  User.findById(id)
    .then(user => {
      if (!user) return res.status(404).json({ error: 'User not found' });
      req.user = user;
      next();
    })
    .catch(next);
});

// Pattern matching in routes
router.get('/users/:userId/orders/:orderId', (req, res) => {
  // req.params = { userId: '123', orderId: '456' }
  res.json(req.params);
});

// Regex constraints
router.get('/users/:id(\\d+)', (req, res) => {
  // Only matches numeric IDs
  res.json({ id: req.params.id });
});

// Optional parameters
router.get('/posts/:year/:month?', (req, res) => {
  // /posts/2024 -> { year: '2024', month: undefined }
  // /posts/2024/03 -> { year: '2024', month: '03' }
  res.json(req.params);
});

// Mount router
const app = express();
app.use('/api/v1/users', router);
```

---

### 2.5 Error Handling Middleware

```javascript
const express = require('express');
const app = express();

// Custom error class
class AppError extends Error {
  constructor(message, statusCode) {
    super(message);
    this.statusCode = statusCode;
    this.isOperational = true;
    Error.captureStackTrace(this, this.constructor);
  }
}

// Async wrapper
const asyncHandler = (fn) => (req, res, next) => {
  Promise.resolve(fn(req, res, next)).catch(next);
};

// Routes that may throw
app.get('/users/:id', asyncHandler(async (req, res) => {
  const user = await User.findById(req.params.id);
  if (!user) {
    throw new AppError('User not found', 404);
  }
  res.json(user);
}));

// 404 handler (MUST be after all routes)
app.use((req, res, next) => {
  next(new AppError(`Cannot find ${req.originalUrl}`, 404));
});

// Global error handler (MUST have 4 parameters and be last)
app.use((err, req, res, next) => {
  err.statusCode = err.statusCode || 500;

  // Log the error
  if (err.statusCode >= 500) {
    console.error('Server Error:', {
      message: err.message,
      stack: err.stack,
      url: req.originalUrl,
      method: req.method,
      body: req.body,
    });
  }

  // Handle specific error types
  if (err.name === 'ValidationError') {
    err.statusCode = 400;
    err.message = Object.values(err.errors).map(e => e.message).join(', ');
  }

  if (err.name === 'CastError') {
    err.statusCode = 400;
    err.message = `Invalid ${err.path}: ${err.value}`;
  }

  if (err.code === 11000) { // MongoDB duplicate key
    err.statusCode = 409;
    const field = Object.keys(err.keyValue)[0];
    err.message = `Duplicate value for ${field}`;
  }

  if (err.name === 'JsonWebTokenError') {
    err.statusCode = 401;
    err.message = 'Invalid token';
  }

  if (err.name === 'TokenExpiredError') {
    err.statusCode = 401;
    err.message = 'Token expired';
  }

  // Send response
  res.status(err.statusCode).json({
    status: err.statusCode < 500 ? 'fail' : 'error',
    message: err.isOperational ? err.message : 'Something went wrong',
    ...(process.env.NODE_ENV === 'development' && {
      error: err,
      stack: err.stack
    })
  });
});
```

---

### 2.6 Template Engines

```javascript
const express = require('express');
const app = express();

// EJS setup
app.set('view engine', 'ejs');
app.set('views', './views');

app.get('/', (req, res) => {
  res.render('index', {
    title: 'Home Page',
    users: ['Alice', 'Bob', 'Charlie']
  });
});

// views/index.ejs:
// <h1><%= title %></h1>
// <ul>
//   <% users.forEach(user => { %>
//     <li><%= user %></li>
//   <% }) %>
// </ul>

// Pug (formerly Jade) setup
app.set('view engine', 'pug');

// views/index.pug:
// h1= title
// ul
//   each user in users
//     li= user

// Handlebars setup
const exphbs = require('express-handlebars');
app.engine('handlebars', exphbs.engine());
app.set('view engine', 'handlebars');
```

---

### 2.7 Static File Serving

```javascript
const express = require('express');
const path = require('path');
const app = express();

// Basic static serving
app.use(express.static('public'));
// Files in ./public are accessible at root:
// public/css/style.css -> http://localhost:3000/css/style.css

// Virtual path prefix
app.use('/static', express.static('public'));
// public/css/style.css -> http://localhost:3000/static/css/style.css

// Absolute path (recommended for production)
app.use('/static', express.static(path.join(__dirname, 'public')));

// Options
app.use(express.static('public', {
  maxAge: '1d',        // Cache-Control max-age (in ms or string)
  etag: true,          // Enable ETag generation
  index: 'index.html', // Default file for directories
  dotfiles: 'ignore',  // How to handle dotfiles: 'allow', 'deny', 'ignore'
  extensions: ['html', 'htm'], // Fallback file extensions
  immutable: true,     // Add immutable directive to Cache-Control
}));

// Multiple static directories (checked in order)
app.use(express.static('public'));
app.use(express.static('uploads'));
app.use(express.static('files'));
```

---

### 2.8 CORS Handling

```javascript
const express = require('express');
const cors = require('cors');
const app = express();

// Allow all origins (development only)
app.use(cors());

// Specific origins
app.use(cors({
  origin: 'https://myapp.com',
}));

// Multiple origins with dynamic check
const allowedOrigins = ['https://myapp.com', 'https://admin.myapp.com'];

app.use(cors({
  origin: (origin, callback) => {
    // Allow requests with no origin (mobile apps, curl, etc.)
    if (!origin) return callback(null, true);
    if (allowedOrigins.includes(origin)) {
      callback(null, true);
    } else {
      callback(new Error('Not allowed by CORS'));
    }
  },
  methods: ['GET', 'POST', 'PUT', 'DELETE', 'PATCH'],
  allowedHeaders: ['Content-Type', 'Authorization'],
  exposedHeaders: ['X-Total-Count', 'X-Page-Count'],
  credentials: true,    // Allow cookies
  maxAge: 86400,         // Preflight cache duration (seconds)
}));

// Per-route CORS
app.get('/public-data', cors(), (req, res) => {
  res.json({ data: 'open to all' });
});

// Manual CORS (without the cors package)
app.use((req, res, next) => {
  res.header('Access-Control-Allow-Origin', 'https://myapp.com');
  res.header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE');
  res.header('Access-Control-Allow-Headers', 'Content-Type, Authorization');
  res.header('Access-Control-Allow-Credentials', 'true');

  // Handle preflight
  if (req.method === 'OPTIONS') {
    return res.sendStatus(204);
  }
  next();
});
```

---

## 3. API Design

### 3.1 RESTful API Best Practices

```javascript
const express = require('express');
const router = express.Router();

// USE NOUNS (not verbs) for resource names
// Good:  GET /api/v1/users
// Bad:   GET /api/v1/getUsers

// Use PLURAL nouns
// Good:  /api/v1/users
// Bad:   /api/v1/user

// Use HTTP methods correctly
// GET    /users       - List users (collection)
// GET    /users/:id   - Get single user (document)
// POST   /users       - Create user
// PUT    /users/:id   - Full update (replace)
// PATCH  /users/:id   - Partial update
// DELETE /users/:id   - Delete user

// Nested resources for relationships
// GET /users/:id/orders         - List user's orders
// POST /users/:id/orders        - Create order for user
// GET /users/:id/orders/:ordId  - Get specific order

// Use proper HTTP status codes
router.post('/users', async (req, res, next) => {
  try {
    const user = await User.create(req.body);
    res.status(201).json({   // 201 Created
      status: 'success',
      data: { user }
    });
  } catch (err) {
    next(err);
  }
});

router.get('/users', async (req, res, next) => {
  try {
    const users = await User.find();
    res.status(200).json({   // 200 OK
      status: 'success',
      results: users.length,
      data: { users }
    });
  } catch (err) {
    next(err);
  }
});

router.delete('/users/:id', async (req, res, next) => {
  try {
    await User.findByIdAndDelete(req.params.id);
    res.status(204).send();  // 204 No Content
  } catch (err) {
    next(err);
  }
});

// Filtering, sorting, pagination via query strings
// GET /users?role=admin&sort=-createdAt&page=2&limit=10&fields=name,email
router.get('/users', async (req, res) => {
  // Filtering
  const queryObj = { ...req.query };
  const excludedFields = ['page', 'sort', 'limit', 'fields'];
  excludedFields.forEach(f => delete queryObj[f]);

  // Advanced filtering (gte, gt, lte, lt)
  let queryStr = JSON.stringify(queryObj);
  queryStr = queryStr.replace(/\b(gte|gt|lte|lt)\b/g, match => `$${match}`);
  let query = User.find(JSON.parse(queryStr));

  // Sorting
  if (req.query.sort) {
    const sortBy = req.query.sort.split(',').join(' ');
    query = query.sort(sortBy);
  } else {
    query = query.sort('-createdAt');
  }

  // Field selection
  if (req.query.fields) {
    const fields = req.query.fields.split(',').join(' ');
    query = query.select(fields);
  }

  // Pagination
  const page = parseInt(req.query.page, 10) || 1;
  const limit = parseInt(req.query.limit, 10) || 10;
  const skip = (page - 1) * limit;
  query = query.skip(skip).limit(limit);

  const users = await query;
  res.json({ status: 'success', results: users.length, data: { users } });
});
```

**Standard HTTP Status Codes:**

| Code | Meaning | When to Use |
|------|---------|-------------|
| 200 | OK | Successful GET, PUT, PATCH |
| 201 | Created | Successful POST that created a resource |
| 204 | No Content | Successful DELETE |
| 400 | Bad Request | Validation error, malformed request |
| 401 | Unauthorized | Missing or invalid authentication |
| 403 | Forbidden | Authenticated but not authorized |
| 404 | Not Found | Resource does not exist |
| 409 | Conflict | Duplicate resource, state conflict |
| 422 | Unprocessable Entity | Valid JSON but semantic errors |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | Unexpected server error |

---

### 3.2 API Versioning Strategies

```javascript
// Strategy 1: URI Path Versioning (most common)
app.use('/api/v1/users', usersV1Router);
app.use('/api/v2/users', usersV2Router);

// Strategy 2: Header Versioning
app.use('/api/users', (req, res, next) => {
  const version = req.headers['api-version'] || '1';
  req.apiVersion = parseInt(version, 10);
  next();
});

app.get('/api/users', (req, res) => {
  if (req.apiVersion === 2) {
    // V2 logic
    return res.json({ data: users, meta: { total: users.length } });
  }
  // V1 logic (default)
  res.json(users);
});

// Strategy 3: Query Parameter Versioning
// GET /api/users?version=2
app.get('/api/users', (req, res) => {
  const version = parseInt(req.query.version, 10) || 1;
  // Route to appropriate handler
});

// Strategy 4: Accept Header (Content Negotiation)
// Accept: application/vnd.myapi.v2+json
app.get('/api/users', (req, res) => {
  const accept = req.headers.accept || '';
  const match = accept.match(/vnd\.myapi\.v(\d+)/);
  const version = match ? parseInt(match[1], 10) : 1;
  // Route to appropriate handler
});
```

---

### 3.3 Pagination

```javascript
// ──────────────────────────────────────────
// OFFSET-BASED PAGINATION
// Simple but has issues with large datasets and real-time data
// ──────────────────────────────────────────

app.get('/api/posts', async (req, res) => {
  const page = Math.max(1, parseInt(req.query.page, 10) || 1);
  const limit = Math.min(100, Math.max(1, parseInt(req.query.limit, 10) || 20));
  const skip = (page - 1) * limit;

  const [posts, total] = await Promise.all([
    Post.find().sort({ createdAt: -1 }).skip(skip).limit(limit),
    Post.countDocuments()
  ]);

  const totalPages = Math.ceil(total / limit);

  res.json({
    status: 'success',
    data: posts,
    pagination: {
      currentPage: page,
      totalPages,
      totalItems: total,
      itemsPerPage: limit,
      hasNextPage: page < totalPages,
      hasPrevPage: page > 1,
    }
  });
});

// ──────────────────────────────────────────
// CURSOR-BASED PAGINATION
// Better for large datasets and real-time data
// Uses an opaque cursor (usually encoded ID + sort field)
// ──────────────────────────────────────────

app.get('/api/posts', async (req, res) => {
  const limit = Math.min(100, parseInt(req.query.limit, 10) || 20);
  const cursor = req.query.cursor; // Base64 encoded cursor

  let query = {};

  if (cursor) {
    const decoded = JSON.parse(Buffer.from(cursor, 'base64').toString('utf8'));
    // Fetch items after the cursor
    query = {
      $or: [
        { createdAt: { $lt: new Date(decoded.createdAt) } },
        {
          createdAt: new Date(decoded.createdAt),
          _id: { $lt: decoded.id }
        }
      ]
    };
  }

  const posts = await Post.find(query)
    .sort({ createdAt: -1, _id: -1 })
    .limit(limit + 1); // Fetch one extra to check if more exist

  const hasMore = posts.length > limit;
  if (hasMore) posts.pop(); // Remove the extra item

  const nextCursor = hasMore && posts.length > 0
    ? Buffer.from(JSON.stringify({
        id: posts[posts.length - 1]._id,
        createdAt: posts[posts.length - 1].createdAt
      })).toString('base64')
    : null;

  res.json({
    status: 'success',
    data: posts,
    pagination: {
      nextCursor,
      hasMore,
      limit
    }
  });
});
```

**Offset vs Cursor Comparison:**

| Feature | Offset | Cursor |
|---------|--------|--------|
| Jump to specific page | Yes | No |
| Consistent with real-time data | No (items shift) | Yes |
| Performance on large datasets | Slow (skip is O(n)) | Fast (indexed lookup) |
| Implementation complexity | Simple | Moderate |
| Total count available | Easily | Requires extra query |

---

### 3.4 Rate Limiting

```javascript
const rateLimit = require('express-rate-limit');

// Basic rate limiter
const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 100,                  // 100 requests per window per IP
  message: {
    status: 'error',
    message: 'Too many requests, please try again later.'
  },
  standardHeaders: true,     // Return rate limit info in RateLimit-* headers
  legacyHeaders: false,      // Disable X-RateLimit-* headers
});

app.use('/api', limiter);

// Stricter limiter for auth routes
const authLimiter = rateLimit({
  windowMs: 60 * 60 * 1000, // 1 hour
  max: 5,                    // 5 attempts per hour
  message: { error: 'Too many login attempts. Try again in an hour.' },
  skipSuccessfulRequests: true, // Only count failed attempts
});

app.use('/api/auth/login', authLimiter);

// Redis-backed rate limiter (for distributed systems)
const RedisStore = require('rate-limit-redis');
const { createClient } = require('redis');

const redisClient = createClient({ url: 'redis://localhost:6379' });
redisClient.connect();

const distributedLimiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  max: 100,
  store: new RedisStore({
    sendCommand: (...args) => redisClient.sendCommand(args),
  }),
});

app.use('/api', distributedLimiter);
```

---

### 3.5 Request Validation

```javascript
// ──────────────────────────────────────────
// Using Joi
// ──────────────────────────────────────────

const Joi = require('joi');

const userSchema = Joi.object({
  name: Joi.string().min(2).max(50).required(),
  email: Joi.string().email().required(),
  password: Joi.string().min(8).max(128)
    .pattern(/^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/)
    .message('Password must contain uppercase, lowercase, and number')
    .required(),
  age: Joi.number().integer().min(18).max(120).optional(),
  role: Joi.string().valid('user', 'admin', 'moderator').default('user'),
});

// Validation middleware factory
function validate(schema) {
  return (req, res, next) => {
    const { error, value } = schema.validate(req.body, {
      abortEarly: false,      // Report all errors, not just the first
      stripUnknown: true,      // Remove unknown fields
    });

    if (error) {
      const errors = error.details.map(d => ({
        field: d.path.join('.'),
        message: d.message
      }));
      return res.status(400).json({ status: 'fail', errors });
    }

    req.body = value; // Use validated/sanitized values
    next();
  };
}

app.post('/api/users', validate(userSchema), createUser);

// ──────────────────────────────────────────
// Using express-validator
// ──────────────────────────────────────────

const { body, param, query, validationResult } = require('express-validator');

const validateUser = [
  body('name')
    .trim()
    .isLength({ min: 2, max: 50 })
    .withMessage('Name must be between 2 and 50 characters'),
  body('email')
    .isEmail()
    .normalizeEmail()
    .withMessage('Must be a valid email'),
  body('password')
    .isStrongPassword({ minLength: 8, minLowercase: 1, minUppercase: 1, minNumbers: 1 })
    .withMessage('Password must be at least 8 chars with uppercase, lowercase, and number'),
  body('age')
    .optional()
    .isInt({ min: 18, max: 120 })
    .withMessage('Age must be between 18 and 120'),
];

// Middleware to check results
const handleValidationErrors = (req, res, next) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    return res.status(400).json({
      status: 'fail',
      errors: errors.array().map(e => ({
        field: e.path,
        message: e.msg
      }))
    });
  }
  next();
};

app.post('/api/users', validateUser, handleValidationErrors, createUser);

// Validate params and query
app.get('/api/users/:id',
  param('id').isMongoId().withMessage('Invalid user ID'),
  query('fields').optional().matches(/^[a-zA-Z,]+$/).withMessage('Invalid fields format'),
  handleValidationErrors,
  getUser
);
```

---

### 3.6 API Documentation (Swagger/OpenAPI)

```javascript
const express = require('express');
const swaggerJsdoc = require('swagger-jsdoc');
const swaggerUi = require('swagger-ui-express');

const app = express();

const swaggerOptions = {
  definition: {
    openapi: '3.0.0',
    info: {
      title: 'My API',
      version: '1.0.0',
      description: 'API documentation',
    },
    servers: [
      { url: 'http://localhost:3000', description: 'Development' },
      { url: 'https://api.myapp.com', description: 'Production' },
    ],
    components: {
      securitySchemes: {
        bearerAuth: {
          type: 'http',
          scheme: 'bearer',
          bearerFormat: 'JWT',
        },
      },
    },
  },
  apis: ['./routes/*.js'], // Path to files with JSDoc annotations
};

const swaggerSpec = swaggerJsdoc(swaggerOptions);
app.use('/api-docs', swaggerUi.serve, swaggerUi.setup(swaggerSpec));

// In your route files, add JSDoc annotations:

/**
 * @swagger
 * /api/users:
 *   get:
 *     summary: List all users
 *     tags: [Users]
 *     security:
 *       - bearerAuth: []
 *     parameters:
 *       - in: query
 *         name: page
 *         schema:
 *           type: integer
 *           default: 1
 *         description: Page number
 *       - in: query
 *         name: limit
 *         schema:
 *           type: integer
 *           default: 20
 *         description: Items per page
 *     responses:
 *       200:
 *         description: List of users
 *         content:
 *           application/json:
 *             schema:
 *               type: object
 *               properties:
 *                 data:
 *                   type: array
 *                   items:
 *                     $ref: '#/components/schemas/User'
 *       401:
 *         description: Unauthorized
 *
 *   post:
 *     summary: Create a new user
 *     tags: [Users]
 *     requestBody:
 *       required: true
 *       content:
 *         application/json:
 *           schema:
 *             $ref: '#/components/schemas/CreateUser'
 *     responses:
 *       201:
 *         description: User created
 *       400:
 *         description: Validation error
 */

/**
 * @swagger
 * components:
 *   schemas:
 *     User:
 *       type: object
 *       properties:
 *         id:
 *           type: string
 *         name:
 *           type: string
 *         email:
 *           type: string
 *     CreateUser:
 *       type: object
 *       required:
 *         - name
 *         - email
 *         - password
 *       properties:
 *         name:
 *           type: string
 *           minLength: 2
 *         email:
 *           type: string
 *           format: email
 *         password:
 *           type: string
 *           minLength: 8
 */
```

---

## 4. Authentication & Authorization

### 4.1 JWT (JSON Web Tokens)

```javascript
const jwt = require('jsonwebtoken');

const ACCESS_TOKEN_SECRET = process.env.ACCESS_TOKEN_SECRET;
const REFRESH_TOKEN_SECRET = process.env.REFRESH_TOKEN_SECRET;
const ACCESS_TOKEN_EXPIRY = '15m';
const REFRESH_TOKEN_EXPIRY = '7d';

// ──────────────────────────────────────────
// Token Generation
// ──────────────────────────────────────────

function generateAccessToken(user) {
  return jwt.sign(
    { userId: user._id, role: user.role },
    ACCESS_TOKEN_SECRET,
    { expiresIn: ACCESS_TOKEN_EXPIRY }
  );
}

function generateRefreshToken(user) {
  return jwt.sign(
    { userId: user._id },
    REFRESH_TOKEN_SECRET,
    { expiresIn: REFRESH_TOKEN_EXPIRY }
  );
}

// ──────────────────────────────────────────
// Login Endpoint
// ──────────────────────────────────────────

app.post('/api/auth/login', async (req, res) => {
  const { email, password } = req.body;

  const user = await User.findOne({ email }).select('+password');
  if (!user || !(await user.comparePassword(password))) {
    return res.status(401).json({ error: 'Invalid credentials' });
  }

  const accessToken = generateAccessToken(user);
  const refreshToken = generateRefreshToken(user);

  // Store refresh token in database (for token rotation / revocation)
  await RefreshToken.create({
    token: refreshToken,
    userId: user._id,
    expiresAt: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000),
  });

  // Set refresh token as HTTP-only cookie
  res.cookie('refreshToken', refreshToken, {
    httpOnly: true,
    secure: process.env.NODE_ENV === 'production',
    sameSite: 'strict',
    maxAge: 7 * 24 * 60 * 60 * 1000, // 7 days
  });

  res.json({
    accessToken,
    user: { id: user._id, name: user.name, email: user.email, role: user.role }
  });
});

// ──────────────────────────────────────────
// Token Refresh with Rotation
// ──────────────────────────────────────────

app.post('/api/auth/refresh', async (req, res) => {
  const { refreshToken } = req.cookies;

  if (!refreshToken) {
    return res.status(401).json({ error: 'No refresh token' });
  }

  try {
    const payload = jwt.verify(refreshToken, REFRESH_TOKEN_SECRET);

    // Check if token exists in database (not revoked)
    const storedToken = await RefreshToken.findOne({ token: refreshToken });
    if (!storedToken) {
      // Token reuse detected! Possible theft.
      // Revoke ALL refresh tokens for this user
      await RefreshToken.deleteMany({ userId: payload.userId });
      return res.status(401).json({ error: 'Token reuse detected. All sessions revoked.' });
    }

    // Delete the used refresh token (rotation)
    await RefreshToken.deleteOne({ _id: storedToken._id });

    const user = await User.findById(payload.userId);
    if (!user) {
      return res.status(401).json({ error: 'User not found' });
    }

    // Issue new token pair
    const newAccessToken = generateAccessToken(user);
    const newRefreshToken = generateRefreshToken(user);

    await RefreshToken.create({
      token: newRefreshToken,
      userId: user._id,
      expiresAt: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000),
    });

    res.cookie('refreshToken', newRefreshToken, {
      httpOnly: true,
      secure: process.env.NODE_ENV === 'production',
      sameSite: 'strict',
      maxAge: 7 * 24 * 60 * 60 * 1000,
    });

    res.json({ accessToken: newAccessToken });
  } catch (err) {
    return res.status(401).json({ error: 'Invalid refresh token' });
  }
});

// ──────────────────────────────────────────
// Auth Middleware
// ──────────────────────────────────────────

function authenticate(req, res, next) {
  const authHeader = req.headers.authorization;
  if (!authHeader || !authHeader.startsWith('Bearer ')) {
    return res.status(401).json({ error: 'Access token required' });
  }

  const token = authHeader.split(' ')[1];

  try {
    const decoded = jwt.verify(token, ACCESS_TOKEN_SECRET);
    req.user = decoded; // { userId, role }
    next();
  } catch (err) {
    if (err.name === 'TokenExpiredError') {
      return res.status(401).json({ error: 'Token expired' });
    }
    return res.status(401).json({ error: 'Invalid token' });
  }
}

// ──────────────────────────────────────────
// Logout
// ──────────────────────────────────────────

app.post('/api/auth/logout', authenticate, async (req, res) => {
  const { refreshToken } = req.cookies;

  if (refreshToken) {
    await RefreshToken.deleteOne({ token: refreshToken });
  }

  res.clearCookie('refreshToken');
  res.json({ message: 'Logged out successfully' });
});
```

**JWT Structure (Header.Payload.Signature):**
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.    <- Header (base64)
eyJ1c2VySWQiOiIxMjMiLCJyb2xlIjoiYWRtaW4ifQ. <- Payload (base64)
SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c  <- Signature (HMAC)
```

---

### 4.2 Session-based Auth vs Token-based Auth

```javascript
// ──────────────────────────────────────────
// SESSION-BASED AUTH
// ──────────────────────────────────────────

const session = require('express-session');
const RedisStore = require('connect-redis').default;
const { createClient } = require('redis');

const redisClient = createClient({ url: 'redis://localhost:6379' });
redisClient.connect();

app.use(session({
  store: new RedisStore({ client: redisClient }),
  secret: process.env.SESSION_SECRET,
  resave: false,
  saveUninitialized: false,
  cookie: {
    secure: process.env.NODE_ENV === 'production',
    httpOnly: true,
    maxAge: 24 * 60 * 60 * 1000, // 1 day
    sameSite: 'strict',
  }
}));

app.post('/login', async (req, res) => {
  const user = await authenticateUser(req.body.email, req.body.password);
  if (!user) return res.status(401).json({ error: 'Invalid credentials' });

  req.session.userId = user._id;
  req.session.role = user.role;
  res.json({ message: 'Logged in' });
});

function requireSession(req, res, next) {
  if (!req.session.userId) {
    return res.status(401).json({ error: 'Not authenticated' });
  }
  next();
}

app.post('/logout', (req, res) => {
  req.session.destroy((err) => {
    if (err) return res.status(500).json({ error: 'Logout failed' });
    res.clearCookie('connect.sid');
    res.json({ message: 'Logged out' });
  });
});
```

| Feature | Session-based | Token-based (JWT) |
|---------|--------------|-------------------|
| State | Server stores session | Stateless (token holds data) |
| Storage | Server-side (Redis, DB) | Client-side (localStorage, cookie) |
| Scalability | Needs shared session store | Scales easily (no server state) |
| Revocation | Easy (delete session) | Hard (need blocklist or short expiry) |
| Mobile friendly | Less (cookies) | More (Authorization header) |
| CSRF risk | Yes (cookie-based) | No (if using Authorization header) |
| Size | Small session ID | Larger (payload in token) |

---

### 4.3 OAuth 2.0 Flow

```javascript
const passport = require('passport');
const GoogleStrategy = require('passport-google-oauth20').Strategy;

// ──────────────────────────────────────────
// OAuth 2.0 Authorization Code Flow (most common for web apps)
// ──────────────────────────────────────────

// 1. User clicks "Login with Google"
// 2. App redirects to Google's authorization server
// 3. User grants permission
// 4. Google redirects back with an authorization code
// 5. App exchanges code for access token (server-to-server)
// 6. App uses access token to get user info

passport.use(new GoogleStrategy({
    clientID: process.env.GOOGLE_CLIENT_ID,
    clientSecret: process.env.GOOGLE_CLIENT_SECRET,
    callbackURL: '/auth/google/callback',
  },
  async (accessToken, refreshToken, profile, done) => {
    try {
      // Find or create user in your database
      let user = await User.findOne({ googleId: profile.id });

      if (!user) {
        user = await User.create({
          googleId: profile.id,
          name: profile.displayName,
          email: profile.emails[0].value,
          avatar: profile.photos[0].value,
        });
      }

      return done(null, user);
    } catch (err) {
      return done(err, null);
    }
  }
));

// Serialize user into session
passport.serializeUser((user, done) => {
  done(null, user.id);
});

passport.deserializeUser(async (id, done) => {
  try {
    const user = await User.findById(id);
    done(null, user);
  } catch (err) {
    done(err, null);
  }
});

// Routes
app.get('/auth/google',
  passport.authenticate('google', { scope: ['profile', 'email'] })
);

app.get('/auth/google/callback',
  passport.authenticate('google', { failureRedirect: '/login' }),
  (req, res) => {
    // Generate JWT for SPA clients
    const token = generateAccessToken(req.user);
    res.redirect(`${process.env.CLIENT_URL}/auth/callback?token=${token}`);
  }
);
```

---

### 4.4 Passport.js Strategies

```javascript
const passport = require('passport');
const LocalStrategy = require('passport-local').Strategy;
const JwtStrategy = require('passport-jwt').Strategy;
const ExtractJwt = require('passport-jwt').ExtractJwt;

// ──────────────────────────────────────────
// Local Strategy (email + password)
// ──────────────────────────────────────────

passport.use(new LocalStrategy(
  {
    usernameField: 'email', // Override default 'username'
    passwordField: 'password',
  },
  async (email, password, done) => {
    try {
      const user = await User.findOne({ email }).select('+password');
      if (!user) {
        return done(null, false, { message: 'Invalid email or password' });
      }

      const isMatch = await user.comparePassword(password);
      if (!isMatch) {
        return done(null, false, { message: 'Invalid email or password' });
      }

      return done(null, user);
    } catch (err) {
      return done(err);
    }
  }
));

// ──────────────────────────────────────────
// JWT Strategy
// ──────────────────────────────────────────

passport.use(new JwtStrategy(
  {
    jwtFromRequest: ExtractJwt.fromAuthHeaderAsBearerToken(),
    secretOrKey: process.env.ACCESS_TOKEN_SECRET,
  },
  async (payload, done) => {
    try {
      const user = await User.findById(payload.userId);
      if (!user) return done(null, false);
      return done(null, user);
    } catch (err) {
      return done(err, false);
    }
  }
));

// Usage in routes
app.post('/login',
  passport.authenticate('local', { session: false }),
  (req, res) => {
    const token = generateAccessToken(req.user);
    res.json({ token });
  }
);

app.get('/profile',
  passport.authenticate('jwt', { session: false }),
  (req, res) => {
    res.json(req.user);
  }
);
```

---

### 4.5 Role-Based Access Control (RBAC)

```javascript
// ──────────────────────────────────────────
// Simple RBAC Middleware
// ──────────────────────────────────────────

function authorize(...allowedRoles) {
  return (req, res, next) => {
    if (!req.user) {
      return res.status(401).json({ error: 'Authentication required' });
    }

    if (!allowedRoles.includes(req.user.role)) {
      return res.status(403).json({ error: 'Insufficient permissions' });
    }

    next();
  };
}

// Usage
app.get('/api/users', authenticate, authorize('admin'), getUsers);
app.delete('/api/users/:id', authenticate, authorize('admin'), deleteUser);
app.get('/api/posts', authenticate, authorize('admin', 'editor', 'user'), getPosts);
app.post('/api/posts', authenticate, authorize('admin', 'editor'), createPost);

// ──────────────────────────────────────────
// Permission-Based RBAC (more granular)
// ──────────────────────────────────────────

const PERMISSIONS = {
  admin: ['users:read', 'users:write', 'users:delete', 'posts:read', 'posts:write', 'posts:delete'],
  editor: ['posts:read', 'posts:write', 'users:read'],
  user: ['posts:read', 'users:read'],
};

function can(...requiredPermissions) {
  return (req, res, next) => {
    if (!req.user) {
      return res.status(401).json({ error: 'Authentication required' });
    }

    const userPermissions = PERMISSIONS[req.user.role] || [];
    const hasPermission = requiredPermissions.every(p => userPermissions.includes(p));

    if (!hasPermission) {
      return res.status(403).json({ error: 'Insufficient permissions' });
    }

    next();
  };
}

app.delete('/api/users/:id', authenticate, can('users:delete'), deleteUser);
app.put('/api/posts/:id', authenticate, can('posts:write'), updatePost);

// ──────────────────────────────────────────
// Resource ownership check
// ──────────────────────────────────────────

function ownerOrAdmin(resourceFetcher) {
  return async (req, res, next) => {
    try {
      const resource = await resourceFetcher(req);
      if (!resource) {
        return res.status(404).json({ error: 'Resource not found' });
      }

      const isOwner = resource.userId.toString() === req.user.userId;
      const isAdmin = req.user.role === 'admin';

      if (!isOwner && !isAdmin) {
        return res.status(403).json({ error: 'Not authorized' });
      }

      req.resource = resource;
      next();
    } catch (err) {
      next(err);
    }
  };
}

app.put('/api/posts/:id',
  authenticate,
  ownerOrAdmin((req) => Post.findById(req.params.id)),
  updatePost
);
```

---

### 4.6 Password Hashing (bcrypt)

```javascript
const bcrypt = require('bcrypt');

// ──────────────────────────────────────────
// In a Mongoose User model
// ──────────────────────────────────────────

const mongoose = require('mongoose');

const userSchema = new mongoose.Schema({
  email: {
    type: String,
    required: true,
    unique: true,
    lowercase: true,
    trim: true,
  },
  password: {
    type: String,
    required: true,
    minlength: 8,
    select: false, // Don't include in queries by default
  },
  passwordChangedAt: Date,
});

// Hash password before saving
userSchema.pre('save', async function (next) {
  // Only hash if password was modified
  if (!this.isModified('password')) return next();

  // Salt rounds: 12 is a good balance of security and speed
  const salt = await bcrypt.genSalt(12);
  this.password = await bcrypt.hash(this.password, salt);

  // Update passwordChangedAt (for JWT invalidation)
  if (!this.isNew) {
    this.passwordChangedAt = Date.now() - 1000; // Subtract 1s for token timing
  }

  next();
});

// Instance method to compare passwords
userSchema.methods.comparePassword = async function (candidatePassword) {
  return bcrypt.compare(candidatePassword, this.password);
};

// Check if password was changed after a token was issued
userSchema.methods.changedPasswordAfter = function (jwtTimestamp) {
  if (this.passwordChangedAt) {
    const changedTimestamp = parseInt(this.passwordChangedAt.getTime() / 1000, 10);
    return jwtTimestamp < changedTimestamp;
  }
  return false;
};

const User = mongoose.model('User', userSchema);
```

**Why bcrypt over SHA/MD5:**
- bcrypt is intentionally slow (configurable via salt rounds).
- It includes a salt automatically (prevents rainbow table attacks).
- The cost factor can be increased as hardware gets faster.
- SHA-256 and MD5 are designed to be fast, which is bad for password hashing.

---

## 5. Security

### 5.1 OWASP Top 10 for Node.js

| # | Risk | Node.js Mitigation |
|---|------|-------------------|
| 1 | **Broken Access Control** | RBAC middleware, validate ownership, principle of least privilege |
| 2 | **Cryptographic Failures** | Use bcrypt for passwords, HTTPS everywhere, secure JWT secrets |
| 3 | **Injection** | Parameterized queries, ORM/ODM, input validation |
| 4 | **Insecure Design** | Threat modeling, rate limiting, input validation at every layer |
| 5 | **Security Misconfiguration** | Helmet.js, disable X-Powered-By, secure cookie flags |
| 6 | **Vulnerable Components** | `npm audit`, keep dependencies updated, use lockfiles |
| 7 | **Auth Failures** | Strong passwords, MFA, account lockout, secure session management |
| 8 | **Software/Data Integrity** | Verify package integrity, use `npm ci`, signed commits |
| 9 | **Logging & Monitoring** | Winston/Morgan logging, log auth failures, monitoring alerts |
| 10 | **SSRF** | Validate/whitelist URLs, block internal IPs, use allowlists |

---

### 5.2 Helmet.js

Helmet sets various HTTP security headers.

```javascript
const helmet = require('helmet');

// Use all defaults
app.use(helmet());

// What helmet() enables by default:
// Content-Security-Policy
// Cross-Origin-Embedder-Policy
// Cross-Origin-Opener-Policy
// Cross-Origin-Resource-Policy
// X-DNS-Prefetch-Control
// X-Frame-Options (SAMEORIGIN)
// X-Powered-By (removed)
// Strict-Transport-Security
// X-Download-Options
// X-Content-Type-Options (nosniff)
// Origin-Agent-Cluster
// X-Permitted-Cross-Domain-Policies
// Referrer-Policy
// X-XSS-Protection (0 - disabled because modern browsers have better protection)

// Custom configuration
app.use(helmet({
  contentSecurityPolicy: {
    directives: {
      defaultSrc: ["'self'"],
      scriptSrc: ["'self'", "'unsafe-inline'", 'cdn.example.com'],
      styleSrc: ["'self'", "'unsafe-inline'", 'fonts.googleapis.com'],
      imgSrc: ["'self'", 'data:', '*.amazonaws.com'],
      connectSrc: ["'self'", 'api.example.com'],
      fontSrc: ["'self'", 'fonts.gstatic.com'],
      objectSrc: ["'none'"],
      upgradeInsecureRequests: [],
    },
  },
  crossOriginEmbedderPolicy: false, // Disable if embedding third-party resources
}));
```

---

### 5.3 Input Sanitization

```javascript
const mongoSanitize = require('express-mongo-sanitize');
const xss = require('xss');

// ──────────────────────────────────────────
// Prevent NoSQL Injection
// ──────────────────────────────────────────

// Without sanitization, an attacker could send:
// { "email": { "$gt": "" }, "password": { "$gt": "" } }
// This would match any user in MongoDB!

app.use(mongoSanitize()); // Removes $ and . from req.body, req.query, req.params

// Or configure:
app.use(mongoSanitize({
  replaceWith: '_',  // Replace forbidden chars instead of removing
  onSanitize: ({ req, key }) => {
    console.warn(`Sanitized ${key} in request from ${req.ip}`);
  },
}));

// ──────────────────────────────────────────
// Prevent XSS in user input stored in DB
// ──────────────────────────────────────────

function sanitizeHtml(input) {
  return xss(input, {
    whiteList: {},          // No HTML tags allowed
    stripIgnoreTag: true,   // Strip tags not in whitelist
    stripIgnoreTagBody: ['script', 'style'],
  });
}

// Sanitization middleware
function sanitizeBody(fields) {
  return (req, res, next) => {
    for (const field of fields) {
      if (req.body[field] && typeof req.body[field] === 'string') {
        req.body[field] = sanitizeHtml(req.body[field]);
      }
    }
    next();
  };
}

app.post('/api/posts',
  sanitizeBody(['title', 'content']),
  createPost
);
```

---

### 5.4 SQL/NoSQL Injection Prevention

```javascript
// ──────────────────────────────────────────
// SQL Injection Prevention
// ──────────────────────────────────────────

// BAD: String concatenation
const query = `SELECT * FROM users WHERE id = '${req.params.id}'`;
// Attacker sends: 1' OR '1'='1  -> returns all users

// GOOD: Parameterized queries
const mysql = require('mysql2/promise');

async function getUser(id) {
  const [rows] = await pool.execute(
    'SELECT * FROM users WHERE id = ?',
    [id] // Parameters are escaped automatically
  );
  return rows[0];
}

// With pg (PostgreSQL)
const { Pool } = require('pg');
const pool = new Pool();

async function getUser(id) {
  const result = await pool.query(
    'SELECT * FROM users WHERE id = $1',
    [id]
  );
  return result.rows[0];
}

// With an ORM (Sequelize)
const user = await User.findOne({
  where: { id: req.params.id } // Automatically parameterized
});

// ──────────────────────────────────────────
// NoSQL Injection Prevention (MongoDB)
// ──────────────────────────────────────────

// BAD: Direct user input in query
app.post('/login', async (req, res) => {
  const user = await User.findOne({
    email: req.body.email,      // Could be { "$gt": "" }
    password: req.body.password  // Could be { "$gt": "" }
  });
});

// GOOD: Validate types and use express-mongo-sanitize
app.post('/login', async (req, res) => {
  // Ensure email and password are strings
  if (typeof req.body.email !== 'string' || typeof req.body.password !== 'string') {
    return res.status(400).json({ error: 'Invalid input' });
  }

  const user = await User.findOne({ email: req.body.email }).select('+password');
  if (!user || !(await user.comparePassword(req.body.password))) {
    return res.status(401).json({ error: 'Invalid credentials' });
  }

  // Continue with authentication...
});
```

---

### 5.5 XSS and CSRF Protection

```javascript
// ──────────────────────────────────────────
// XSS Protection
// ──────────────────────────────────────────

// 1. Helmet sets X-Content-Type-Options: nosniff
// 2. Content Security Policy (CSP) via Helmet
// 3. Escape output in templates (EJS does this with <%= %> by default)
// 4. Sanitize stored user input (see 5.3)
// 5. Use httpOnly cookies (JS cannot access them)

// ──────────────────────────────────────────
// CSRF Protection
// ──────────────────────────────────────────

const csrf = require('csurf');
const cookieParser = require('cookie-parser');

app.use(cookieParser());

// CSRF protection for session-based apps
const csrfProtection = csrf({ cookie: true });

// Apply to state-changing routes
app.get('/form', csrfProtection, (req, res) => {
  // Include token in the form
  res.render('form', { csrfToken: req.csrfToken() });
});

app.post('/submit', csrfProtection, (req, res) => {
  // Token is validated automatically
  res.json({ message: 'Form submitted' });
});

// For SPAs, use the double-submit cookie pattern:
app.use(cookieParser());

app.get('/api/csrf-token', (req, res) => {
  const token = require('crypto').randomBytes(32).toString('hex');
  res.cookie('XSRF-TOKEN', token, {
    httpOnly: false,   // JS needs to read this
    secure: process.env.NODE_ENV === 'production',
    sameSite: 'strict',
  });
  res.json({ csrfToken: token });
});

// Verify CSRF token middleware
function verifyCsrf(req, res, next) {
  const cookieToken = req.cookies['XSRF-TOKEN'];
  const headerToken = req.headers['x-xsrf-token'];

  if (!cookieToken || !headerToken || cookieToken !== headerToken) {
    return res.status(403).json({ error: 'CSRF token mismatch' });
  }
  next();
}

app.post('/api/data', verifyCsrf, handleData);

// NOTE: If using JWT in Authorization header (not cookies),
// CSRF is generally not a concern because browsers don't
// automatically send Authorization headers.
```

---

### 5.6 Rate Limiting and Brute Force Protection

```javascript
const rateLimit = require('express-rate-limit');
const slowDown = require('express-slow-down');

// ──────────────────────────────────────────
// Progressive delay (slow down repeated requests)
// ──────────────────────────────────────────

const speedLimiter = slowDown({
  windowMs: 15 * 60 * 1000, // 15 minutes
  delayAfter: 50,            // Allow 50 requests per window without delay
  delayMs: (hits) => hits * 100, // Add 100ms per request above limit
  maxDelayMs: 5000,          // Max delay of 5 seconds
});

app.use('/api', speedLimiter);

// ──────────────────────────────────────────
// Account lockout after failed attempts
// ──────────────────────────────────────────

const loginSchema = new mongoose.Schema({
  email: String,
  password: String,
  loginAttempts: { type: Number, default: 0 },
  lockUntil: Date,
});

loginSchema.methods.isLocked = function () {
  return this.lockUntil && this.lockUntil > Date.now();
};

loginSchema.methods.incrementLoginAttempts = async function () {
  // Reset attempts if lock has expired
  if (this.lockUntil && this.lockUntil < Date.now()) {
    return this.updateOne({
      $set: { loginAttempts: 1 },
      $unset: { lockUntil: 1 }
    });
  }

  const updates = { $inc: { loginAttempts: 1 } };

  // Lock account after 5 failed attempts for 2 hours
  if (this.loginAttempts + 1 >= 5) {
    updates.$set = { lockUntil: Date.now() + 2 * 60 * 60 * 1000 };
  }

  return this.updateOne(updates);
};

app.post('/login', async (req, res) => {
  const user = await User.findOne({ email: req.body.email }).select('+password +loginAttempts +lockUntil');
  if (!user) return res.status(401).json({ error: 'Invalid credentials' });

  if (user.isLocked()) {
    return res.status(423).json({ error: 'Account temporarily locked. Try again later.' });
  }

  const isMatch = await user.comparePassword(req.body.password);
  if (!isMatch) {
    await user.incrementLoginAttempts();
    return res.status(401).json({ error: 'Invalid credentials' });
  }

  // Reset on successful login
  await user.updateOne({ $set: { loginAttempts: 0 }, $unset: { lockUntil: 1 } });

  const token = generateAccessToken(user);
  res.json({ token });
});
```

---

## 6. Performance

### 6.1 Caching Strategies

```javascript
const Redis = require('ioredis');
const redis = new Redis({
  host: 'localhost',
  port: 6379,
  maxRetriesPerRequest: 3,
});

// ──────────────────────────────────────────
// Redis Caching Middleware
// ──────────────────────────────────────────

function cacheMiddleware(ttl = 300) {
  return async (req, res, next) => {
    // Only cache GET requests
    if (req.method !== 'GET') return next();

    const key = `cache:${req.originalUrl}`;

    try {
      const cached = await redis.get(key);
      if (cached) {
        return res.json(JSON.parse(cached));
      }
    } catch (err) {
      console.error('Cache read error:', err);
      // Continue without cache on error
    }

    // Override res.json to cache the response
    const originalJson = res.json.bind(res);
    res.json = (data) => {
      redis.setex(key, ttl, JSON.stringify(data)).catch(console.error);
      return originalJson(data);
    };

    next();
  };
}

// Usage
app.get('/api/products', cacheMiddleware(600), async (req, res) => {
  const products = await Product.find();
  res.json(products);
});

// ──────────────────────────────────────────
// Cache Invalidation
// ──────────────────────────────────────────

async function invalidateCache(pattern) {
  const keys = await redis.keys(pattern);
  if (keys.length > 0) {
    await redis.del(...keys);
  }
}

app.post('/api/products', async (req, res) => {
  const product = await Product.create(req.body);
  await invalidateCache('cache:/api/products*');
  res.status(201).json(product);
});

// ──────────────────────────────────────────
// In-Memory Cache (for single-instance apps)
// ──────────────────────────────────────────

const NodeCache = require('node-cache');
const cache = new NodeCache({
  stdTTL: 300,        // Default TTL: 5 minutes
  checkperiod: 60,    // Check for expired keys every 60 seconds
  maxKeys: 1000,      // Max number of keys
});

function memCacheMiddleware(ttl) {
  return (req, res, next) => {
    if (req.method !== 'GET') return next();

    const key = req.originalUrl;
    const cached = cache.get(key);

    if (cached) {
      return res.json(cached);
    }

    const originalJson = res.json.bind(res);
    res.json = (data) => {
      cache.set(key, data, ttl);
      return originalJson(data);
    };

    next();
  };
}

// ──────────────────────────────────────────
// Cache-Aside Pattern (most common)
// ──────────────────────────────────────────

async function getUserById(id) {
  const cacheKey = `user:${id}`;

  // 1. Check cache
  const cached = await redis.get(cacheKey);
  if (cached) return JSON.parse(cached);

  // 2. Cache miss: fetch from DB
  const user = await User.findById(id);
  if (!user) return null;

  // 3. Store in cache
  await redis.setex(cacheKey, 3600, JSON.stringify(user));

  return user;
}
```

---

### 6.2 Load Balancing

```javascript
// ──────────────────────────────────────────
// Using Node.js Cluster (built-in)
// ──────────────────────────────────────────

const cluster = require('cluster');
const os = require('os');

if (cluster.isPrimary) {
  const numWorkers = os.cpus().length;
  console.log(`Primary ${process.pid} forking ${numWorkers} workers`);

  for (let i = 0; i < numWorkers; i++) {
    cluster.fork();
  }

  cluster.on('exit', (worker) => {
    console.log(`Worker ${worker.process.pid} died. Restarting...`);
    cluster.fork();
  });
} else {
  const app = require('./app');
  app.listen(3000, () => {
    console.log(`Worker ${process.pid} listening on port 3000`);
  });
}

// ──────────────────────────────────────────
// Nginx Load Balancer Configuration (reference)
// ──────────────────────────────────────────

/*
upstream node_app {
    least_conn;                    # or ip_hash, round_robin
    server 127.0.0.1:3001;
    server 127.0.0.1:3002;
    server 127.0.0.1:3003;
    server 127.0.0.1:3004;
}

server {
    listen 80;
    server_name myapp.com;

    location / {
        proxy_pass http://node_app;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
    }
}
*/
```

---

### 6.3 PM2 for Process Management

```javascript
// ecosystem.config.js
module.exports = {
  apps: [{
    name: 'my-app',
    script: './src/server.js',
    instances: 'max',        // Use all CPU cores (or specify a number)
    exec_mode: 'cluster',    // Enable cluster mode
    max_memory_restart: '500M',
    env: {
      NODE_ENV: 'development',
      PORT: 3000,
    },
    env_production: {
      NODE_ENV: 'production',
      PORT: 3000,
    },
    // Logging
    log_file: './logs/combined.log',
    out_file: './logs/out.log',
    error_file: './logs/error.log',
    log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
    // Auto restart
    watch: false,
    max_restarts: 10,
    restart_delay: 1000,
    // Graceful shutdown
    kill_timeout: 5000,
    listen_timeout: 10000,
  }]
};
```

```bash
# Common PM2 commands
pm2 start ecosystem.config.js --env production
pm2 list                    # List all processes
pm2 monit                   # Real-time monitoring
pm2 logs                    # View logs
pm2 reload my-app           # Zero-downtime reload
pm2 stop my-app             # Stop
pm2 delete my-app           # Remove from PM2
pm2 startup                 # Generate startup script
pm2 save                    # Save current process list
```

---

### 6.4 Compression

```javascript
const compression = require('compression');

// Basic compression
app.use(compression());

// With options
app.use(compression({
  level: 6,                // Compression level (0-9, default 6)
  threshold: 1024,         // Only compress responses > 1KB
  filter: (req, res) => {
    // Don't compress if client doesn't accept it
    if (req.headers['x-no-compression']) return false;
    return compression.filter(req, res);
  },
}));

// Note: In production, prefer handling compression at the
// reverse proxy level (Nginx) for better performance.
```

---

### 6.5 Database Connection Pooling

```javascript
// ──────────────────────────────────────────
// MongoDB with Mongoose
// ──────────────────────────────────────────

const mongoose = require('mongoose');

mongoose.connect(process.env.MONGODB_URI, {
  maxPoolSize: 10,        // Maximum connections in pool
  minPoolSize: 2,         // Minimum connections in pool
  socketTimeoutMS: 45000, // Close sockets after 45s of inactivity
  serverSelectionTimeoutMS: 5000, // Timeout for server selection
  heartbeatFrequencyMS: 10000,    // How often to check server status
});

mongoose.connection.on('connected', () => console.log('MongoDB connected'));
mongoose.connection.on('error', (err) => console.error('MongoDB error:', err));
mongoose.connection.on('disconnected', () => console.log('MongoDB disconnected'));

// ──────────────────────────────────────────
// PostgreSQL with pg
// ──────────────────────────────────────────

const { Pool } = require('pg');

const pool = new Pool({
  host: process.env.PG_HOST,
  port: process.env.PG_PORT,
  database: process.env.PG_DATABASE,
  user: process.env.PG_USER,
  password: process.env.PG_PASSWORD,
  max: 20,                 // Maximum connections
  idleTimeoutMillis: 30000, // Close idle connections after 30s
  connectionTimeoutMillis: 5000, // Timeout for new connections
});

pool.on('error', (err) => {
  console.error('Unexpected pool error:', err);
});

// Use pool directly
async function getUser(id) {
  const { rows } = await pool.query('SELECT * FROM users WHERE id = $1', [id]);
  return rows[0];
}

// Or use a client for transactions
async function transferFunds(fromId, toId, amount) {
  const client = await pool.connect();
  try {
    await client.query('BEGIN');
    await client.query('UPDATE accounts SET balance = balance - $1 WHERE id = $2', [amount, fromId]);
    await client.query('UPDATE accounts SET balance = balance + $1 WHERE id = $2', [amount, toId]);
    await client.query('COMMIT');
  } catch (err) {
    await client.query('ROLLBACK');
    throw err;
  } finally {
    client.release(); // Return connection to pool
  }
}
```

---

### 6.6 Logging (Winston, Morgan)

```javascript
// ──────────────────────────────────────────
// Winston (application logging)
// ──────────────────────────────────────────

const winston = require('winston');

const logger = winston.createLogger({
  level: process.env.LOG_LEVEL || 'info',
  format: winston.format.combine(
    winston.format.timestamp(),
    winston.format.errors({ stack: true }),
    winston.format.json()
  ),
  defaultMeta: { service: 'my-app' },
  transports: [
    // Write errors to error.log
    new winston.transports.File({
      filename: 'logs/error.log',
      level: 'error',
      maxsize: 5 * 1024 * 1024, // 5MB
      maxFiles: 5,
    }),
    // Write all logs to combined.log
    new winston.transports.File({
      filename: 'logs/combined.log',
      maxsize: 5 * 1024 * 1024,
      maxFiles: 5,
    }),
  ],
});

// Pretty console output in development
if (process.env.NODE_ENV !== 'production') {
  logger.add(new winston.transports.Console({
    format: winston.format.combine(
      winston.format.colorize(),
      winston.format.simple()
    ),
  }));
}

// Usage
logger.info('Server started', { port: 3000 });
logger.warn('Slow query detected', { duration: 2500, query: 'SELECT...' });
logger.error('Database connection failed', { error: err.message, stack: err.stack });

// ──────────────────────────────────────────
// Morgan (HTTP request logging)
// ──────────────────────────────────────────

const morgan = require('morgan');

// Development: colored output
app.use(morgan('dev'));
// Output: GET /api/users 200 12.345 ms - 1234

// Production: combined format to file
const accessLogStream = require('fs').createWriteStream(
  './logs/access.log', { flags: 'a' }
);
app.use(morgan('combined', { stream: accessLogStream }));

// Custom format with Winston integration
const morganMiddleware = morgan(
  ':method :url :status :res[content-length] - :response-time ms',
  {
    stream: {
      write: (message) => logger.http(message.trim()),
    },
  }
);
app.use(morganMiddleware);
```

---

## 7. Real-time Communication

### 7.1 WebSockets with Socket.io

```javascript
// ──────────────────────────────────────────
// Server
// ──────────────────────────────────────────

const express = require('express');
const http = require('http');
const { Server } = require('socket.io');

const app = express();
const server = http.createServer(app);
const io = new Server(server, {
  cors: {
    origin: 'http://localhost:3000',
    methods: ['GET', 'POST'],
    credentials: true,
  },
  pingTimeout: 60000,
  pingInterval: 25000,
});

// Authentication middleware
io.use((socket, next) => {
  const token = socket.handshake.auth.token;
  try {
    const decoded = jwt.verify(token, process.env.ACCESS_TOKEN_SECRET);
    socket.user = decoded;
    next();
  } catch (err) {
    next(new Error('Authentication failed'));
  }
});

// Connection handler
io.on('connection', (socket) => {
  console.log(`User ${socket.user.userId} connected (${socket.id})`);

  // Join a room (e.g., user-specific or group)
  socket.join(`user:${socket.user.userId}`);

  // Handle chat message
  socket.on('chat:message', async (data) => {
    const { roomId, message } = data;

    // Save to database
    const savedMessage = await Message.create({
      roomId,
      userId: socket.user.userId,
      content: message,
    });

    // Broadcast to room
    io.to(roomId).emit('chat:message', {
      id: savedMessage._id,
      userId: socket.user.userId,
      content: message,
      createdAt: savedMessage.createdAt,
    });
  });

  // Join a chat room
  socket.on('room:join', (roomId) => {
    socket.join(roomId);
    socket.to(roomId).emit('room:userJoined', {
      userId: socket.user.userId,
    });
  });

  // Leave a chat room
  socket.on('room:leave', (roomId) => {
    socket.leave(roomId);
    socket.to(roomId).emit('room:userLeft', {
      userId: socket.user.userId,
    });
  });

  // Typing indicator
  socket.on('typing:start', (roomId) => {
    socket.to(roomId).emit('typing:start', {
      userId: socket.user.userId,
    });
  });

  socket.on('typing:stop', (roomId) => {
    socket.to(roomId).emit('typing:stop', {
      userId: socket.user.userId,
    });
  });

  // Disconnect
  socket.on('disconnect', (reason) => {
    console.log(`User ${socket.user.userId} disconnected: ${reason}`);
  });

  // Error handling
  socket.on('error', (err) => {
    console.error(`Socket error for ${socket.user.userId}:`, err);
  });
});

// Emit to specific user from an API route
app.post('/api/notifications', authenticate, async (req, res) => {
  const { userId, message } = req.body;
  io.to(`user:${userId}`).emit('notification', { message });
  res.json({ sent: true });
});

// Namespaces for separation
const adminNamespace = io.of('/admin');
adminNamespace.use(adminAuthMiddleware);
adminNamespace.on('connection', (socket) => {
  console.log('Admin connected');
});

server.listen(3000);

// ──────────────────────────────────────────
// Client
// ──────────────────────────────────────────

/*
import { io } from 'socket.io-client';

const socket = io('http://localhost:3000', {
  auth: { token: 'your-jwt-token' },
  reconnection: true,
  reconnectionAttempts: 5,
  reconnectionDelay: 1000,
});

socket.on('connect', () => {
  console.log('Connected:', socket.id);
  socket.emit('room:join', 'room-123');
});

socket.on('chat:message', (data) => {
  console.log('New message:', data);
});

socket.on('connect_error', (err) => {
  console.error('Connection error:', err.message);
});

socket.on('disconnect', (reason) => {
  console.log('Disconnected:', reason);
});

// Send a message
socket.emit('chat:message', {
  roomId: 'room-123',
  message: 'Hello everyone!'
});
*/
```

---

### 7.2 Server-Sent Events (SSE)

SSE is a simpler alternative to WebSockets for server-to-client unidirectional streaming.

```javascript
// ──────────────────────────────────────────
// Server
// ──────────────────────────────────────────

const clients = new Map();

app.get('/api/events', authenticate, (req, res) => {
  // Set SSE headers
  res.writeHead(200, {
    'Content-Type': 'text/event-stream',
    'Cache-Control': 'no-cache',
    'Connection': 'keep-alive',
    'X-Accel-Buffering': 'no', // Disable Nginx buffering
  });

  // Send initial connection event
  res.write(`data: ${JSON.stringify({ type: 'connected' })}\n\n`);

  // Store client connection
  const clientId = req.user.userId;
  clients.set(clientId, res);

  // Send heartbeat every 30 seconds to keep connection alive
  const heartbeat = setInterval(() => {
    res.write(': heartbeat\n\n'); // Comment line (ignored by client)
  }, 30000);

  // Clean up on disconnect
  req.on('close', () => {
    clearInterval(heartbeat);
    clients.delete(clientId);
    console.log(`SSE client ${clientId} disconnected`);
  });
});

// Send event to a specific client
function sendEvent(clientId, event, data) {
  const client = clients.get(clientId);
  if (client) {
    client.write(`event: ${event}\n`);
    client.write(`data: ${JSON.stringify(data)}\n\n`);
  }
}

// Send event to all clients
function broadcastEvent(event, data) {
  for (const [, client] of clients) {
    client.write(`event: ${event}\n`);
    client.write(`data: ${JSON.stringify(data)}\n\n`);
  }
}

// Usage from other routes
app.post('/api/orders', authenticate, async (req, res) => {
  const order = await Order.create(req.body);

  // Notify the user via SSE
  sendEvent(req.user.userId, 'orderUpdate', {
    orderId: order._id,
    status: 'created',
  });

  // Notify admins
  broadcastEvent('newOrder', { orderId: order._id });

  res.status(201).json(order);
});

// ──────────────────────────────────────────
// Client
// ──────────────────────────────────────────

/*
const eventSource = new EventSource('/api/events', {
  // Note: EventSource doesn't natively support custom headers.
  // For auth, use a polyfill like 'eventsource' or pass token as query param.
});

eventSource.onopen = () => {
  console.log('SSE connection opened');
};

eventSource.addEventListener('orderUpdate', (event) => {
  const data = JSON.parse(event.data);
  console.log('Order update:', data);
});

eventSource.addEventListener('newOrder', (event) => {
  const data = JSON.parse(event.data);
  console.log('New order:', data);
});

eventSource.onerror = (err) => {
  console.error('SSE error:', err);
  // Browser auto-reconnects
};
*/
```

**WebSocket vs SSE Comparison:**

| Feature | WebSocket | SSE |
|---------|-----------|-----|
| Direction | Bidirectional | Server to client only |
| Protocol | ws:// / wss:// | HTTP |
| Reconnection | Manual | Automatic |
| Binary data | Yes | No (text only) |
| Browser support | All modern | All modern (no IE) |
| Complexity | Higher | Lower |
| Use case | Chat, gaming, real-time collab | Notifications, feeds, dashboards |

---

## 8. Common Interview Questions

### Q1: What is Node.js and why is it single-threaded?

**Answer:** Node.js is a JavaScript runtime built on Chrome's V8 engine. It uses a single-threaded event loop model for handling requests, which avoids the overhead of thread context switching and makes concurrency simpler (no shared memory issues). However, Node.js is not truly single-threaded: libuv maintains a thread pool (default 4 threads) for CPU-intensive operations like file I/O, DNS lookups, and compression. JavaScript code runs on one thread, but I/O is handled in parallel.

---

### Q2: Explain the difference between `require()` and `import`.

**Answer:**
- `require()` is CommonJS (CJS) - synchronous, dynamic, can be called anywhere, returns a cached module object.
- `import` is ES Modules (ESM) - asynchronous, static (analyzed at parse time), must be at the top level, enables tree-shaking.
- CJS uses `module.exports` / `exports`; ESM uses `export` / `export default`.
- In ESM, you must include file extensions (`.js`); in CJS, they are optional.
- ESM `import` statements are hoisted; `require()` calls are executed in order.
- ESM can `import` CJS modules, but CJS cannot `require()` ESM modules synchronously (must use dynamic `import()`).

---

### Q3: What happens when you call `require('module')`?

**Answer:** Node follows the module resolution algorithm: (1) Check if it is a core module. (2) If the path starts with `./`, `../`, or `/`, resolve as file (try `.js`, `.json`, `.node` extensions) then as directory (`package.json` main field, then `index.js`). (3) Otherwise, walk up the directory tree checking `node_modules` folders. Once found, the module is compiled, executed, and cached in `require.cache`. Subsequent `require()` calls return the cached version.

---

### Q4: How does the Node.js event loop differ from browser event loop?

**Answer:** Both have microtask queues (Promises, queueMicrotask) and macrotask queues, but Node's event loop has explicit phases (timers, pending callbacks, poll, check, close). Node has `setImmediate` (check phase) and `process.nextTick` (runs before any I/O, even before Promise microtasks). The browser event loop has rendering steps between tasks. In Node, `process.nextTick` has higher priority than Promise callbacks; in browsers, they are in the same microtask queue.

---

### Q5: What is the purpose of `process.nextTick()`?

**Answer:** `process.nextTick()` schedules a callback to execute immediately after the current operation completes, before the event loop continues to the next phase. It is commonly used to: (1) Allow users to add event listeners after a constructor returns but before any I/O fires. (2) Ensure a callback is asynchronous even if the data is already available. (3) Emit events after construction. Caution: recursive `process.nextTick()` calls can starve I/O because microtasks run before the event loop continues.

---

### Q6: What are Streams and when would you use them?

**Answer:** Streams are an abstract interface for working with flowing data. Instead of reading an entire file into memory, streams process data in chunks. Use streams when: (1) Working with large files (reading/writing). (2) Processing data as it arrives (HTTP requests/responses). (3) Piping data between sources and destinations (compression, encryption). (4) Transforming data incrementally. The four types are Readable, Writable, Duplex, and Transform. Always handle backpressure (when the writable side is slower than the readable side) by using `pipe()` or `pipeline()`.

---

### Q7: Explain middleware in Express.js.

**Answer:** Middleware functions have access to `req`, `res`, and `next`. They execute sequentially in the order they are defined. Each middleware can: (1) Execute code. (2) Modify `req` and `res`. (3) End the request-response cycle. (4) Call `next()` to pass to the next middleware. If a middleware does not call `next()` or send a response, the request hangs. Error-handling middleware has 4 parameters `(err, req, res, next)` and is triggered when `next(err)` is called.

---

### Q8: How do you handle errors in Express?

**Answer:** (1) Use try-catch in async route handlers or a wrapper function (`asyncHandler`). (2) Call `next(err)` to forward errors to the error-handling middleware. (3) Define a global error handler with 4 parameters as the last middleware. (4) Handle 404s with a catch-all middleware after all routes. (5) Use custom error classes with `statusCode` and `isOperational` flags to distinguish operational errors from programmer bugs. In production, only show detailed errors for operational errors.

---

### Q9: What is the difference between `app.use()` and `app.get()`?

**Answer:** `app.use()` matches all HTTP methods and matches any route that *starts with* the given path. `app.get()` only matches GET requests and requires an exact path match. `app.use('/api')` matches `/api`, `/api/users`, `/api/users/123`, etc. `app.get('/api')` only matches `/api`. `app.use()` is for middleware; `app.get()`, `app.post()`, etc. are for route handlers.

---

### Q10: How do you secure a Node.js application?

**Answer:** Key measures: (1) Use Helmet.js for security headers. (2) Validate and sanitize all input (Joi, express-validator, express-mongo-sanitize). (3) Use parameterized queries to prevent injection. (4) Implement rate limiting. (5) Use HTTPS and secure cookie flags (httpOnly, secure, sameSite). (6) Hash passwords with bcrypt. (7) Keep dependencies updated (`npm audit`). (8) Implement proper authentication (JWT with short expiry, refresh token rotation). (9) Apply RBAC for authorization. (10) Set up CSP headers. (11) Prevent CSRF for cookie-based auth.

---

### Q11: Explain JWT and how token refresh works.

**Answer:** JWT is a self-contained token with a header (algorithm), payload (claims like userId, role, expiry), and signature. The flow: (1) User logs in, server issues a short-lived access token (15 min) and a longer-lived refresh token (7 days). (2) Access token is sent in the Authorization header for each request. (3) When it expires, the client sends the refresh token to get a new access token. (4) Token rotation: each refresh token is single-use; using it issues a new refresh token and invalidates the old one. (5) If a refresh token is reused (possible theft), all tokens for that user are revoked.

---

### Q12: What is CORS and why does it exist?

**Answer:** CORS (Cross-Origin Resource Sharing) is a browser security mechanism that restricts HTTP requests from one origin to another. It exists to prevent malicious websites from making requests to your API using a user's credentials. When a browser makes a cross-origin request, it sends a preflight OPTIONS request to check if the server allows it. The server responds with headers indicating which origins, methods, and headers are allowed. CORS is a browser enforcement; it does not affect server-to-server requests.

---

### Q13: What is the difference between `PUT` and `PATCH`?

**Answer:** `PUT` replaces the entire resource. You must send the complete representation. If a field is missing, it should be set to null/default. `PATCH` applies a partial update. You only send the fields you want to change. Use `PUT` when the client has the complete updated resource; use `PATCH` for partial modifications (more common in practice).

---

### Q14: How do you handle file uploads in Express?

**Answer:** Use `multer` middleware. Configure storage (disk or memory), file size limits, and file type filters. Multer parses `multipart/form-data` and makes files available on `req.file` (single) or `req.files` (multiple). For large files, stream directly to cloud storage (S3) instead of storing locally. Always validate file type, size, and sanitize filenames.

---

### Q15: What is the Cluster module used for?

**Answer:** The Cluster module allows creating child processes (workers) that share the same server port. The primary process manages workers and distributes incoming connections using round-robin (default on most OS). It is used to take advantage of multi-core CPUs. Each worker runs in its own event loop with its own memory. If a worker dies, the primary can fork a new one. In production, PM2 is preferred as it handles clustering, monitoring, and zero-downtime reloads.

---

### Q16: Worker Threads vs Cluster vs Child Processes?

**Answer:**
- **Worker Threads:** Run JavaScript in parallel within the same process. Share memory via SharedArrayBuffer. Best for CPU-intensive computation (e.g., image processing, heavy calculations). Lower overhead than processes.
- **Cluster:** Forks multiple copies of your Node.js app as separate processes. Each has its own memory and event loop. They share the server port. Best for scaling HTTP servers across CPU cores.
- **Child Processes:** Run any command or script as a separate process. Have stdin/stdout/stderr streams. `fork()` creates a Node.js child process with an IPC channel. Best for running external commands or isolated Node.js scripts.

---

### Q17: How does connection pooling work?

**Answer:** Instead of opening a new database connection for every request (expensive), a pool maintains a set of reusable connections. When a request needs a database query, it borrows a connection from the pool. After the query completes, the connection is returned to the pool (not closed). This reduces the overhead of TCP handshakes, SSL negotiation, and authentication. Key settings: `max` (maximum connections), `min` (minimum idle connections), `idleTimeoutMillis` (when to close idle connections).

---

### Q18: Explain the difference between `res.send()` and `res.json()`.

**Answer:** `res.json()` always sets `Content-Type: application/json`, converts the argument to JSON using `JSON.stringify()`, and handles non-object types (null, undefined, boolean). `res.send()` auto-detects content type: strings become `text/html`, buffers become `application/octet-stream`, objects/arrays become JSON. For APIs, always use `res.json()` for clarity and consistency.

---

### Q19: What is backpressure in Streams?

**Answer:** Backpressure occurs when data is being written faster than it can be consumed. For example, reading from a fast SSD but writing to a slow network. Without handling backpressure, the internal buffer grows, consuming excessive memory. The `pipe()` method handles backpressure automatically: when the writable stream's buffer is full, the readable stream pauses. When the buffer drains, reading resumes. When writing manually, check the return value of `write()` and wait for the `drain` event if it returns `false`.

---

### Q20: How do you implement graceful shutdown?

**Answer:** (1) Listen for `SIGTERM`/`SIGINT` signals. (2) Stop accepting new connections by calling `server.close()`. (3) Wait for in-flight requests to complete. (4) Close database connections and flush logs. (5) Set a timeout to force exit if cleanup takes too long. This prevents dropping active connections during deployments.

---

### Q21: What is `express.Router()` and why use it?

**Answer:** `express.Router()` creates a modular, mountable route handler. It is a mini-app that only handles middleware and routes. Benefits: (1) Code organization - separate route files by resource. (2) Route-specific middleware. (3) Composable - mount multiple routers at different paths. (4) Testable - routers can be tested in isolation.

---

### Q22: Explain the event-driven architecture advantages and disadvantages.

**Answer:**
- **Advantages:** High throughput for I/O-bound tasks, efficient memory usage (no thread per connection), simpler concurrency model (no locks/semaphores), natural fit for real-time applications.
- **Disadvantages:** CPU-intensive tasks block the event loop, callback/promise complexity, harder debugging (stack traces across async boundaries), not ideal for compute-heavy applications without Worker Threads.

---

### Q23: What is `libuv` and what role does it play?

**Answer:** libuv is a C library that provides Node.js with its event loop, async I/O, thread pool, and cross-platform abstractions. It handles file system operations, DNS resolution, network operations, child processes, and signal handling. The default thread pool has 4 threads (configurable via `UV_THREADPOOL_SIZE`). File system operations and DNS lookups use the thread pool; network I/O uses OS-level async mechanisms (epoll on Linux, kqueue on macOS, IOCP on Windows).

---

### Q24: How do you prevent memory leaks in Node.js?

**Answer:** (1) Avoid global variables holding references to large objects. (2) Remove event listeners when they are no longer needed. (3) Close streams, database connections, and timers properly. (4) Be careful with closures that capture large scopes. (5) Use WeakMap/WeakSet for caches that should be garbage-collected. (6) Monitor memory with `process.memoryUsage()` and heap snapshots. (7) Set `maxListeners` on EventEmitters. (8) Avoid accumulating data in arrays/objects over time.

---

### Q25: What is the difference between `200 OK` and `201 Created`?

**Answer:** `200 OK` indicates a successful request (used for GET, PUT, PATCH, DELETE). `201 Created` specifically indicates that a new resource has been created (used for POST or PUT when creating). A `201` response should include a `Location` header pointing to the new resource and the created resource in the body.

---

### Q26: Explain cursor-based pagination vs offset-based.

**Answer:** Offset-based uses `skip` and `limit` (like SQL OFFSET). Simple to implement but slow on large datasets (DB must scan and skip rows) and inconsistent when data changes between pages. Cursor-based uses an opaque cursor (encoded last-seen ID + sort value) and fetches items after that point using indexed queries. Faster, consistent, but cannot jump to arbitrary pages. Use cursor-based for large/real-time datasets (feeds, timelines), offset for small/static datasets with page navigation needs.

---

### Q27: How do you handle environment variables in Node.js?

**Answer:** (1) Use `dotenv` package to load `.env` files in development. (2) Access via `process.env.VARIABLE_NAME`. (3) Never commit `.env` files (add to `.gitignore`). (4) Validate required variables at startup (fail fast). (5) In production, set variables through the deployment platform (Docker, PM2, cloud service). (6) Use different `.env` files for different environments (`.env.development`, `.env.production`).

```javascript
require('dotenv').config();

const requiredVars = ['DATABASE_URL', 'JWT_SECRET', 'PORT'];
for (const varName of requiredVars) {
  if (!process.env[varName]) {
    throw new Error(`Missing required environment variable: ${varName}`);
  }
}
```

---

### Q28: What is the purpose of `express.json()` and `express.urlencoded()`?

**Answer:** `express.json()` parses incoming requests with JSON payloads (`Content-Type: application/json`). `express.urlencoded({ extended: true })` parses URL-encoded form data (`Content-Type: application/x-www-form-urlencoded`). The `extended: true` option uses the `qs` library (supports nested objects); `extended: false` uses the `querystring` library (flat key-value pairs). Without these middlewares, `req.body` is `undefined`.

---

### Q29: How would you implement API versioning?

**Answer:** Four approaches: (1) **URI path** (`/api/v1/users`) - most common, explicit, easy to cache. (2) **Query parameter** (`/api/users?version=1`) - simple but pollutes query string. (3) **Custom header** (`API-Version: 1`) - clean URL but less discoverable. (4) **Accept header** (`Accept: application/vnd.myapi.v1+json`) - RESTful but complex. URI path versioning is recommended for most cases due to simplicity and clarity.

---

### Q30: What is Socket.io and how does it differ from raw WebSockets?

**Answer:** Socket.io is a library that enables real-time bidirectional communication. Unlike raw WebSockets, it provides: (1) Automatic reconnection with exponential backoff. (2) Fallback to HTTP long-polling if WebSockets are not available. (3) Room/namespace support for organizing connections. (4) Built-in event system with acknowledgments. (5) Binary support. (6) Multiplexing via namespaces. The tradeoff is that Socket.io clients can only connect to Socket.io servers (not standard WebSocket servers) because it uses its own protocol on top of WebSocket.

---

### Q31: How does `helmet()` improve security?

**Answer:** Helmet sets HTTP headers that mitigate common web vulnerabilities: (1) `Content-Security-Policy` - prevents XSS by controlling which resources can load. (2) `X-Frame-Options: SAMEORIGIN` - prevents clickjacking. (3) `Strict-Transport-Security` - forces HTTPS. (4) `X-Content-Type-Options: nosniff` - prevents MIME type sniffing. (5) Removes `X-Powered-By` header (hides that you use Express). (6) `Referrer-Policy` - controls referrer information. It is a quick win for any Express app.

---

### Q32: What happens if you do not call `next()` in middleware?

**Answer:** The request hangs. The client will eventually receive a timeout error. The request-response cycle is not terminated, and no further middleware or route handlers execute. You must either call `next()` to continue the chain, send a response (`res.send()`, `res.json()`, etc.), or call `next(err)` to trigger the error handler.

---

### Q33: Explain the difference between `process.env.NODE_ENV` values.

**Answer:** `NODE_ENV` is a convention (not built into Node) used by many frameworks: (1) `development` - verbose logging, detailed error messages, no caching, source maps. (2) `production` - minimal logging, generic error messages, caching enabled, optimized code. (3) `test` - test database, mocked services, no logging. Express checks `NODE_ENV` internally; setting it to `production` enables view caching and less verbose error output. Never rely solely on this variable for security; treat it as a configuration hint.

---

## 9. Coding Challenges

### Challenge 1: Build a Custom Middleware

Build a request logging and timing middleware.

```javascript
function requestLogger(options = {}) {
  const {
    includeBody = false,
    includeHeaders = false,
    slowThreshold = 1000, // ms
    logger = console,
  } = options;

  return (req, res, next) => {
    const start = process.hrtime.bigint();
    const requestId = require('crypto').randomUUID();

    // Attach request ID
    req.requestId = requestId;
    res.setHeader('X-Request-Id', requestId);

    // Capture response
    const originalEnd = res.end;
    let responseBody = '';

    res.end = function (chunk, encoding) {
      if (chunk) {
        responseBody = chunk.toString();
      }
      res.end = originalEnd;
      res.end(chunk, encoding);

      // Calculate duration
      const duration = Number(process.hrtime.bigint() - start) / 1e6; // ms

      const logData = {
        requestId,
        method: req.method,
        url: req.originalUrl,
        status: res.statusCode,
        duration: `${duration.toFixed(2)}ms`,
        ip: req.ip,
        userAgent: req.get('User-Agent'),
      };

      if (includeHeaders) {
        logData.headers = req.headers;
      }

      if (includeBody && req.body && Object.keys(req.body).length > 0) {
        // Redact sensitive fields
        const sanitizedBody = { ...req.body };
        const sensitiveFields = ['password', 'token', 'secret', 'creditCard'];
        for (const field of sensitiveFields) {
          if (sanitizedBody[field]) {
            sanitizedBody[field] = '[REDACTED]';
          }
        }
        logData.body = sanitizedBody;
      }

      // Log level based on status and duration
      if (res.statusCode >= 500) {
        logger.error('Request failed', logData);
      } else if (res.statusCode >= 400) {
        logger.warn('Client error', logData);
      } else if (duration > slowThreshold) {
        logger.warn('Slow request', logData);
      } else {
        logger.info('Request completed', logData);
      }
    };

    next();
  };
}

// Usage
const app = require('express')();
app.use(express.json());
app.use(requestLogger({
  includeBody: true,
  slowThreshold: 500,
}));
```

---

### Challenge 2: Implement a Rate Limiter

Build a sliding window rate limiter from scratch.

```javascript
class SlidingWindowRateLimiter {
  constructor(options = {}) {
    this.windowMs = options.windowMs || 60 * 1000; // 1 minute
    this.maxRequests = options.maxRequests || 100;
    this.message = options.message || 'Too many requests';
    this.keyGenerator = options.keyGenerator || ((req) => req.ip);
    this.store = new Map(); // In production, use Redis

    // Clean up expired entries every minute
    this.cleanupInterval = setInterval(() => {
      this._cleanup();
    }, 60 * 1000);
  }

  _cleanup() {
    const now = Date.now();
    for (const [key, timestamps] of this.store) {
      const filtered = timestamps.filter(t => now - t < this.windowMs);
      if (filtered.length === 0) {
        this.store.delete(key);
      } else {
        this.store.set(key, filtered);
      }
    }
  }

  middleware() {
    return (req, res, next) => {
      const key = this.keyGenerator(req);
      const now = Date.now();

      // Get existing timestamps for this key
      let timestamps = this.store.get(key) || [];

      // Remove timestamps outside the window
      timestamps = timestamps.filter(t => now - t < this.windowMs);

      if (timestamps.length >= this.maxRequests) {
        // Calculate retry-after
        const oldestInWindow = timestamps[0];
        const retryAfter = Math.ceil((oldestInWindow + this.windowMs - now) / 1000);

        res.set('Retry-After', String(retryAfter));
        res.set('X-RateLimit-Limit', String(this.maxRequests));
        res.set('X-RateLimit-Remaining', '0');
        res.set('X-RateLimit-Reset', new Date(oldestInWindow + this.windowMs).toISOString());

        return res.status(429).json({
          error: this.message,
          retryAfter,
        });
      }

      // Record this request
      timestamps.push(now);
      this.store.set(key, timestamps);

      // Set rate limit headers
      res.set('X-RateLimit-Limit', String(this.maxRequests));
      res.set('X-RateLimit-Remaining', String(this.maxRequests - timestamps.length));

      next();
    };
  }

  destroy() {
    clearInterval(this.cleanupInterval);
    this.store.clear();
  }
}

// Redis-backed version for production
class RedisRateLimiter {
  constructor(redisClient, options = {}) {
    this.redis = redisClient;
    this.windowMs = options.windowMs || 60 * 1000;
    this.maxRequests = options.maxRequests || 100;
    this.keyPrefix = options.keyPrefix || 'rl:';
  }

  middleware() {
    return async (req, res, next) => {
      const key = `${this.keyPrefix}${req.ip}`;
      const now = Date.now();
      const windowStart = now - this.windowMs;

      try {
        // Atomic operation using Redis sorted set
        const multi = this.redis.multi();
        multi.zRemRangeByScore(key, 0, windowStart);  // Remove old entries
        multi.zAdd(key, { score: now, value: `${now}` }); // Add current request
        multi.zCard(key);                                  // Count requests in window
        multi.pExpire(key, this.windowMs);                 // Set TTL

        const results = await multi.exec();
        const requestCount = results[2]; // zCard result

        res.set('X-RateLimit-Limit', String(this.maxRequests));
        res.set('X-RateLimit-Remaining', String(Math.max(0, this.maxRequests - requestCount)));

        if (requestCount > this.maxRequests) {
          return res.status(429).json({ error: 'Too many requests' });
        }

        next();
      } catch (err) {
        // Fail open - allow request if Redis is down
        console.error('Rate limiter error:', err);
        next();
      }
    };
  }
}

// Usage
const limiter = new SlidingWindowRateLimiter({
  windowMs: 15 * 60 * 1000, // 15 minutes
  maxRequests: 100,
  keyGenerator: (req) => req.user?.userId || req.ip,
});

app.use('/api', limiter.middleware());
```

---

### Challenge 3: Create JWT Auth Flow

Complete JWT authentication system with registration, login, refresh, and protected routes.

```javascript
const express = require('express');
const jwt = require('jsonwebtoken');
const bcrypt = require('bcrypt');
const crypto = require('crypto');

const app = express();
app.use(express.json());

// In-memory stores (use a real database in production)
const users = [];
const refreshTokens = new Map(); // tokenHash -> { userId, expiresAt }

const ACCESS_SECRET = 'your-access-secret-change-in-production';
const REFRESH_SECRET = 'your-refresh-secret-change-in-production';

// ──────────────────────────────────────────
// Helper Functions
// ──────────────────────────────────────────

function generateTokens(user) {
  const accessToken = jwt.sign(
    { userId: user.id, email: user.email, role: user.role },
    ACCESS_SECRET,
    { expiresIn: '15m' }
  );

  const refreshToken = jwt.sign(
    { userId: user.id, tokenId: crypto.randomUUID() },
    REFRESH_SECRET,
    { expiresIn: '7d' }
  );

  // Store hashed refresh token
  const tokenHash = crypto.createHash('sha256').update(refreshToken).digest('hex');
  refreshTokens.set(tokenHash, {
    userId: user.id,
    expiresAt: Date.now() + 7 * 24 * 60 * 60 * 1000,
  });

  return { accessToken, refreshToken };
}

function authenticate(req, res, next) {
  const authHeader = req.headers.authorization;
  if (!authHeader?.startsWith('Bearer ')) {
    return res.status(401).json({ error: 'Access token required' });
  }

  try {
    const token = authHeader.split(' ')[1];
    req.user = jwt.verify(token, ACCESS_SECRET);
    next();
  } catch (err) {
    const message = err.name === 'TokenExpiredError' ? 'Token expired' : 'Invalid token';
    return res.status(401).json({ error: message });
  }
}

function authorize(...roles) {
  return (req, res, next) => {
    if (!roles.includes(req.user.role)) {
      return res.status(403).json({ error: 'Insufficient permissions' });
    }
    next();
  };
}

// ──────────────────────────────────────────
// Routes
// ──────────────────────────────────────────

// Register
app.post('/api/auth/register', async (req, res) => {
  try {
    const { name, email, password } = req.body;

    // Validation
    if (!name || !email || !password) {
      return res.status(400).json({ error: 'Name, email, and password are required' });
    }

    if (password.length < 8) {
      return res.status(400).json({ error: 'Password must be at least 8 characters' });
    }

    // Check if user exists
    if (users.find(u => u.email === email)) {
      return res.status(409).json({ error: 'Email already registered' });
    }

    // Hash password and create user
    const hashedPassword = await bcrypt.hash(password, 12);
    const user = {
      id: crypto.randomUUID(),
      name,
      email,
      password: hashedPassword,
      role: 'user',
      createdAt: new Date().toISOString(),
    };
    users.push(user);

    // Generate tokens
    const tokens = generateTokens(user);

    res.status(201).json({
      message: 'Registration successful',
      user: { id: user.id, name: user.name, email: user.email, role: user.role },
      accessToken: tokens.accessToken,
      refreshToken: tokens.refreshToken,
    });
  } catch (err) {
    res.status(500).json({ error: 'Registration failed' });
  }
});

// Login
app.post('/api/auth/login', async (req, res) => {
  try {
    const { email, password } = req.body;

    const user = users.find(u => u.email === email);
    if (!user) {
      return res.status(401).json({ error: 'Invalid credentials' });
    }

    const isMatch = await bcrypt.compare(password, user.password);
    if (!isMatch) {
      return res.status(401).json({ error: 'Invalid credentials' });
    }

    const tokens = generateTokens(user);

    res.json({
      message: 'Login successful',
      user: { id: user.id, name: user.name, email: user.email, role: user.role },
      accessToken: tokens.accessToken,
      refreshToken: tokens.refreshToken,
    });
  } catch (err) {
    res.status(500).json({ error: 'Login failed' });
  }
});

// Refresh Token
app.post('/api/auth/refresh', (req, res) => {
  const { refreshToken } = req.body;
  if (!refreshToken) {
    return res.status(401).json({ error: 'Refresh token required' });
  }

  try {
    const decoded = jwt.verify(refreshToken, REFRESH_SECRET);
    const tokenHash = crypto.createHash('sha256').update(refreshToken).digest('hex');

    const stored = refreshTokens.get(tokenHash);
    if (!stored) {
      // Token reuse detected - revoke all tokens for this user
      for (const [hash, data] of refreshTokens) {
        if (data.userId === decoded.userId) {
          refreshTokens.delete(hash);
        }
      }
      return res.status(401).json({ error: 'Token reuse detected. Please login again.' });
    }

    // Delete used token (rotation)
    refreshTokens.delete(tokenHash);

    const user = users.find(u => u.id === decoded.userId);
    if (!user) {
      return res.status(401).json({ error: 'User not found' });
    }

    const tokens = generateTokens(user);

    res.json({
      accessToken: tokens.accessToken,
      refreshToken: tokens.refreshToken,
    });
  } catch (err) {
    return res.status(401).json({ error: 'Invalid refresh token' });
  }
});

// Logout
app.post('/api/auth/logout', authenticate, (req, res) => {
  const { refreshToken } = req.body;

  if (refreshToken) {
    const tokenHash = crypto.createHash('sha256').update(refreshToken).digest('hex');
    refreshTokens.delete(tokenHash);
  }

  res.json({ message: 'Logged out successfully' });
});

// Protected route
app.get('/api/profile', authenticate, (req, res) => {
  const user = users.find(u => u.id === req.user.userId);
  res.json({
    id: user.id,
    name: user.name,
    email: user.email,
    role: user.role,
  });
});

// Admin-only route
app.get('/api/admin/users', authenticate, authorize('admin'), (req, res) => {
  res.json(users.map(u => ({
    id: u.id,
    name: u.name,
    email: u.email,
    role: u.role,
    createdAt: u.createdAt,
  })));
});

app.listen(3000, () => console.log('Server running on port 3000'));
```

---

### Challenge 4: Build a File Upload API

```javascript
const express = require('express');
const multer = require('multer');
const path = require('path');
const crypto = require('crypto');
const fs = require('fs').promises;

const app = express();

// ──────────────────────────────────────────
// Multer Configuration
// ──────────────────────────────────────────

const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    const uploadDir = path.join(__dirname, 'uploads');
    cb(null, uploadDir);
  },
  filename: (req, file, cb) => {
    // Generate unique filename
    const uniqueSuffix = crypto.randomBytes(16).toString('hex');
    const ext = path.extname(file.originalname).toLowerCase();
    cb(null, `${uniqueSuffix}${ext}`);
  },
});

const fileFilter = (req, file, cb) => {
  // Allow only specific file types
  const allowedTypes = {
    'image/jpeg': ['.jpg', '.jpeg'],
    'image/png': ['.png'],
    'image/gif': ['.gif'],
    'image/webp': ['.webp'],
    'application/pdf': ['.pdf'],
  };

  const ext = path.extname(file.originalname).toLowerCase();
  const allowedExts = allowedTypes[file.mimetype];

  if (allowedExts && allowedExts.includes(ext)) {
    cb(null, true);
  } else {
    cb(new Error(`File type not allowed. Allowed: ${Object.keys(allowedTypes).join(', ')}`), false);
  }
};

const upload = multer({
  storage,
  fileFilter,
  limits: {
    fileSize: 5 * 1024 * 1024, // 5MB
    files: 5,                   // Max 5 files
  },
});

// Ensure upload directory exists
(async () => {
  const uploadDir = path.join(__dirname, 'uploads');
  try {
    await fs.access(uploadDir);
  } catch {
    await fs.mkdir(uploadDir, { recursive: true });
  }
})();

// ──────────────────────────────────────────
// Routes
// ──────────────────────────────────────────

// Single file upload
app.post('/api/upload/single', (req, res) => {
  upload.single('file')(req, res, (err) => {
    if (err instanceof multer.MulterError) {
      if (err.code === 'LIMIT_FILE_SIZE') {
        return res.status(400).json({ error: 'File too large. Maximum 5MB allowed.' });
      }
      return res.status(400).json({ error: err.message });
    }
    if (err) {
      return res.status(400).json({ error: err.message });
    }
    if (!req.file) {
      return res.status(400).json({ error: 'No file provided' });
    }

    res.status(201).json({
      message: 'File uploaded successfully',
      file: {
        filename: req.file.filename,
        originalName: req.file.originalname,
        size: req.file.size,
        mimeType: req.file.mimetype,
        url: `/uploads/${req.file.filename}`,
      },
    });
  });
});

// Multiple file upload
app.post('/api/upload/multiple', (req, res) => {
  upload.array('files', 5)(req, res, (err) => {
    if (err instanceof multer.MulterError) {
      if (err.code === 'LIMIT_FILE_COUNT') {
        return res.status(400).json({ error: 'Too many files. Maximum 5 allowed.' });
      }
      if (err.code === 'LIMIT_FILE_SIZE') {
        return res.status(400).json({ error: 'File too large. Maximum 5MB per file.' });
      }
      return res.status(400).json({ error: err.message });
    }
    if (err) {
      return res.status(400).json({ error: err.message });
    }
    if (!req.files || req.files.length === 0) {
      return res.status(400).json({ error: 'No files provided' });
    }

    const files = req.files.map(file => ({
      filename: file.filename,
      originalName: file.originalname,
      size: file.size,
      mimeType: file.mimetype,
      url: `/uploads/${file.filename}`,
    }));

    res.status(201).json({
      message: `${files.length} file(s) uploaded successfully`,
      files,
    });
  });
});

// Multiple fields with different file types
app.post('/api/upload/profile',
  upload.fields([
    { name: 'avatar', maxCount: 1 },
    { name: 'documents', maxCount: 3 },
  ]),
  (req, res) => {
    const avatar = req.files['avatar']?.[0];
    const documents = req.files['documents'] || [];

    res.status(201).json({
      avatar: avatar ? {
        filename: avatar.filename,
        url: `/uploads/${avatar.filename}`,
      } : null,
      documents: documents.map(doc => ({
        filename: doc.filename,
        originalName: doc.originalname,
        url: `/uploads/${doc.filename}`,
      })),
    });
  }
);

// Delete a file
app.delete('/api/upload/:filename', async (req, res) => {
  const filePath = path.join(__dirname, 'uploads', req.params.filename);

  try {
    await fs.access(filePath);
    await fs.unlink(filePath);
    res.json({ message: 'File deleted successfully' });
  } catch (err) {
    if (err.code === 'ENOENT') {
      return res.status(404).json({ error: 'File not found' });
    }
    res.status(500).json({ error: 'Failed to delete file' });
  }
});

// Stream large file upload (without multer, for very large files)
app.post('/api/upload/stream', (req, res) => {
  const contentType = req.headers['content-type'];
  const filename = `${crypto.randomBytes(16).toString('hex')}${path.extname(req.headers['x-filename'] || '.bin')}`;
  const filePath = path.join(__dirname, 'uploads', filename);

  const writeStream = require('fs').createWriteStream(filePath);
  let uploadedBytes = 0;
  const maxSize = 50 * 1024 * 1024; // 50MB for streaming

  req.on('data', (chunk) => {
    uploadedBytes += chunk.length;
    if (uploadedBytes > maxSize) {
      writeStream.destroy();
      require('fs').unlinkSync(filePath);
      return res.status(413).json({ error: 'File too large' });
    }
  });

  req.pipe(writeStream);

  writeStream.on('finish', () => {
    res.status(201).json({
      filename,
      size: uploadedBytes,
      url: `/uploads/${filename}`,
    });
  });

  writeStream.on('error', (err) => {
    res.status(500).json({ error: 'Upload failed' });
  });
});

// Serve uploaded files
app.use('/uploads', express.static(path.join(__dirname, 'uploads')));

app.listen(3000, () => console.log('Server running on port 3000'));
```

---

### Challenge 5: Implement a Caching Middleware

Build a flexible caching middleware with cache invalidation, TTL, and cache key customization.

```javascript
const crypto = require('crypto');

class CacheManager {
  constructor(options = {}) {
    this.store = new Map();
    this.defaultTTL = options.defaultTTL || 300; // 5 minutes
    this.maxEntries = options.maxEntries || 1000;
    this.hits = 0;
    this.misses = 0;

    // Periodic cleanup
    this.cleanupTimer = setInterval(() => this._evictExpired(), 60000);
  }

  get(key) {
    const entry = this.store.get(key);
    if (!entry) {
      this.misses++;
      return null;
    }

    if (Date.now() > entry.expiresAt) {
      this.store.delete(key);
      this.misses++;
      return null;
    }

    this.hits++;
    entry.lastAccessed = Date.now();
    return entry.data;
  }

  set(key, data, ttl) {
    // Evict if at capacity (LRU)
    if (this.store.size >= this.maxEntries) {
      this._evictLRU();
    }

    this.store.set(key, {
      data,
      expiresAt: Date.now() + (ttl || this.defaultTTL) * 1000,
      lastAccessed: Date.now(),
      createdAt: Date.now(),
    });
  }

  invalidate(pattern) {
    if (typeof pattern === 'string') {
      // Exact match
      this.store.delete(pattern);
    } else if (pattern instanceof RegExp) {
      // Pattern match
      for (const key of this.store.keys()) {
        if (pattern.test(key)) {
          this.store.delete(key);
        }
      }
    }
  }

  invalidateByTag(tag) {
    for (const [key, entry] of this.store) {
      if (entry.tags && entry.tags.includes(tag)) {
        this.store.delete(key);
      }
    }
  }

  clear() {
    this.store.clear();
  }

  getStats() {
    const total = this.hits + this.misses;
    return {
      hits: this.hits,
      misses: this.misses,
      hitRate: total > 0 ? ((this.hits / total) * 100).toFixed(2) + '%' : '0%',
      entries: this.store.size,
      maxEntries: this.maxEntries,
    };
  }

  _evictExpired() {
    const now = Date.now();
    for (const [key, entry] of this.store) {
      if (now > entry.expiresAt) {
        this.store.delete(key);
      }
    }
  }

  _evictLRU() {
    let oldestKey = null;
    let oldestAccess = Infinity;

    for (const [key, entry] of this.store) {
      if (entry.lastAccessed < oldestAccess) {
        oldestAccess = entry.lastAccessed;
        oldestKey = key;
      }
    }

    if (oldestKey) {
      this.store.delete(oldestKey);
    }
  }

  destroy() {
    clearInterval(this.cleanupTimer);
    this.store.clear();
  }
}

// ──────────────────────────────────────────
// Middleware Factory
// ──────────────────────────────────────────

function createCacheMiddleware(cacheManager, options = {}) {
  const {
    ttl = 300,
    keyGenerator = null,
    condition = null,       // Function to determine if response should be cached
    tags = null,            // Function to generate cache tags
    onHit = null,           // Callback on cache hit
    onMiss = null,          // Callback on cache miss
  } = options;

  return (req, res, next) => {
    // Only cache GET requests
    if (req.method !== 'GET') return next();

    // Generate cache key
    const cacheKey = keyGenerator
      ? keyGenerator(req)
      : `${req.originalUrl}`;

    // Check cache
    const cached = cacheManager.get(cacheKey);

    if (cached) {
      if (onHit) onHit(cacheKey, req);
      res.set('X-Cache', 'HIT');
      res.set('X-Cache-Key', cacheKey);
      return res.status(cached.statusCode).json(cached.body);
    }

    if (onMiss) onMiss(cacheKey, req);
    res.set('X-Cache', 'MISS');

    // Intercept res.json to cache the response
    const originalJson = res.json.bind(res);
    res.json = function (body) {
      // Only cache successful responses
      const shouldCache = condition
        ? condition(req, res, body)
        : res.statusCode >= 200 && res.statusCode < 300;

      if (shouldCache) {
        const entry = {
          statusCode: res.statusCode,
          body,
        };

        if (tags) {
          entry.tags = tags(req, body);
        }

        cacheManager.set(cacheKey, entry, ttl);
      }

      return originalJson(body);
    };

    next();
  };
}

// ──────────────────────────────────────────
// Usage Example
// ──────────────────────────────────────────

const express = require('express');
const app = express();

const cache = new CacheManager({
  defaultTTL: 300,
  maxEntries: 5000,
});

// Cache all GET /api/products requests for 10 minutes
app.get('/api/products',
  createCacheMiddleware(cache, {
    ttl: 600,
    tags: (req) => ['products'],
  }),
  async (req, res) => {
    // Simulate DB query
    const products = [
      { id: 1, name: 'Laptop', price: 999 },
      { id: 2, name: 'Phone', price: 599 },
    ];
    res.json({ data: products });
  }
);

// Cache individual product with custom key
app.get('/api/products/:id',
  createCacheMiddleware(cache, {
    ttl: 300,
    keyGenerator: (req) => `product:${req.params.id}`,
    tags: (req) => ['products', `product:${req.params.id}`],
  }),
  async (req, res) => {
    const product = { id: req.params.id, name: 'Laptop', price: 999 };
    res.json({ data: product });
  }
);

// Invalidate cache when data changes
app.post('/api/products', async (req, res) => {
  // Create product...
  const product = { id: 3, name: req.body.name };

  // Invalidate product list cache
  cache.invalidateByTag('products');

  res.status(201).json({ data: product });
});

app.put('/api/products/:id', async (req, res) => {
  // Update product...

  // Invalidate specific product and list
  cache.invalidateByTag(`product:${req.params.id}`);
  cache.invalidate(/^\/api\/products\?/); // Invalidate list queries

  res.json({ data: { id: req.params.id, ...req.body } });
});

// Cache stats endpoint
app.get('/api/cache/stats', (req, res) => {
  res.json(cache.getStats());
});

// Flush cache
app.post('/api/cache/flush', (req, res) => {
  cache.clear();
  res.json({ message: 'Cache flushed' });
});

app.listen(3000, () => console.log('Server running on port 3000'));
```

---

## Quick Reference: Package Cheat Sheet

| Purpose | Package |
|---------|---------|
| Web framework | `express` |
| Validation | `joi`, `express-validator` |
| Auth | `jsonwebtoken`, `passport`, `bcrypt` |
| Security | `helmet`, `cors`, `express-rate-limit`, `express-mongo-sanitize` |
| Database | `mongoose`, `pg`, `knex`, `prisma`, `sequelize` |
| Caching | `ioredis`, `node-cache` |
| Logging | `winston`, `morgan`, `pino` |
| File upload | `multer` |
| Real-time | `socket.io`, `ws` |
| Process management | `pm2` |
| Testing | `jest`, `mocha`, `supertest` |
| API docs | `swagger-jsdoc`, `swagger-ui-express` |
| Compression | `compression` |
| Session | `express-session`, `connect-redis` |
| HTTP client | `axios`, `node-fetch` |
| Env config | `dotenv` |

---

*End of Chapter 3: Node.js & Express.js Interview Preparation*
