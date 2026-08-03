# Module 03 — MongoDB: Intermediate → Advanced

**Goal:** model for query patterns, write powerful aggregations, index correctly, use transactions.
**Time:** ~5 weeks · **Prereq:** Modules 00–02.

> Free, excellent companion: **MongoDB University** M001 → M121 → M320 (data modeling).

---

## Lesson 3.1 — Model for queries, not entities

The #1 mistake from SQL backgrounds: normalizing everything. In MongoDB you design around **how you read data**.

### Embed vs Reference

| Embed (nest the data) when… | Reference (store an id) when… |
|---|---|
| Data is read together | Data is read independently |
| One-to-few (comments on a post) | One-to-many/squillions (posts by a user) |
| Child has no life of its own | Child is a first-class entity |
| Updates to child are infrequent | Child changes often / is shared |

```js
// Embed: an order with its line items — always read together, bounded size
{
  _id, customerId, status: 'paid',
  items: [ { sku: 'A1', name: 'Mug', qty: 2, price: 9.99 } ],   // embedded
  total: 19.98
}

// Reference: a user's orders — unbounded, read separately
// users: { _id, name }
// orders: { _id, customerId /* ref */, total }
```

### Useful patterns
- **Extended reference**: copy the few fields you always need from the referenced doc (e.g. store `customerName` on the order) to avoid a lookup. Accept controlled duplication.
- **Computed**: store pre-aggregated values (`order.total`) instead of recomputing.
- **Bucket**: group time-series readings into hourly/daily buckets to reduce doc count.
- **Schema versioning**: add `schemaVersion` so you can migrate lazily.

> Rule: **"What runs on every page load?"** — make that one query, ideally one document.

---

## Lesson 3.2 — Aggregation framework

A pipeline of stages; each transforms the stream of documents.

```js
// Top 5 customers by total spend in 2026, with their name joined in
const result = await Order.aggregate([
  { $match: { createdAt: { $gte: new Date('2026-01-01') }, status: 'paid' } },
  { $group: { _id: '$customerId', spend: { $sum: '$total' }, orders: { $sum: 1 } } },
  { $sort: { spend: -1 } },
  { $limit: 5 },
  { $lookup: { from: 'users', localField: '_id', foreignField: '_id', as: 'customer' } },
  { $unwind: '$customer' },
  { $project: { _id: 0, customerId: '$_id', name: '$customer.name', spend: 1, orders: 1 } },
]);
```

Stages you must know:
- `$match` (filter — put it **first** to use indexes and reduce data early)
- `$group` (aggregate: `$sum`, `$avg`, `$max`, `$push`, `$addToSet`)
- `$project` / `$set` / `$unset` (reshape)
- `$lookup` (left join) + `$unwind` (flatten arrays)
- `$facet` (multiple pipelines in one pass — e.g. results + total count for pagination)
- `$bucket` / `$bucketAuto` (histograms), `$graphLookup` (recursive/hierarchical)
- `$merge` / `$out` (write results to a collection — materialized views)

```js
// $facet: paginated results AND the total count in a single query
const [out] = await Product.aggregate([
  { $match: { category: 'books' } },
  { $facet: {
      data: [ { $sort: { price: 1 } }, { $skip: 0 }, { $limit: 20 } ],
      meta: [ { $count: 'total' } ],
  }},
]);
// out.data, out.meta[0].total
```

---

## Lesson 3.3 — Indexing & the ESR rule

Without an index, MongoDB scans every document (`COLLSCAN`). Indexes are the single biggest performance lever.

### The ESR rule — order compound index keys as: **Equality → Sort → Range**

```js
// Query: find active users in a region, newest first, created this year
db.users.find({ status: 'active', region: 'EU', createdAt: { $gte: jan1 } })
        .sort({ createdAt: -1 })

// Correct compound index (E: status, region; S: createdAt; R handled by same sort key)
db.users.createIndex({ status: 1, region: 1, createdAt: -1 })
```

Index types: single, **compound**, multikey (arrays), text (`$text` search), geospatial (`2dsphere`), wildcard, **partial** (index a subset), **TTL** (auto-expire docs — sessions, OTPs).

```js
// TTL: delete sessions 1h after createdAt
db.sessions.createIndex({ createdAt: 1 }, { expireAfterSeconds: 3600 });
```

### Read the query plan

```js
db.users.find({ status: 'active', region: 'EU' }).explain('executionStats');
```
Look for:
- `stage: "IXSCAN"` good (used an index) vs `"COLLSCAN"` bad (scanned everything).
- `totalDocsExamined` ≈ `nReturned` → efficient. If you examine 1M to return 10 → missing/poor index.
- **Covered query**: if all needed fields are in the index, `totalDocsExamined: 0` — fastest possible.

---

## Lesson 3.4 — Transactions, concerns, change streams

### Multi-document ACID transactions (require a replica set; Atlas gives you one)

```js
const session = await mongoose.startSession();
try {
  await session.withTransaction(async () => {
    await Account.updateOne({ _id: from }, { $inc: { balance: -amt } }, { session });
    const dest = await Account.updateOne({ _id: to }, { $inc: { balance: amt } }, { session });
    if (dest.modifiedCount === 0) throw new Error('destination missing'); // triggers rollback
  });
} finally {
  await session.endSession();
}
```

### Read/Write concerns (durability vs latency)
- **Write concern** `w: 'majority'` — ack only after a majority of replicas have the write (durable). `w:1` is faster, less safe.
- **Read concern** `'majority'` — read data acknowledged by a majority (no dirty reads).
- **Read preference** — `primary` (consistent) vs `secondaryPreferred` (offload reads, eventually consistent).

### Change Streams — react to data changes (event-driven)

```js
const stream = Order.watch([{ $match: { 'fullDocument.status': 'paid' } }]);
stream.on('change', (change) => {
  // e.g. enqueue a "send receipt" job (Module 06)
  queue.add('sendReceipt', { orderId: change.fullDocument._id });
});
```

---

## Lesson 3.5 — Mongoose performance

```js
// .lean() returns plain JS objects (no Mongoose document overhead) — much faster for reads
const users = await User.find().lean();

// Select only needed fields (less network, enables covered queries)
const u = await User.findById(id).select('name email').lean();

// Avoid populate() in hot paths — it's an extra query (N+1 risk). Prefer aggregation $lookup
// or the extended-reference pattern for data you always read together.

// Bulk writes instead of a loop of saves
await User.bulkWrite(ops);
```
Connection pooling: set `maxPoolSize` sensibly (default 100). Reuse one connection across the app — never connect per request.

---

## Practice

1. **Redesign.** Take this normalized schema and redesign it idiomatically: `users`, `posts`, `comments`, `tags`. Decide embed vs reference for each relationship and justify it by query pattern ("show a post with its comments and author name").
2. **Aggregation.** Given an `orders` collection, write a pipeline for monthly revenue for 2026 with order count per month, sorted by month.
3. **Indexing.** A query `find({ tenantId, status }).sort({ updatedAt: -1 })` does a COLLSCAN over 2M docs. Add the correct index using ESR, then prove the improvement with `explain('executionStats')` (compare `totalDocsExamined`).
4. **Transaction.** Implement "place order": decrement product stock and create the order atomically; roll back if stock would go negative.
5. **Change stream.** Watch the `orders` collection and log whenever an order becomes `shipped`.

---

## Solutions (sketches)

**1.** Embed comments in posts only if bounded; for unbounded discussions, reference. Store `authorName` on posts (extended reference) so the feed needs no join. Tags as an array on posts (multikey index) for `find({ tags: 'mongodb' })`.

**2.**
```js
Order.aggregate([
  { $match: { status: 'paid', createdAt: { $gte: new Date('2026-01-01'), $lt: new Date('2027-01-01') } } },
  { $group: { _id: { $month: '$createdAt' }, revenue: { $sum: '$total' }, count: { $sum: 1 } } },
  { $sort: { _id: 1 } },
]);
```

**3.** `db.coll.createIndex({ tenantId: 1, status: 1, updatedAt: -1 })` (E, E, S). After: `IXSCAN`, `totalDocsExamined` drops to ≈ `nReturned`.

**4.** Use `session.withTransaction`; in the stock update use `updateOne({ _id, stock: { $gte: qty } }, { $inc: { stock: -qty } })` and check `modifiedCount === 0` → throw to roll back.

**5.** `Order.watch([{ $match: { operationType: 'update', 'updateDescription.updatedFields.status': 'shipped' } }])`.

---

## ✅ Checkpoint

- [ ] You choose embed vs reference from the read pattern, not instinct.
- [ ] You can write a 4+ stage aggregation with `$lookup` and `$facet`.
- [ ] You can turn a COLLSCAN into an IXSCAN using ESR and prove it with `explain`.
- [ ] You can implement a multi-document transaction with correct rollback.
- [ ] You know when to use `.lean()`, `.select()`, and to avoid `populate` in hot paths.

Next → [Module 04 — Databases, SQL & Redis](phase-04-databases-sql-redis.md)
