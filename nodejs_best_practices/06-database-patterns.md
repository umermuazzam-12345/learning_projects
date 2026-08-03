# 06 — Database Patterns (MongoDB & Mongoose)

MongoDB is the "M" in MERN. Mongoose gives you schema validation, middleware, and a clean API on top of it. This section covers modeling best practices, indexing, connection management, and transactions.

---

## Connection Management

### `src/config/db.js`

```js
const mongoose = require('mongoose');
const config = require('./index');
const logger = require('../utils/logger');

const connectDB = async () => {
  try {
    const conn = await mongoose.connect(config.mongoose.url, {
      // These are the recommended options for production
      maxPoolSize: 10,        // Max number of connections in the pool
      serverSelectionTimeoutMS: 5000, // Timeout after 5s if no server available
      socketTimeoutMS: 45000, // Close sockets after 45s of inactivity
    });

    logger.info(`MongoDB connected: ${conn.connection.host}`);
  } catch (error) {
    logger.error('MongoDB connection error:', error.message);
    process.exit(1);
  }
};

// Handle connection events
mongoose.connection.on('disconnected', () => {
  logger.warn('MongoDB disconnected');
});

mongoose.connection.on('error', (err) => {
  logger.error('MongoDB error:', err);
});

module.exports = { connectDB };
```

### Why connection pooling matters

Without pooling, every database operation opens a new TCP connection (slow). With `maxPoolSize: 10`, Mongoose maintains up to 10 reusable connections. Requests share these connections, which is much faster.

---

## Schema Design Best Practices

### 1. Define schemas strictly

```js
const productSchema = new mongoose.Schema(
  {
    name: {
      type: String,
      required: [true, 'Product name is required'],
      trim: true,
      maxlength: [100, 'Name cannot exceed 100 characters'],
    },
    description: {
      type: String,
      required: [true, 'Description is required'],
      maxlength: 2000,
    },
    price: {
      type: Number,
      required: [true, 'Price is required'],
      min: [0, 'Price cannot be negative'],
    },
    category: {
      type: String,
      required: true,
      enum: {
        values: ['electronics', 'clothing', 'books', 'food'],
        message: '{VALUE} is not a valid category',
      },
    },
    stock: {
      type: Number,
      required: true,
      min: 0,
      default: 0,
    },
    images: [
      {
        url: { type: String, required: true },
        alt: { type: String, default: '' },
      },
    ],
    seller: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'User',
      required: true,
    },
    isActive: {
      type: Boolean,
      default: true,
    },
  },
  {
    timestamps: true, // Adds createdAt and updatedAt automatically
    toJSON: { virtuals: true },  // Include virtuals in JSON output
    toObject: { virtuals: true },
  }
);
```

### 2. Use `timestamps: true` — always

Manually managing `createdAt` and `updatedAt` is error-prone. Let Mongoose handle it.

### 3. Virtuals for computed fields

Virtuals are fields that don't exist in the database but are computed on-the-fly:

```js
// Virtual field: full URL for the first image
productSchema.virtual('thumbnail').get(function () {
  return this.images.length > 0 ? this.images[0].url : '/default-product.png';
});

// Virtual populate: get all reviews for a product without storing them on the product
productSchema.virtual('reviews', {
  ref: 'Review',
  localField: '_id',
  foreignField: 'product',
});
```

---

## Embed vs Reference — When to Use Which

This is the most important decision in MongoDB schema design.

### Embed (Sub-documents)

Store related data **inside** the parent document.

```js
// Embedded: address lives inside the user document
const userSchema = new mongoose.Schema({
  name: String,
  addresses: [
    {
      street: String,
      city: String,
      state: String,
      zipCode: String,
      isDefault: Boolean,
    },
  ],
});
```

**Use embedding when:**
- Data is always accessed together (user + their addresses)
- The child data "belongs" to the parent and has no meaning on its own
- The array will stay small (< 100 items)
- You need atomic updates (update user and address in one operation)

### Reference (Separate Collections)

Store a reference (ObjectId) and populate when needed.

```js
// Referenced: orders are in their own collection
const orderSchema = new mongoose.Schema({
  user: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: true,
  },
  products: [
    {
      product: { type: mongoose.Schema.Types.ObjectId, ref: 'Product' },
      quantity: Number,
      price: Number, // Store price at time of purchase (snapshot)
    },
  ],
  totalAmount: Number,
  status: {
    type: String,
    enum: ['pending', 'processing', 'shipped', 'delivered', 'cancelled'],
    default: 'pending',
  },
});
```

**Use referencing when:**
- Data is large or unbounded (a user could have thousands of orders)
- Data is accessed independently (view an order without loading the user)
- Many-to-many relationships (a product can be in many orders)
- Data changes frequently and independently

### Quick Decision Guide

| Question | Embed | Reference |
|----------|-------|-----------|
| Always read together? | Yes | No |
| Array could grow unbounded? | No | Yes |
| Data accessed independently? | No | Yes |
| Need to query/sort child data? | No | Yes |

---

## Indexing

Indexes make queries fast. Without indexes, MongoDB scans every document (collection scan).

```js
// Single field index
productSchema.index({ category: 1 }); // 1 = ascending

// Compound index (for queries filtering by both fields)
productSchema.index({ category: 1, price: -1 }); // -1 = descending

// Text index (for full-text search)
productSchema.index({ name: 'text', description: 'text' });

// Unique index
userSchema.index({ email: 1 }, { unique: true });

// TTL index — automatically delete documents after a time
const tokenSchema = new mongoose.Schema({
  token: String,
  createdAt: { type: Date, default: Date.now, expires: 3600 }, // Delete after 1 hour
});
```

### Index Rules of Thumb

1. **Index fields you query on** — if you filter by `category`, index it
2. **Compound indexes follow the ESR rule** — Equality → Sort → Range
3. **Don't over-index** — each index uses memory and slows down writes
4. **Use `explain()` to verify** — check if your query uses the index

```js
// Check if your query uses an index
const result = await Product.find({ category: 'electronics' })
  .sort({ price: -1 })
  .explain('executionStats');

console.log(result.executionStats.totalDocsExamined); // Should be close to nReturned
```

---

## Mongoose Middleware (Hooks)

### Pre-save middleware

```js
// Hash password before saving (shown in auth section)
userSchema.pre('save', async function (next) {
  if (!this.isModified('password')) return next();
  this.password = await bcrypt.hash(this.password, 12);
  next();
});

// Slugify name before saving
productSchema.pre('save', function (next) {
  if (this.isModified('name')) {
    this.slug = this.name.toLowerCase().replace(/\s+/g, '-');
  }
  next();
});
```

### Pre-remove middleware (cascade delete)

```js
// When a user is deleted, also delete their products
userSchema.pre('deleteOne', { document: true }, async function (next) {
  await Product.deleteMany({ seller: this._id });
  next();
});
```

### Post-save middleware (side effects)

```js
// Send welcome email after user creation
userSchema.post('save', async function (doc) {
  if (doc.isNew) {
    await emailService.sendWelcomeEmail(doc.email, doc.name);
  }
});
```

---

## Transactions (Multi-Document Operations)

When you need to update multiple documents atomically (all succeed or all fail):

```js
const mongoose = require('mongoose');

const createOrder = async (userId, items) => {
  // Start a session
  const session = await mongoose.startSession();
  session.startTransaction();

  try {
    // 1. Create the order
    const order = await Order.create(
      [
        {
          user: userId,
          products: items,
          totalAmount: items.reduce((sum, i) => sum + i.price * i.quantity, 0),
        },
      ],
      { session }
    );

    // 2. Decrease stock for each product
    for (const item of items) {
      const product = await Product.findById(item.product).session(session);
      if (!product || product.stock < item.quantity) {
        throw new ApiError(400, `Insufficient stock for ${product?.name || 'product'}`);
      }
      product.stock -= item.quantity;
      await product.save({ session });
    }

    // 3. If everything succeeded, commit
    await session.commitTransaction();
    return order[0];
  } catch (error) {
    // If anything failed, rollback everything
    await session.abortTransaction();
    throw error;
  } finally {
    session.endSession();
  }
};
```

**When to use transactions:**
- Creating an order (order + stock update must both succeed)
- Transferring funds between accounts
- Any operation where partial completion leaves data in an invalid state

**Note**: Transactions require a MongoDB replica set (even for local dev). Use `mongod --replSet rs0` or Docker with replica set config.

---

## Common Mongoose Patterns

### Soft Delete

Instead of actually deleting documents, mark them as deleted:

```js
const productSchema = new mongoose.Schema({
  // ... other fields
  isDeleted: { type: Boolean, default: false },
  deletedAt: { type: Date, default: null },
});

// Query middleware to exclude soft-deleted documents
productSchema.pre(/^find/, function (next) {
  this.where({ isDeleted: false });
  next();
});

// Soft delete method
productSchema.methods.softDelete = async function () {
  this.isDeleted = true;
  this.deletedAt = new Date();
  return this.save();
};
```

### Paginate Plugin (Reusable)

```js
// src/models/plugins/paginate.plugin.js
const paginate = (schema) => {
  schema.statics.paginate = async function (filter = {}, options = {}) {
    const { page = 1, limit = 10, sort = '-createdAt', populate = '' } = options;
    const skip = (page - 1) * limit;

    const [results, total] = await Promise.all([
      this.find(filter).sort(sort).skip(skip).limit(limit).populate(populate),
      this.countDocuments(filter),
    ]);

    return {
      results,
      pagination: {
        page,
        limit,
        totalPages: Math.ceil(total / limit),
        totalResults: total,
      },
    };
  };
};

module.exports = paginate;
```

Usage:

```js
// In model file
const paginate = require('./plugins/paginate.plugin');
productSchema.plugin(paginate);

// In service
const result = await Product.paginate(
  { category: 'electronics' },
  { page: 2, limit: 20, sort: '-price', populate: 'seller' }
);
```

---

## Key Takeaways

1. **Connect once, reuse the pool** — `maxPoolSize` for connection efficiency
2. **Embed for small, tightly coupled data; reference for large, independent data**
3. **Index fields you query on** — use `explain()` to verify
4. **Use transactions for multi-document atomicity** — order creation, fund transfers
5. **Validate at the schema level** — `required`, `enum`, `min`, `max` in the schema
6. **Use middleware for side effects** — password hashing, cascade deletes, audit logs
