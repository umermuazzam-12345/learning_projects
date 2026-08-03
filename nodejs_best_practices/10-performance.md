# 10 — Performance & Scalability

A Node.js app that works for 10 users might collapse at 10,000. This section covers the patterns and tools that keep your app fast under load.

---

## Understanding the Event Loop

Node.js is **single-threaded**. One CPU core runs your JavaScript. If you block it, EVERY request waits.

```
            ┌───────────────────────┐
         ┌─>│       timers          │  (setTimeout, setInterval callbacks)
         │  └──────────┬────────────┘
         │  ┌──────────┴────────────┐
         │  │    pending callbacks   │  (I/O callbacks deferred to next loop)
         │  └──────────┬────────────┘
         │  ┌──────────┴────────────┐
         │  │       poll             │  (retrieve new I/O events; execute callbacks)
         │  └──────────┬────────────┘
         │  ┌──────────┴────────────┐
         │  │       check            │  (setImmediate callbacks)
         │  └──────────┬────────────┘
         │  ┌──────────┴────────────┐
         └──│    close callbacks     │  (socket.on('close'))
            └───────────────────────┘
```

**Golden rule**: Never block the event loop. Any synchronous operation that takes more than a few milliseconds is a performance killer.

---

## Things That Block the Event Loop

```js
// BAD — Synchronous file read blocks the entire server
const data = fs.readFileSync('/large-file.json');

// GOOD — Async file read, event loop stays free
const data = await fs.promises.readFile('/large-file.json');

// BAD — CPU-heavy computation in the main thread
const hash = crypto.pbkryptSync(password, salt, 100000); // blocks for ~100ms

// BAD — Giant JSON parsing
const data = JSON.parse(hugeString); // blocks if string is huge

// BAD — Complex regex on long strings
const result = /^(a+)+$/.test(longString); // catastrophic backtracking
```

### Solutions for CPU-Heavy Work

```js
// Option 1: Worker Threads (built-in)
const { Worker } = require('worker_threads');

const runHeavyTask = (data) => {
  return new Promise((resolve, reject) => {
    const worker = new Worker('./src/workers/heavy-task.js', {
      workerData: data,
    });
    worker.on('message', resolve);
    worker.on('error', reject);
  });
};

// Option 2: Child Process
const { fork } = require('child_process');

const child = fork('./src/workers/heavy-task.js');
child.send({ data: 'process this' });
child.on('message', (result) => {
  console.log('Result:', result);
});
```

---

## Caching with Redis

The fastest database query is the one you don't make. Cache frequently accessed data.

```bash
npm install ioredis
```

### `src/config/redis.js`

```js
const Redis = require('ioredis');
const config = require('./index');
const logger = require('../utils/logger');

const redis = new Redis({
  host: config.redis.host || 'localhost',
  port: config.redis.port || 6379,
  maxRetriesPerRequest: 3,
});

redis.on('connect', () => logger.info('Redis connected'));
redis.on('error', (err) => logger.error('Redis error:', err));

module.exports = redis;
```

### Caching Pattern in Services

```js
const redis = require('../config/redis');

const getProductById = async (productId) => {
  // 1. Check cache first
  const cached = await redis.get(`product:${productId}`);
  if (cached) {
    return JSON.parse(cached);
  }

  // 2. Cache miss — fetch from database
  const product = await Product.findById(productId);
  if (!product) {
    throw new ApiError(404, 'Product not found');
  }

  // 3. Store in cache with expiry (1 hour)
  await redis.set(`product:${productId}`, JSON.stringify(product), 'EX', 3600);

  return product;
};

// Invalidate cache when product is updated
const updateProduct = async (productId, data) => {
  const product = await Product.findByIdAndUpdate(productId, data, { new: true });

  // Delete cached version so next read gets fresh data
  await redis.del(`product:${productId}`);

  return product;
};
```

### Cache-Aside Pattern (most common)

```
Request → Check Cache → HIT? → Return cached data
                      → MISS? → Query DB → Store in cache → Return data
```

### What to Cache

| Good Candidates | Bad Candidates |
|----------------|----------------|
| Product listings | User sessions (use Redis for this separately) |
| Category lists | Real-time data (stock prices) |
| User profiles | Data that changes every request |
| API responses | Very large datasets |
| Configuration | Sensitive data |

---

## Clustering — Using All CPU Cores

Node.js is single-threaded, but your server likely has 4-16 cores. Use clustering to run multiple instances.

### `src/cluster.js`

```js
const cluster = require('cluster');
const os = require('os');
const logger = require('./utils/logger');

const numCPUs = os.cpus().length;

if (cluster.isPrimary) {
  logger.info(`Primary process ${process.pid} starting ${numCPUs} workers`);

  // Fork one worker per CPU core
  for (let i = 0; i < numCPUs; i++) {
    cluster.fork();
  }

  // Restart workers that crash
  cluster.on('exit', (worker, code, signal) => {
    logger.warn(`Worker ${worker.process.pid} died (${signal || code}). Restarting...`);
    cluster.fork();
  });
} else {
  // Workers run the Express app
  require('./server');
  logger.info(`Worker ${process.pid} started`);
}
```

**In practice**, use **PM2** instead of manual clustering (covered in Deployment section). PM2 handles clustering, restarts, and monitoring for you.

---

## Compression

Compress HTTP responses to reduce bandwidth:

```bash
npm install compression
```

```js
const compression = require('compression');

// Add before routes
app.use(
  compression({
    level: 6, // Compression level (1-9, 6 is a good balance)
    threshold: 1024, // Only compress responses larger than 1KB
    filter: (req, res) => {
      // Don't compress if client doesn't support it
      if (req.headers['x-no-compression']) return false;
      return compression.filter(req, res);
    },
  })
);
```

**In production**, let Nginx or your CDN handle compression instead — it's more efficient.

---

## Database Query Optimization

### 1. Select only needed fields

```js
// BAD — fetches all 20 fields including large ones
const users = await User.find();

// GOOD — only fetch what you need
const users = await User.find().select('name email avatar');
```

### 2. Use `lean()` for read-only queries

```js
// Normal query: returns full Mongoose documents (with methods, change tracking)
const users = await User.find().select('name email');

// lean(): returns plain JavaScript objects (2-5x faster, less memory)
const users = await User.find().select('name email').lean();
```

Use `lean()` when you don't need Mongoose features (save, methods, virtuals).

### 3. Avoid N+1 queries with `populate()`

```js
// BAD — N+1 problem: 1 query for orders + N queries for users
const orders = await Order.find();
for (const order of orders) {
  order.user = await User.findById(order.user); // one query per order!
}

// GOOD — Single populate: 1 query for orders + 1 query for all users
const orders = await Order.find().populate('user', 'name email');
```

### 4. Use aggregation for complex queries

```js
// Get top 5 products by total sales
const topProducts = await Order.aggregate([
  { $unwind: '$products' },
  {
    $group: {
      _id: '$products.product',
      totalSold: { $sum: '$products.quantity' },
      revenue: { $sum: { $multiply: ['$products.price', '$products.quantity'] } },
    },
  },
  { $sort: { totalSold: -1 } },
  { $limit: 5 },
  {
    $lookup: {
      from: 'products',
      localField: '_id',
      foreignField: '_id',
      as: 'product',
    },
  },
  { $unwind: '$product' },
]);
```

---

## Async Patterns — Promise.all for Parallel Operations

```js
// BAD — Sequential (waits for each one to complete before starting the next)
const user = await User.findById(userId);
const orders = await Order.find({ user: userId });
const reviews = await Review.find({ user: userId });
// Total time: sum of all three queries

// GOOD — Parallel (all three queries run at the same time)
const [user, orders, reviews] = await Promise.all([
  User.findById(userId),
  Order.find({ user: userId }),
  Review.find({ user: userId }),
]);
// Total time: max of the three queries (usually 3x faster)
```

Use `Promise.all` when operations are **independent** of each other.

Use `Promise.allSettled` when you want all results even if some fail:

```js
const results = await Promise.allSettled([
  emailService.sendWelcome(user),
  analyticsService.trackSignup(user),
  slackService.notifyTeam(user),
]);

// Check which ones failed
results.forEach((result, i) => {
  if (result.status === 'rejected') {
    logger.warn(`Operation ${i} failed:`, result.reason);
  }
});
```

---

## Memory Management

### Monitor memory usage

```js
// Log memory usage periodically
setInterval(() => {
  const usage = process.memoryUsage();
  logger.debug('Memory usage:', {
    rss: `${Math.round(usage.rss / 1024 / 1024)} MB`,       // Total allocated
    heapUsed: `${Math.round(usage.heapUsed / 1024 / 1024)} MB`, // Actual usage
    heapTotal: `${Math.round(usage.heapTotal / 1024 / 1024)} MB`,
  });
}, 60000); // Every minute
```

### Common memory leaks

```js
// LEAK — Array grows forever
const cache = [];
app.get('/data', (req, res) => {
  cache.push(expensiveData); // Never cleared!
});

// FIX — Use a bounded cache or TTL
const NodeCache = require('node-cache');
const cache = new NodeCache({ stdTTL: 600, maxKeys: 1000 });

// LEAK — Event listeners accumulate
emitter.on('data', handler); // Called in a loop without removal

// FIX — Remove listeners when done
emitter.removeListener('data', handler);
```

---

## Key Takeaways

1. **Never block the event loop** — use async I/O, offload CPU work to workers
2. **Cache hot data** — Redis for shared caches, in-memory for single-process
3. **Use `lean()` and `select()`** — don't fetch data you don't need
4. **Parallelize with `Promise.all`** — run independent operations concurrently
5. **Use clustering** — one process per CPU core (or let PM2 handle it)
6. **Monitor memory** — watch for leaks, set up alerts
