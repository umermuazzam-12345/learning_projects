# Chapter 4: MongoDB & Mongoose Interview Preparation

> For developers with 2+ years of experience. Covers fundamentals through advanced topics with real-world examples, common interview questions, and coding challenges.

---

## Table of Contents

1. [MongoDB Fundamentals](#1-mongodb-fundamentals)
2. [Schema Design](#2-schema-design)
3. [Mongoose ODM](#3-mongoose-odm)
4. [Indexing](#4-indexing)
5. [Aggregation Framework](#5-aggregation-framework)
6. [Transactions](#6-transactions)
7. [Performance & Scaling](#7-performance--scaling)
8. [Common Interview Questions](#8-common-interview-questions-25)
9. [Coding Challenges](#9-coding-challenges)

---

## 1. MongoDB Fundamentals

### 1.1 Document Model vs Relational Model

| Aspect | Relational (SQL) | Document (MongoDB) |
|---|---|---|
| Data unit | Row in a table | Document (JSON/BSON) in a collection |
| Schema | Fixed, enforced by DDL | Flexible by default; optional validation |
| Joins | Native `JOIN` operations | `$lookup` in aggregation; application-level joins |
| Normalization | Highly normalized (3NF+) | Denormalized / embedded data preferred |
| Scaling | Primarily vertical | Horizontal via sharding |
| Transactions | Mature multi-row transactions | Multi-document ACID transactions (since 4.0) |
| Relationships | Foreign keys with constraints | Embedded documents or references (DBRefs / manual) |

**Key insight for interviews:** MongoDB is not "schema-less" -- it is "schema-flexible." Production applications should always enforce shape through Mongoose schemas or MongoDB's native JSON Schema validation.

### 1.2 BSON Types

BSON (Binary JSON) is MongoDB's wire and storage format. It extends JSON with additional types:

| Type | Number | Example |
|---|---|---|
| Double | 1 | `3.14` |
| String | 2 | `"hello"` |
| Object | 3 | `{ a: 1 }` |
| Array | 4 | `[1, 2, 3]` |
| Binary Data | 5 | Binary blobs, UUIDs |
| ObjectId | 7 | `ObjectId("507f1f77bcf86cd799439011")` |
| Boolean | 8 | `true` |
| Date | 9 | `ISODate("2025-01-15T00:00:00Z")` |
| Null | 10 | `null` |
| Regular Expression | 11 | `/pattern/i` |
| 32-bit Integer | 16 | `NumberInt(42)` |
| Timestamp | 17 | Internal use for replication |
| 64-bit Integer | 18 | `NumberLong(9007199254740993)` |
| Decimal128 | 19 | `NumberDecimal("9.99")` -- use for money |
| Min Key | -1 | Lower than all other BSON types |
| Max Key | 127 | Higher than all other BSON types |

**ObjectId anatomy (12 bytes):**
- 4 bytes: Unix timestamp (seconds since epoch)
- 5 bytes: random value (unique per machine+process)
- 3 bytes: incrementing counter

```javascript
const id = new ObjectId();
id.getTimestamp(); // Date embedded in the ObjectId
```

### 1.3 Collections and Databases

```javascript
// A MongoDB server hosts multiple databases
// Each database holds multiple collections
// Each collection holds multiple documents

// Naming rules:
// - Database names: case-sensitive, max 64 chars, no /\. "$*<>:|? or null
// - Collection names: cannot start with "system.", no null character, no $

// Special databases:
// admin  - authentication and authorization
// local  - replication data (not replicated itself)
// config - sharding metadata
```

**Capped Collections:**

```javascript
db.createCollection("logs", {
  capped: true,
  size: 5242880,    // 5 MB max
  max: 5000         // 5000 documents max
});
// - Fixed-size, circular buffer behavior
// - Insertion order is preserved
// - Cannot delete individual documents
// - Cannot shard a capped collection
// - Great for log data, caching
```

### 1.4 CRUD Operations with Examples

#### Create

```javascript
// Insert one document
db.users.insertOne({
  name: "Alice",
  email: "alice@example.com",
  age: 28,
  tags: ["developer", "nodejs"],
  address: { city: "London", country: "UK" },
  createdAt: new Date()
});

// Insert many documents
db.users.insertMany([
  { name: "Bob", email: "bob@example.com", age: 32 },
  { name: "Charlie", email: "charlie@example.com", age: 25 }
]);

// Ordered vs unordered inserts
db.users.insertMany(docs, { ordered: false });
// ordered: true  (default) - stops on first error
// ordered: false            - continues past errors, reports all failures
```

#### Read

```javascript
// Find all
db.users.find();

// Find with filter
db.users.find({ age: { $gte: 25, $lte: 35 } });

// Find one
db.users.findOne({ email: "alice@example.com" });

// Projection (include/exclude fields)
db.users.find({ age: { $gt: 25 } }, { name: 1, email: 1, _id: 0 });

// Comparison operators: $eq, $ne, $gt, $gte, $lt, $lte, $in, $nin
db.users.find({ age: { $in: [25, 28, 32] } });

// Logical operators: $and, $or, $not, $nor
db.users.find({
  $or: [
    { age: { $lt: 25 } },
    { tags: "senior" }
  ]
});

// Element operators: $exists, $type
db.users.find({ phone: { $exists: true } });

// Array operators: $all, $elemMatch, $size
db.users.find({ tags: { $all: ["developer", "nodejs"] } });
db.orders.find({
  items: { $elemMatch: { product: "Laptop", qty: { $gte: 2 } } }
});

// Regex
db.users.find({ name: { $regex: /^ali/i } });

// Sorting, limiting, skipping
db.users.find().sort({ age: -1 }).skip(10).limit(5);

// Count and distinct
db.users.countDocuments({ age: { $gt: 25 } });
db.users.distinct("tags");
```

#### Update

```javascript
// Update one
db.users.updateOne(
  { email: "alice@example.com" },
  { $set: { age: 29, updatedAt: new Date() } }
);

// Update many
db.users.updateMany(
  { age: { $lt: 18 } },
  { $set: { status: "minor" } }
);

// Update operators
db.users.updateOne({ _id: id }, {
  $set: { name: "Alice Smith" },           // Set field value
  $unset: { tempField: "" },               // Remove field
  $inc: { loginCount: 1 },                 // Increment
  $mul: { score: 1.1 },                    // Multiply
  $min: { lowScore: 50 },                  // Update if new value is lower
  $max: { highScore: 100 },               // Update if new value is higher
  $rename: { "nm": "name" },              // Rename field
  $currentDate: { lastModified: true },    // Set to current date
  $push: { tags: "senior" },              // Push to array
  $pull: { tags: "junior" },              // Remove from array
  $addToSet: { tags: "unique-tag" },      // Push only if not present
  $pop: { tags: 1 },                       // Remove last element (-1 for first)
});

// $push with modifiers
db.users.updateOne({ _id: id }, {
  $push: {
    scores: {
      $each: [85, 92, 78],    // Multiple values
      $sort: -1,               // Sort descending
      $slice: 10               // Keep only top 10
    }
  }
});

// Upsert (insert if not found)
db.users.updateOne(
  { email: "new@example.com" },
  { $set: { name: "New User" }, $setOnInsert: { createdAt: new Date() } },
  { upsert: true }
);

// findOneAndUpdate (returns the document)
db.users.findOneAndUpdate(
  { email: "alice@example.com" },
  { $inc: { version: 1 } },
  { returnDocument: "after", upsert: false }
);

// replaceOne (replaces the entire document except _id)
db.users.replaceOne(
  { _id: id },
  { name: "Alice", email: "alice@new.com", age: 30 }
);
```

#### Delete

```javascript
db.users.deleteOne({ email: "alice@example.com" });
db.users.deleteMany({ status: "inactive" });

// findOneAndDelete (returns the deleted document)
db.users.findOneAndDelete({ email: "alice@example.com" });

// Drop entire collection
db.users.drop();
```

### 1.5 MongoDB Shell Commands

```javascript
// Database operations
show dbs                          // List all databases
use myDatabase                    // Switch to / create database
db                                // Show current database
db.dropDatabase()                 // Drop current database
db.stats()                        // Database statistics

// Collection operations
show collections                  // List collections
db.createCollection("users")      // Create collection
db.users.drop()                   // Drop collection
db.users.stats()                  // Collection statistics
db.users.storageSize()            // Storage size in bytes
db.users.totalIndexSize()         // Total index size

// Index operations
db.users.getIndexes()             // List indexes
db.users.createIndex({ email: 1 })
db.users.dropIndex("email_1")

// Server / admin
db.serverStatus()                 // Server status
db.currentOp()                    // Current operations
db.killOp(opId)                   // Kill an operation
rs.status()                       // Replica set status
sh.status()                       // Sharding status

// Profiling
db.setProfilingLevel(1, { slowms: 100 })  // Log queries > 100ms
db.system.profile.find().sort({ ts: -1 }).limit(5)
```

---

## 2. Schema Design

### 2.1 Embedding vs Referencing

**Embedding (denormalization):**

```javascript
// Embedded: address lives inside the user document
{
  _id: ObjectId("..."),
  name: "Alice",
  email: "alice@example.com",
  address: {
    street: "123 Main St",
    city: "London",
    zip: "EC1A 1BB"
  },
  orders: [
    { product: "Laptop", price: 999, date: ISODate("2025-06-01") },
    { product: "Mouse", price: 25, date: ISODate("2025-06-05") }
  ]
}
```

**Referencing (normalization):**

```javascript
// User document
{
  _id: ObjectId("user1"),
  name: "Alice",
  email: "alice@example.com",
  addressId: ObjectId("addr1")
}

// Address document (separate collection)
{
  _id: ObjectId("addr1"),
  street: "123 Main St",
  city: "London",
  zip: "EC1A 1BB"
}
```

**Decision matrix:**

| Factor | Embed | Reference |
|---|---|---|
| Read pattern | Data read together frequently | Data read independently |
| Write pattern | Subdocument rarely changes | Subdocument changes independently |
| Data size | Subdocument is small and bounded | Subdocument is large or unbounded |
| Cardinality | One-to-few | One-to-many / Many-to-many |
| Atomicity | Need atomic updates on parent+child | Updates can be eventually consistent |
| Duplication | Acceptable duplication | Must avoid duplication |
| Document size | Total stays under 16 MB limit | Would exceed 16 MB |

**Rule of thumb:** Embed when you can. Reference when you must.

### 2.2 Relationship Patterns

#### One-to-One

```javascript
// Embed directly (preferred for tightly coupled data)
{
  _id: ObjectId("..."),
  name: "Alice",
  passport: {
    number: "AB123456",
    expiry: ISODate("2028-12-31"),
    country: "UK"
  }
}

// Reference if the subdocument is large or accessed separately
// User
{ _id: ObjectId("u1"), name: "Alice", profileId: ObjectId("p1") }
// Profile
{ _id: ObjectId("p1"), bio: "...", avatar: "...", /* large data */ }
```

#### One-to-Many (few)

```javascript
// Embed the "many" side into the "one" side
{
  _id: ObjectId("..."),
  title: "MongoDB Design Patterns",
  comments: [
    { author: "Bob", text: "Great article!", date: ISODate("2025-07-01") },
    { author: "Carol", text: "Very helpful", date: ISODate("2025-07-02") }
  ]
}
```

#### One-to-Many (many / unbounded)

```javascript
// Store reference on the "many" side (child referencing parent)
// Blog post
{ _id: ObjectId("post1"), title: "MongoDB Tips" }

// Comments (separate collection)
{ _id: ObjectId("c1"), postId: ObjectId("post1"), author: "Bob", text: "..." }
{ _id: ObjectId("c2"), postId: ObjectId("post1"), author: "Carol", text: "..." }
// Index on postId for efficient lookups
```

#### One-to-Many (hybrid approach)

```javascript
// Store the most recent N items embedded + all items in separate collection
{
  _id: ObjectId("post1"),
  title: "MongoDB Tips",
  recentComments: [
    { _id: ObjectId("c99"), author: "Zara", text: "Latest!" },
    { _id: ObjectId("c98"), author: "Yuki", text: "Also recent" }
  ],
  commentCount: 100
}
// Full comments collection for pagination / history
```

#### Many-to-Many

```javascript
// Array of references on both sides (or one side)
// Students
{
  _id: ObjectId("s1"),
  name: "Alice",
  courseIds: [ObjectId("c1"), ObjectId("c2")]
}

// Courses
{
  _id: ObjectId("c1"),
  title: "Database Design",
  studentIds: [ObjectId("s1"), ObjectId("s2"), ObjectId("s3")]
}

// Or use a junction collection for very large cardinality
// Enrollment
{
  studentId: ObjectId("s1"),
  courseId: ObjectId("c1"),
  enrolledAt: ISODate("2025-09-01"),
  grade: null
}
```

### 2.3 Schema Design Patterns

#### Bucket Pattern

Group related data into "buckets" to reduce document count and improve query efficiency. Ideal for time-series or IoT data.

```javascript
// Instead of one document per sensor reading:
// BAD: millions of tiny documents
{ sensorId: "A1", temp: 22.5, ts: ISODate("2025-07-01T00:00:00Z") }
{ sensorId: "A1", temp: 22.7, ts: ISODate("2025-07-01T00:01:00Z") }

// GOOD: bucket per hour
{
  sensorId: "A1",
  date: ISODate("2025-07-01T00:00:00Z"),    // bucket start
  measurements: [
    { temp: 22.5, ts: ISODate("2025-07-01T00:00:00Z") },
    { temp: 22.7, ts: ISODate("2025-07-01T00:01:00Z") },
    // ... up to 60 per hour
  ],
  count: 60,
  sum: 1350.2,       // pre-computed for fast aggregation
  avg: 22.5,
  min: 21.8,
  max: 23.1
}
```

#### Outlier Pattern

Handle documents that deviate significantly from the norm. Prevents array bloat for a small number of "viral" documents.

```javascript
// Normal book with a few reviews
{
  _id: ObjectId("book1"),
  title: "Normal Book",
  reviews: [
    { user: "Alice", rating: 4 },
    { user: "Bob", rating: 5 }
  ],
  hasOverflow: false
}

// Viral book -- flag it and overflow to a separate collection
{
  _id: ObjectId("book2"),
  title: "Viral Book",
  reviews: [ /* first 500 reviews */ ],
  hasOverflow: true       // application checks this flag
}

// Overflow collection
{ bookId: ObjectId("book2"), user: "User501", rating: 3, batch: 2 }
```

#### Computed Pattern

Pre-compute expensive calculations and store results to avoid repeated aggregation at read time.

```javascript
// Product with pre-computed rating stats
{
  _id: ObjectId("..."),
  name: "Wireless Headphones",
  price: 79.99,
  ratings: {
    count: 1250,
    sum: 5125,
    average: 4.1,        // updated on each new rating
    distribution: {
      "1": 50, "2": 75, "3": 200, "4": 425, "5": 500
    }
  }
}

// On new rating:
db.products.updateOne(
  { _id: productId },
  {
    $inc: {
      "ratings.count": 1,
      "ratings.sum": newRating,
      [`ratings.distribution.${newRating}`]: 1
    }
  }
);
// Then recalculate average periodically or inline
```

#### Subset Pattern

Store a working subset of data in the main document and the full dataset in a separate collection. Reduces working set size in memory.

```javascript
// Product listing -- only the most recent 10 reviews embedded
{
  _id: ObjectId("prod1"),
  name: "Laptop",
  price: 999,
  recentReviews: [
    { user: "Alice", rating: 5, text: "Excellent!", date: ISODate("2025-07-10") },
    // ... up to 10 most recent
  ]
}

// Full reviews collection
{
  _id: ObjectId("r1"),
  productId: ObjectId("prod1"),
  user: "Bob",
  rating: 4,
  text: "Good value",
  date: ISODate("2024-03-15")
}
```

#### Extended Reference Pattern

Embed a copy of frequently accessed fields from a referenced document to avoid repeated joins.

```javascript
// Order document with extended reference to customer
{
  _id: ObjectId("order1"),
  orderDate: ISODate("2025-07-15"),
  items: [ /* ... */ ],
  total: 149.99,
  customerId: ObjectId("cust1"),      // still keep the reference
  customerInfo: {                      // copied subset of customer data
    name: "Alice Smith",
    email: "alice@example.com",
    tier: "gold"
  }
}
// Trade-off: faster reads, but must handle staleness
// Acceptable when the copied data rarely changes
```

### 2.4 Denormalization Strategies

**When to denormalize:**
- High read-to-write ratio
- Data that is read together should live together
- Tolerable staleness of duplicated data
- Need to eliminate expensive `$lookup` operations

**Keeping denormalized data consistent:**
1. **Application-level updates** -- update all copies when the source changes
2. **Change streams** -- listen for changes and propagate
3. **Periodic reconciliation** -- batch job to sync copies
4. **Versioning** -- store a version number to detect stale copies

### 2.5 Schema Validation

```javascript
db.createCollection("users", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["name", "email", "age"],
      properties: {
        name: {
          bsonType: "string",
          description: "must be a string and is required"
        },
        email: {
          bsonType: "string",
          pattern: "^.+@.+\\..+$",
          description: "must be a valid email"
        },
        age: {
          bsonType: "int",
          minimum: 0,
          maximum: 150,
          description: "must be an integer between 0 and 150"
        },
        status: {
          enum: ["active", "inactive", "banned"],
          description: "must be one of the allowed values"
        },
        address: {
          bsonType: "object",
          required: ["city"],
          properties: {
            city: { bsonType: "string" },
            zip: { bsonType: "string" }
          }
        }
      }
    }
  },
  validationLevel: "strict",     // "strict" (default) | "moderate" (skip existing invalid docs)
  validationAction: "error"      // "error" (default) | "warn" (log but allow)
});

// Modify validation on existing collection
db.runCommand({
  collMod: "users",
  validator: { /* updated $jsonSchema */ },
  validationLevel: "moderate"
});
```

---

## 3. Mongoose ODM

### 3.1 Schema Definition and Types

```javascript
const mongoose = require('mongoose');
const { Schema } = mongoose;

const userSchema = new Schema({
  // Basic types
  name: { type: String, required: [true, 'Name is required'], trim: true },
  email: {
    type: String,
    required: true,
    unique: true,            // creates a unique index
    lowercase: true,
    match: [/^\S+@\S+\.\S+$/, 'Invalid email format']
  },
  age: { type: Number, min: [0, 'Age cannot be negative'], max: 150 },
  isActive: { type: Boolean, default: true },
  role: { type: String, enum: ['user', 'admin', 'moderator'], default: 'user' },

  // Date
  createdAt: { type: Date, default: Date.now },
  birthDate: Date,

  // ObjectId reference
  company: { type: Schema.Types.ObjectId, ref: 'Company' },

  // Nested object (embedded)
  address: {
    street: String,
    city: { type: String, required: true },
    zip: String,
    geo: {
      type: { type: String, enum: ['Point'], default: 'Point' },
      coordinates: { type: [Number], index: '2dsphere' }   // [lng, lat]
    }
  },

  // Array of strings
  tags: [String],

  // Array of subdocuments
  education: [{
    institution: String,
    degree: String,
    year: Number,
    _id: false                 // disable auto _id on subdocuments
  }],

  // Mixed type (schema-less -- use sparingly)
  metadata: Schema.Types.Mixed,

  // Map type (key-value pairs where keys are dynamic)
  socialProfiles: {
    type: Map,
    of: String                 // values are strings
  },

  // Buffer (binary data)
  avatar: Buffer,

  // Decimal128 (precise decimal, good for currency)
  balance: Schema.Types.Decimal128

}, {
  timestamps: true,            // adds createdAt and updatedAt automatically
  versionKey: '__v',           // default; set to false to disable
  toJSON: { virtuals: true },  // include virtuals when converting to JSON
  toObject: { virtuals: true },
  collection: 'users'          // explicit collection name
});

const User = mongoose.model('User', userSchema);
```

### 3.2 Virtuals

Virtuals are computed properties that are not stored in MongoDB. They exist only on the Mongoose document in memory.

```javascript
const userSchema = new Schema({
  firstName: String,
  lastName: String,
  birthDate: Date
});

// Getter virtual
userSchema.virtual('fullName').get(function () {
  return `${this.firstName} ${this.lastName}`;
});

// Setter virtual
userSchema.virtual('fullName').set(function (value) {
  const parts = value.split(' ');
  this.firstName = parts[0];
  this.lastName = parts.slice(1).join(' ');
});

// Computed virtual
userSchema.virtual('age').get(function () {
  if (!this.birthDate) return null;
  const diff = Date.now() - this.birthDate.getTime();
  return Math.floor(diff / (1000 * 60 * 60 * 24 * 365.25));
});

// Virtual populate -- create a virtual "posts" field on User
// without storing post IDs in the user document
userSchema.virtual('posts', {
  ref: 'Post',               // the model to use
  localField: '_id',         // find posts where `localField`
  foreignField: 'author',    // is equal to `foreignField`
  count: false               // set true to get count only
});

// Usage
const user = await User.findById(id).populate('posts');
console.log(user.fullName);  // "Alice Smith"
console.log(user.posts);     // [{ title: "..." }, ...]
```

### 3.3 Middleware (Pre/Post Hooks)

Middleware functions execute at specific stages of the document lifecycle or query execution.

```javascript
// ---------- Document middleware ----------

// Pre-save: runs before document.save()
userSchema.pre('save', async function (next) {
  // 'this' refers to the document being saved
  if (this.isModified('password')) {
    this.password = await bcrypt.hash(this.password, 12);
  }
  next();     // call next() or throw to abort
});

// Post-save: runs after document.save()
userSchema.post('save', function (doc, next) {
  console.log(`User ${doc.name} saved successfully`);
  next();
});

// Pre-validate
userSchema.pre('validate', function (next) {
  if (this.role === 'admin' && !this.adminCode) {
    next(new Error('Admin code is required for admin users'));
  } else {
    next();
  }
});

// Pre-remove
userSchema.pre('deleteOne', { document: true, query: false }, async function (next) {
  // Clean up related documents
  await Post.deleteMany({ author: this._id });
  next();
});

// ---------- Query middleware ----------

// Pre-find: runs before find, findOne, findOneAndUpdate, etc.
userSchema.pre('find', function (next) {
  // 'this' refers to the query object
  this.where({ isActive: true });     // auto-filter deleted users
  next();
});

userSchema.pre('findOne', function (next) {
  this.where({ isActive: true });
  next();
});

// Pre-updateOne / findOneAndUpdate
userSchema.pre('findOneAndUpdate', function (next) {
  this.set({ updatedAt: new Date() });
  next();
});

// ---------- Aggregate middleware ----------

userSchema.pre('aggregate', function (next) {
  // Add a $match stage to the beginning of the pipeline
  this.pipeline().unshift({ $match: { isActive: true } });
  next();
});

// ---------- Error handling middleware ----------

userSchema.post('save', function (error, doc, next) {
  if (error.name === 'MongoServerError' && error.code === 11000) {
    next(new Error('Duplicate key error: email already exists'));
  } else {
    next(error);
  }
});
```

**Middleware execution order:** `validate` -> `save` (for save operations). Query middleware runs on `Model.find()`, `Model.updateOne()`, etc. Document middleware runs on `doc.save()`, `doc.deleteOne()`, etc.

### 3.4 Custom Validators

```javascript
const productSchema = new Schema({
  name: {
    type: String,
    required: true,
    validate: {
      validator: function (v) {
        return v.length >= 3 && v.length <= 100;
      },
      message: props => `"${props.value}" must be between 3 and 100 characters`
    }
  },
  price: {
    type: Number,
    required: true,
    validate: {
      validator: function (v) {
        return v > 0;
      },
      message: 'Price must be a positive number'
    }
  },
  category: {
    type: String,
    validate: {
      validator: async function (v) {
        // Async validator -- check category exists in DB
        const cat = await Category.findOne({ slug: v });
        return !!cat;
      },
      message: 'Category does not exist'
    }
  },
  salePrice: {
    type: Number,
    validate: {
      // Cross-field validation using 'this'
      validator: function (v) {
        return v < this.price;
      },
      message: 'Sale price must be less than regular price'
    }
  },
  tags: {
    type: [String],
    validate: {
      validator: function (v) {
        return v.length <= 10;
      },
      message: 'Cannot have more than 10 tags'
    }
  }
});

// Schema-level validation (validate multiple fields together)
productSchema.pre('validate', function (next) {
  if (this.startDate && this.endDate && this.startDate >= this.endDate) {
    this.invalidate('endDate', 'End date must be after start date');
  }
  next();
});
```

### 3.5 Instance Methods vs Static Methods

```javascript
// ---------- Instance methods ----------
// Called on a document instance: user.comparePassword(...)

userSchema.methods.comparePassword = async function (candidatePassword) {
  return bcrypt.compare(candidatePassword, this.password);
};

userSchema.methods.generateAuthToken = function () {
  return jwt.sign(
    { id: this._id, role: this.role },
    process.env.JWT_SECRET,
    { expiresIn: '7d' }
  );
};

userSchema.methods.softDelete = async function () {
  this.isActive = false;
  this.deletedAt = new Date();
  return this.save();
};

// Usage:
const user = await User.findOne({ email: 'alice@example.com' });
const isMatch = await user.comparePassword('mypassword');
const token = user.generateAuthToken();

// ---------- Static methods ----------
// Called on the Model itself: User.findByEmail(...)

userSchema.statics.findByEmail = function (email) {
  return this.findOne({ email: email.toLowerCase() });
};

userSchema.statics.findActiveUsers = function () {
  return this.find({ isActive: true });
};

userSchema.statics.getAgeDistribution = function () {
  return this.aggregate([
    { $match: { isActive: true } },
    {
      $bucket: {
        groupBy: "$age",
        boundaries: [0, 18, 30, 50, 70, 120],
        default: "unknown",
        output: { count: { $sum: 1 } }
      }
    }
  ]);
};

// Usage:
const user = await User.findByEmail('alice@example.com');
const distribution = await User.getAgeDistribution();

// ---------- Query helpers ----------
// Chainable custom query methods

userSchema.query.byRole = function (role) {
  return this.where({ role });
};

userSchema.query.active = function () {
  return this.where({ isActive: true });
};

// Usage:
const admins = await User.find().active().byRole('admin').sort({ name: 1 });
```

### 3.6 Populate and Deep Populate

```javascript
// Basic schema setup
const authorSchema = new Schema({
  name: String,
  bio: String
});

const commentSchema = new Schema({
  text: String,
  author: { type: Schema.Types.ObjectId, ref: 'User' },
  createdAt: { type: Date, default: Date.now }
});

const postSchema = new Schema({
  title: String,
  body: String,
  author: { type: Schema.Types.ObjectId, ref: 'Author' },
  comments: [{ type: Schema.Types.ObjectId, ref: 'Comment' }],
  tags: [{ type: Schema.Types.ObjectId, ref: 'Tag' }]
});

// ---------- Basic populate ----------
const post = await Post.findById(id).populate('author');
// post.author is now the full Author document instead of just an ObjectId

// ---------- Select specific fields ----------
const post = await Post.findById(id).populate('author', 'name bio -_id');

// ---------- Populate multiple paths ----------
const post = await Post.findById(id)
  .populate('author')
  .populate('tags')
  .populate('comments');

// Or equivalently:
const post = await Post.findById(id).populate(['author', 'tags', 'comments']);

// ---------- Deep populate (nested) ----------
const post = await Post.findById(id).populate({
  path: 'comments',
  populate: {
    path: 'author',
    select: 'name avatar'
  }
});
// post.comments[0].author is now populated

// ---------- Populate with filtering and sorting ----------
const post = await Post.findById(id).populate({
  path: 'comments',
  match: { createdAt: { $gte: new Date('2025-01-01') } },
  select: 'text author createdAt',
  options: { sort: { createdAt: -1 }, limit: 10 },
  populate: { path: 'author', select: 'name' }
});

// ---------- Populate in aggregation (manual approach) ----------
const results = await Post.aggregate([
  { $match: { status: 'published' } },
  { $lookup: {
      from: 'authors',        // actual collection name (lowercase plural)
      localField: 'author',
      foreignField: '_id',
      as: 'authorData'
  }},
  { $unwind: '$authorData' }
]);

// ---------- Conditional populate ----------
const populateOptions = user.role === 'admin'
  ? [{ path: 'company' }, { path: 'reports' }]
  : [{ path: 'company', select: 'name' }];

const userData = await User.findById(id).populate(populateOptions);
```

### 3.7 Lean Queries

`lean()` returns plain JavaScript objects instead of Mongoose documents. This skips hydration, making queries 2-5x faster for read-only operations.

```javascript
// Regular query -- returns Mongoose documents
const users = await User.find({ isActive: true });
users[0] instanceof mongoose.Document; // true
users[0].save;                          // function (available)
users[0].fullName;                      // virtual works

// Lean query -- returns plain objects
const users = await User.find({ isActive: true }).lean();
users[0] instanceof mongoose.Document; // false
users[0].save;                          // undefined
users[0].fullName;                      // undefined (no virtuals)

// Lean with virtuals plugin
// npm install mongoose-lean-virtuals
const mongooseLeanVirtuals = require('mongoose-lean-virtuals');
userSchema.plugin(mongooseLeanVirtuals);

const users = await User.find().lean({ virtuals: true });
users[0].fullName; // works now

// When to use lean():
// - API responses where you don't modify and re-save
// - Large result sets (listing pages, reports)
// - Aggregation results piped to response

// When NOT to use lean():
// - You need to call .save() on the result
// - You rely on virtuals, getters, setters, or middleware
// - You need change tracking (isModified, etc.)
```

### 3.8 Discriminators

Discriminators allow you to store documents with different schemas in the same collection, distinguished by a discriminator key. They model inheritance.

```javascript
// Base schema
const eventSchema = new Schema({
  timestamp: { type: Date, default: Date.now },
  userId: { type: Schema.Types.ObjectId, ref: 'User' },
  metadata: Schema.Types.Mixed
}, { discriminatorKey: 'eventType' });

const Event = mongoose.model('Event', eventSchema);

// ClickEvent -- adds 'url' and 'element' fields
const clickEventSchema = new Schema({
  url: { type: String, required: true },
  element: String,
  coordinates: { x: Number, y: Number }
});
const ClickEvent = Event.discriminator('ClickEvent', clickEventSchema);

// PurchaseEvent -- adds 'product' and 'amount' fields
const purchaseEventSchema = new Schema({
  product: { type: String, required: true },
  amount: { type: Number, required: true },
  currency: { type: String, default: 'USD' }
});
const PurchaseEvent = Event.discriminator('PurchaseEvent', purchaseEventSchema);

// PageViewEvent
const pageViewSchema = new Schema({
  url: { type: String, required: true },
  duration: Number,          // seconds on page
  referrer: String
});
const PageViewEvent = Event.discriminator('PageViewEvent', pageViewSchema);

// ---------- Usage ----------

// Create documents using the specific model
await ClickEvent.create({
  userId: someUserId,
  url: '/products/123',
  element: 'button.add-to-cart',
  coordinates: { x: 450, y: 320 }
});

await PurchaseEvent.create({
  userId: someUserId,
  product: 'Laptop',
  amount: 999.99
});

// Query ALL events (from the base model)
const allEvents = await Event.find({ userId: someUserId });
// Returns ClickEvent, PurchaseEvent, PageViewEvent mixed together

// Query specific event type
const purchases = await PurchaseEvent.find({ userId: someUserId });
// Automatically filters to { eventType: 'PurchaseEvent' }

// Each document has the discriminator key
console.log(allEvents[0].eventType); // "ClickEvent"

// Discriminators on embedded arrays (nested discriminators)
const batchSchema = new Schema({
  events: [eventSchema]
});
batchSchema.path('events').discriminator('ClickEvent', clickEventSchema);
batchSchema.path('events').discriminator('PurchaseEvent', purchaseEventSchema);
```

---

## 4. Indexing

### 4.1 Types of Indexes

#### Single Field Index

```javascript
// Ascending index on 'email'
db.users.createIndex({ email: 1 });

// Descending index on 'createdAt'
db.users.createIndex({ createdAt: -1 });

// Unique index
db.users.createIndex({ email: 1 }, { unique: true });

// Sparse index (only indexes documents that have the field)
db.users.createIndex({ phone: 1 }, { sparse: true });

// Partial index (only indexes documents matching a condition)
db.orders.createIndex(
  { status: 1 },
  { partialFilterExpression: { status: { $eq: "pending" } } }
);

// TTL index (auto-delete documents after a time period)
db.sessions.createIndex({ createdAt: 1 }, { expireAfterSeconds: 3600 });
```

#### Compound Index

```javascript
// Index on status (ascending) then createdAt (descending)
db.orders.createIndex({ status: 1, createdAt: -1 });

// Compound indexes support queries on:
// - { status: 1 }                              (prefix)
// - { status: 1, createdAt: -1 }               (full index)
// NOT: { createdAt: -1 } alone (not a prefix)

// The order of fields matters for:
// 1. Which queries can use the index (prefix rule)
// 2. Sort optimization
// 3. Query selectivity
```

#### Multikey Index

```javascript
// Automatically created when you index a field that contains an array
db.products.createIndex({ tags: 1 });

// Now these queries use the index:
db.products.find({ tags: "electronics" });
db.products.find({ tags: { $in: ["electronics", "sale"] } });

// Limitation: a compound index can have at most ONE array field
// This is INVALID if both 'tags' and 'colors' are arrays:
// db.products.createIndex({ tags: 1, colors: 1 }); // Error
```

#### Text Index

```javascript
// Single text index per collection
db.articles.createIndex({
  title: "text",
  body: "text",
  tags: "text"
}, {
  weights: { title: 10, body: 5, tags: 1 },  // relevance weights
  name: "article_text_index",
  default_language: "english"
});

// Text search query
db.articles.find(
  { $text: { $search: "mongodb performance tuning" } },
  { score: { $meta: "textScore" } }
).sort({ score: { $meta: "textScore" } });

// Phrase search
db.articles.find({ $text: { $search: '"exact phrase"' } });

// Negation
db.articles.find({ $text: { $search: "mongodb -mysql" } });
```

#### Geospatial Index

```javascript
// 2dsphere index for GeoJSON data (spherical geometry)
db.restaurants.createIndex({ location: "2dsphere" });

// Document with GeoJSON Point
{
  name: "Pizza Place",
  location: {
    type: "Point",
    coordinates: [-73.97, 40.77]   // [longitude, latitude]
  }
}

// Find near a point (sorted by distance)
db.restaurants.find({
  location: {
    $near: {
      $geometry: { type: "Point", coordinates: [-73.97, 40.77] },
      $maxDistance: 5000    // meters
    }
  }
});

// Find within a polygon
db.restaurants.find({
  location: {
    $geoWithin: {
      $geometry: {
        type: "Polygon",
        coordinates: [[ /* array of [lng, lat] pairs */ ]]
      }
    }
  }
});
```

#### Hashed Index

```javascript
// Used for hash-based sharding
db.users.createIndex({ username: "hashed" });

// Supports only equality queries, NOT range queries
db.users.find({ username: "alice" });  // uses index
db.users.find({ username: { $gt: "a" } }); // cannot use hashed index
```

### 4.2 Index Strategies and the ESR Rule

**ESR Rule** (Equality, Sort, Range) -- the optimal order for fields in a compound index:

1. **Equality** fields first -- fields tested with exact match (`{ status: "active" }`)
2. **Sort** fields next -- fields used in `.sort()`
3. **Range** fields last -- fields tested with inequalities (`$gt`, `$lt`, `$in`)

```javascript
// Query:
db.orders.find({
  status: "shipped",             // Equality
  total: { $gte: 100 }          // Range
}).sort({ orderDate: -1 });      // Sort

// Optimal index following ESR:
db.orders.createIndex({ status: 1, orderDate: -1, total: 1 });
//                       ^Equality   ^Sort          ^Range
```

**Why ESR works:**
- Equality fields narrow down candidates immediately
- Sort fields can be traversed in order (no in-memory sort needed)
- Range fields are checked last against the remaining candidates

**Additional index tips:**
- Indexes that support both the filter and sort avoid an in-memory sort (SORT stage in explain)
- Too many indexes slow down writes -- each insert/update must update every relevant index
- The query planner caches winning plans; it re-evaluates periodically
- Use `hint()` to force a specific index (rarely needed in production)

### 4.3 Explain Plan and Query Optimization

```javascript
// explain() modes:
// "queryPlanner"        -- shows the winning plan (default)
// "executionStats"      -- shows actual execution metrics
// "allPlansExecution"   -- shows stats for all candidate plans

db.orders.find({ status: "shipped" }).sort({ total: -1 }).explain("executionStats");
```

**Key fields in explain output:**

```javascript
{
  "queryPlanner": {
    "winningPlan": {
      "stage": "FETCH",             // or IXSCAN, COLLSCAN, SORT, etc.
      "inputStage": {
        "stage": "IXSCAN",          // index scan -- good
        "indexName": "status_1_total_-1",
        "direction": "forward"
      }
    }
  },
  "executionStats": {
    "nReturned": 150,               // documents returned
    "totalKeysExamined": 150,       // index entries scanned
    "totalDocsExamined": 150,       // documents scanned
    "executionTimeMillis": 3        // time in ms
  }
}
```

**What to look for:**

| Metric | Good | Bad |
|---|---|---|
| Stage | `IXSCAN` | `COLLSCAN` (full collection scan) |
| nReturned vs totalDocsExamined | Close to 1:1 | Large ratio (scanning too many docs) |
| totalKeysExamined vs nReturned | Close to 1:1 | Scanning many index entries for few results |
| Sort stage | Absent (index handles sort) | Present `SORT` stage (in-memory sort) |
| executionTimeMillis | Low | High (relative to data size) |

### 4.4 Covered Queries

A covered query is satisfied entirely by the index -- MongoDB does not need to fetch the actual document from the collection. This is the fastest possible query.

```javascript
// Index
db.users.createIndex({ email: 1, name: 1 });

// Covered query: all fields in the filter AND projection are in the index
db.users.find(
  { email: "alice@example.com" },          // filter uses indexed field
  { email: 1, name: 1, _id: 0 }           // projection only includes indexed fields
);
// MUST exclude _id (unless _id is in the index) since _id is included by default

// Verify with explain:
// executionStats.totalDocsExamined should be 0
// winningPlan.stage should be "PROJECTION_COVERED" or "IXSCAN"
```

### 4.5 Index Intersection

MongoDB can use multiple indexes to fulfill a single query. This is automatic but less efficient than a well-designed compound index.

```javascript
// Two separate indexes
db.orders.createIndex({ status: 1 });
db.orders.createIndex({ total: 1 });

// MongoDB MAY use index intersection for:
db.orders.find({ status: "shipped", total: { $gte: 100 } });
// It scans both indexes and intersects the results

// In practice, a compound index is almost always better:
db.orders.createIndex({ status: 1, total: 1 });
```

**When index intersection may be used:**
- When no single index covers the query
- When the planner determines it is cheaper than a collection scan
- For `$or` queries, each clause can use a different index

---

## 5. Aggregation Framework

### 5.1 Pipeline Stages

The aggregation pipeline processes documents through a sequence of stages. Each stage transforms the document stream.

#### $match

```javascript
// Filter documents (like find). Place early in the pipeline for efficiency.
{ $match: { status: "active", age: { $gte: 18 } } }

// Uses indexes when it is the first stage
```

#### $group

```javascript
// Group by a field and compute aggregates
{
  $group: {
    _id: "$department",                     // group key (null for all docs)
    totalSalary: { $sum: "$salary" },
    avgSalary: { $avg: "$salary" },
    maxSalary: { $max: "$salary" },
    minSalary: { $min: "$salary" },
    count: { $sum: 1 },
    employees: { $push: "$name" },          // collect into array
    uniqueRoles: { $addToSet: "$role" },    // unique values
    firstHired: { $first: "$hireDate" },    // first in group
    lastHired: { $last: "$hireDate" }       // last in group
  }
}

// Group by multiple fields
{
  $group: {
    _id: { department: "$department", role: "$role" },
    count: { $sum: 1 }
  }
}

// Group by date parts
{
  $group: {
    _id: {
      year: { $year: "$orderDate" },
      month: { $month: "$orderDate" }
    },
    totalRevenue: { $sum: "$total" },
    orderCount: { $sum: 1 }
  }
}
```

#### $project

```javascript
{
  $project: {
    _id: 0,                                        // exclude _id
    name: 1,                                        // include
    email: 1,
    fullName: { $concat: ["$firstName", " ", "$lastName"] },
    year: { $year: "$createdAt" },
    discountedPrice: { $multiply: ["$price", 0.9] },
    hasDiscount: { $gt: ["$discount", 0] },
    status: {
      $cond: {
        if: { $gte: ["$score", 90] },
        then: "excellent",
        else: {
          $cond: {
            if: { $gte: ["$score", 70] },
            then: "good",
            else: "needs improvement"
          }
        }
      }
    },
    // Rename a field
    customerName: "$name"
  }
}
```

#### $lookup (left outer join)

```javascript
// Basic lookup
{
  $lookup: {
    from: "orders",                // foreign collection
    localField: "_id",             // field from input documents
    foreignField: "customerId",    // field from "orders" collection
    as: "customerOrders"           // output array field name
  }
}

// Pipeline lookup (more flexible -- correlated subquery)
{
  $lookup: {
    from: "orders",
    let: { customerId: "$_id" },   // variables from parent
    pipeline: [
      { $match: {
          $expr: {
            $and: [
              { $eq: ["$customerId", "$$customerId"] },
              { $gte: ["$total", 100] }
            ]
          }
      }},
      { $sort: { total: -1 } },
      { $limit: 5 },
      { $project: { total: 1, date: 1 } }
    ],
    as: "topOrders"
  }
}
```

#### $unwind

```javascript
// Deconstruct an array field into one document per element
{ $unwind: "$tags" }
// { tags: ["a", "b", "c"] } becomes:
// { tags: "a" }
// { tags: "b" }
// { tags: "c" }

// With options
{
  $unwind: {
    path: "$items",
    includeArrayIndex: "itemIndex",          // add index field
    preserveNullAndEmptyArrays: true         // keep docs with empty/missing arrays
  }
}
```

#### $sort, $limit, $skip

```javascript
{ $sort: { total: -1, name: 1 } }   // descending total, ascending name
{ $skip: 20 }
{ $limit: 10 }

// Note: $sort before $limit is optimized by MongoDB into a top-k sort
```

#### $facet

```javascript
// Process multiple aggregation pipelines in a single stage
{
  $facet: {
    "priceRanges": [
      {
        $bucket: {
          groupBy: "$price",
          boundaries: [0, 25, 50, 100, 500],
          default: "500+",
          output: { count: { $sum: 1 } }
        }
      }
    ],
    "topRated": [
      { $sort: { rating: -1 } },
      { $limit: 5 },
      { $project: { name: 1, rating: 1 } }
    ],
    "totalCount": [
      { $count: "count" }
    ]
  }
}
// Returns: { priceRanges: [...], topRated: [...], totalCount: [{ count: N }] }
```

#### $bucket and $bucketAuto

```javascript
// Manual boundaries
{
  $bucket: {
    groupBy: "$age",
    boundaries: [0, 18, 30, 50, 70, 120],
    default: "unknown",
    output: {
      count: { $sum: 1 },
      avgIncome: { $avg: "$income" }
    }
  }
}

// Automatic buckets (MongoDB decides boundaries)
{
  $bucketAuto: {
    groupBy: "$price",
    buckets: 5,           // desired number of buckets
    output: { count: { $sum: 1 }, avgPrice: { $avg: "$price" } }
  }
}
```

#### $addFields / $set

```javascript
// Add or overwrite fields (does not remove existing fields like $project does)
{
  $addFields: {
    totalWithTax: { $multiply: ["$total", 1.2] },
    fullName: { $concat: ["$firstName", " ", "$lastName"] },
    isExpensive: { $gte: ["$price", 100] }
  }
}
// $set is an alias for $addFields (same behavior)
```

#### $merge and $out

```javascript
// $out: Write results to a new or existing collection (replaces entirely)
{ $out: "monthly_reports" }

// $merge: More flexible -- can insert, merge, replace, or fail on match
{
  $merge: {
    into: "monthly_stats",
    on: ["year", "month"],                   // match fields
    whenMatched: "merge",                     // "merge" | "replace" | "keepExisting" | "fail" | pipeline
    whenNotMatched: "insert"                  // "insert" | "discard" | "fail"
  }
}
```

### 5.2 Aggregation Expressions and Operators

```javascript
// String operators
{ $concat: ["$first", " ", "$last"] }
{ $toUpper: "$name" }
{ $toLower: "$email" }
{ $substr: ["$name", 0, 3] }
{ $trim: { input: "$name" } }
{ $split: ["$fullName", " "] }
{ $regexMatch: { input: "$email", regex: /^admin/ } }

// Arithmetic operators
{ $add: ["$price", "$tax"] }
{ $subtract: ["$total", "$discount"] }
{ $multiply: ["$price", "$quantity"] }
{ $divide: ["$total", "$count"] }
{ $mod: ["$value", 2] }
{ $round: ["$average", 2] }
{ $abs: "$balance" }
{ $ceil: "$score" }
{ $floor: "$score" }

// Date operators
{ $year: "$createdAt" }
{ $month: "$createdAt" }
{ $dayOfMonth: "$createdAt" }
{ $dayOfWeek: "$createdAt" }
{ $hour: "$createdAt" }
{ $dateToString: { format: "%Y-%m-%d", date: "$createdAt" } }
{ $dateDiff: { startDate: "$start", endDate: "$end", unit: "day" } }
{ $dateAdd: { startDate: "$createdAt", unit: "day", amount: 30 } }

// Conditional operators
{ $cond: { if: { $gte: ["$age", 18] }, then: "adult", else: "minor" } }
{ $cond: [{ $gte: ["$age", 18] }, "adult", "minor"] }   // array shorthand
{ $ifNull: ["$nickname", "$name", "Anonymous"] }
{ $switch: {
    branches: [
      { case: { $gte: ["$score", 90] }, then: "A" },
      { case: { $gte: ["$score", 80] }, then: "B" },
      { case: { $gte: ["$score", 70] }, then: "C" }
    ],
    default: "F"
}}

// Array operators in aggregation
{ $size: "$items" }
{ $arrayElemAt: ["$items", 0] }                    // first element
{ $first: "$items" }                                // same as above
{ $last: "$items" }                                 // last element
{ $slice: ["$items", 3] }                           // first 3
{ $filter: {
    input: "$items",
    as: "item",
    cond: { $gte: ["$$item.price", 50] }
}}
{ $map: {
    input: "$items",
    as: "item",
    in: { name: "$$item.name", total: { $multiply: ["$$item.price", "$$item.qty"] } }
}}
{ $reduce: {
    input: "$items",
    initialValue: 0,
    in: { $add: ["$$value", "$$this.price"] }
}}
{ $concatArrays: ["$arr1", "$arr2"] }
{ $in: ["value", "$arrayField"] }                   // boolean: is value in array?

// Type operators
{ $type: "$field" }
{ $toInt: "$stringNumber" }
{ $toDouble: "$value" }
{ $toString: "$numericId" }
{ $toBool: "$value" }
```

### 5.3 Practical Examples

#### Monthly Revenue Report

```javascript
db.orders.aggregate([
  { $match: {
      orderDate: {
        $gte: ISODate("2025-01-01"),
        $lt: ISODate("2026-01-01")
      },
      status: { $ne: "cancelled" }
  }},
  { $group: {
      _id: {
        year: { $year: "$orderDate" },
        month: { $month: "$orderDate" }
      },
      totalRevenue: { $sum: "$total" },
      orderCount: { $sum: 1 },
      avgOrderValue: { $avg: "$total" },
      uniqueCustomers: { $addToSet: "$customerId" }
  }},
  { $addFields: {
      uniqueCustomerCount: { $size: "$uniqueCustomers" }
  }},
  { $project: { uniqueCustomers: 0 } },
  { $sort: { "_id.year": 1, "_id.month": 1 } }
]);
```

#### Top Products by Category

```javascript
db.orders.aggregate([
  { $unwind: "$items" },
  { $group: {
      _id: { category: "$items.category", product: "$items.name" },
      totalSold: { $sum: "$items.quantity" },
      totalRevenue: { $sum: { $multiply: ["$items.price", "$items.quantity"] } }
  }},
  { $sort: { totalRevenue: -1 } },
  { $group: {
      _id: "$_id.category",
      topProducts: {
        $push: {
          product: "$_id.product",
          totalSold: "$totalSold",
          totalRevenue: "$totalRevenue"
        }
      }
  }},
  { $project: {
      _id: 0,
      category: "$_id",
      topProducts: { $slice: ["$topProducts", 5] }   // top 5 per category
  }}
]);
```

#### User Retention Cohort Analysis

```javascript
db.events.aggregate([
  { $match: { event: "login" } },
  // Find each user's first login
  { $group: {
      _id: "$userId",
      firstLogin: { $min: "$timestamp" },
      allLogins: { $push: "$timestamp" }
  }},
  // Determine cohort (month of first login)
  { $addFields: {
      cohort: {
        $dateToString: { format: "%Y-%m", date: "$firstLogin" }
      },
      activeMonths: {
        $map: {
          input: "$allLogins",
          as: "login",
          in: { $dateToString: { format: "%Y-%m", date: "$$login" } }
        }
      }
  }},
  { $addFields: {
      uniqueActiveMonths: { $setUnion: "$activeMonths" }
  }},
  { $unwind: "$uniqueActiveMonths" },
  { $group: {
      _id: { cohort: "$cohort", activeMonth: "$uniqueActiveMonths" },
      userCount: { $sum: 1 }
  }},
  { $sort: { "_id.cohort": 1, "_id.activeMonth": 1 } }
]);
```

---

## 6. Transactions

### 6.1 ACID in MongoDB

MongoDB provides ACID guarantees:

- **Atomicity**: Single-document operations have always been atomic. Multi-document transactions (since 4.0 for replica sets, 4.2 for sharded clusters) provide atomicity across multiple documents/collections.
- **Consistency**: Schema validation, unique indexes, and application-level rules ensure data consistency.
- **Isolation**: Read concern and write concern settings control isolation level. Snapshot isolation is used within transactions.
- **Durability**: Write concern `{ w: "majority" }` ensures data is persisted to a majority of replica set members.

### 6.2 Multi-Document Transactions

```javascript
const session = await mongoose.startSession();

try {
  session.startTransaction({
    readConcern: { level: 'snapshot' },
    writeConcern: { w: 'majority' },
    readPreference: 'primary'
  });

  // All operations must include the session
  const order = await Order.create([{
    customerId: userId,
    items: cartItems,
    total: cartTotal
  }], { session });

  // Deduct inventory
  for (const item of cartItems) {
    const result = await Product.updateOne(
      { _id: item.productId, stock: { $gte: item.quantity } },
      { $inc: { stock: -item.quantity } },
      { session }
    );
    if (result.modifiedCount === 0) {
      throw new Error(`Insufficient stock for product ${item.productId}`);
    }
  }

  // Charge the customer
  await Account.updateOne(
    { userId, balance: { $gte: cartTotal } },
    { $inc: { balance: -cartTotal } },
    { session }
  );

  await session.commitTransaction();
  console.log('Transaction committed');
} catch (error) {
  await session.abortTransaction();
  console.error('Transaction aborted:', error.message);
  throw error;
} finally {
  session.endSession();
}
```

**Using `withTransaction` helper (recommended):**

```javascript
const session = await mongoose.startSession();

try {
  const result = await session.withTransaction(async () => {
    // withTransaction handles commit, retry on transient errors, and abort on failure
    await Account.updateOne(
      { _id: senderId },
      { $inc: { balance: -amount } },
      { session }
    );
    await Account.updateOne(
      { _id: receiverId },
      { $inc: { balance: amount } },
      { session }
    );
    return { success: true };
  }, {
    readPreference: 'primary',
    readConcern: { level: 'local' },
    writeConcern: { w: 'majority' }
  });
} finally {
  session.endSession();
}
```

**Transaction limitations and best practices:**
- Transactions have a default 60-second time limit
- A transaction can affect at most 1000 documents (configurable)
- Transactions lock documents -- keep them short
- Avoid long-running operations inside transactions
- You cannot create/drop collections or indexes inside a transaction
- Transactions require a replica set (even for development -- use a single-node replica set)

### 6.3 Read and Write Concerns

#### Write Concern

```javascript
// How many replica set members must acknowledge a write
db.orders.insertOne(
  { item: "laptop", qty: 1 },
  { writeConcern: { w: "majority", j: true, wtimeout: 5000 } }
);

// w: 0          -- fire and forget (no acknowledgment)
// w: 1          -- acknowledged by primary only (default)
// w: "majority" -- acknowledged by majority of voting members
// w: N          -- acknowledged by N members
// j: true       -- must be written to journal on disk
// wtimeout      -- milliseconds to wait (0 = wait indefinitely)
```

#### Read Concern

```javascript
// Controls the consistency/isolation of read data
db.orders.find().readConcern("majority");

// "local"        -- returns the most recent data on the queried node (default)
// "available"    -- like local but for sharded clusters (may return orphaned docs)
// "majority"     -- returns data acknowledged by majority (durable reads)
// "linearizable" -- reflects all successful majority-acknowledged writes prior to read start
// "snapshot"     -- used within transactions; point-in-time consistent
```

### 6.4 Causal Consistency

Causal consistency ensures that operations that are causally related are seen in a consistent order by all clients.

```javascript
const session = client.startSession({ causalConsistency: true });
const collection = client.db('test').collection('items');

// Write operation
await collection.updateOne(
  { _id: 1 },
  { $set: { status: 'processed' } },
  { session }
);

// Subsequent read is guaranteed to see the write above
// even if reading from a secondary
const item = await collection.findOne(
  { _id: 1 },
  { session, readPreference: 'secondary' }
);
// item.status is guaranteed to be "processed"

session.endSession();
```

**How it works:** MongoDB uses logical clock timestamps (cluster time and operation time). The session tracks the latest operation time, and subsequent reads include an `afterClusterTime` parameter ensuring the secondary has replicated up to that point.

---

## 7. Performance & Scaling

### 7.1 Replica Sets

A replica set is a group of `mongod` instances maintaining the same data set for high availability.

```
Primary (read/write) <---> Secondary (read) <---> Secondary (read)
                               |
                           Arbiter (voting only, no data)
```

**Key concepts:**
- **Primary**: Receives all write operations
- **Secondary**: Replicates data from primary; can serve reads
- **Arbiter**: Participates in elections but holds no data (use sparingly)
- **Elections**: Automatic failover; a secondary is elected primary if current primary goes down
- **Oplog**: Capped collection (`local.oplog.rs`) that records all write operations for replication
- **Heartbeat**: Members send heartbeats every 2 seconds; 10-second timeout triggers election
- **Minimum for high availability**: 3 members (or 2 data-bearing + 1 arbiter, though 3 data members is preferred)

```javascript
// Replica set configuration
rs.initiate({
  _id: "myReplicaSet",
  members: [
    { _id: 0, host: "mongo1:27017", priority: 2 },    // higher priority = preferred primary
    { _id: 1, host: "mongo2:27017", priority: 1 },
    { _id: 2, host: "mongo3:27017", priority: 1 }
  ]
});

rs.status();       // check status
rs.conf();         // current configuration
rs.add("mongo4:27017");       // add member
rs.remove("mongo4:27017");    // remove member
```

### 7.2 Sharding

Sharding distributes data across multiple machines for horizontal scaling.

```
         mongos (router)
          /      |      \
     Shard A   Shard B   Shard C
     (RS)      (RS)      (RS)
         \      |      /
      Config Servers (RS)
```

**Components:**
- **Shard**: Each shard holds a subset of data (each shard is a replica set)
- **mongos**: Query router; directs operations to correct shard(s)
- **Config servers**: Store metadata and cluster configuration (3-member replica set)

#### Shard Key Selection

The shard key determines how documents are distributed across shards. This is the most critical decision in a sharded cluster.

```javascript
// Enable sharding on a database
sh.enableSharding("mydb");

// Shard a collection
sh.shardCollection("mydb.orders", { customerId: "hashed" });    // hashed
sh.shardCollection("mydb.orders", { region: 1, orderDate: 1 }); // ranged compound
```

**Shard key properties to consider:**

| Property | Good | Bad |
|---|---|---|
| Cardinality | High (many unique values) | Low (few unique values, creates "jumbo" chunks) |
| Frequency | Even distribution | Skewed (hot spots on one shard) |
| Monotonic change | Non-monotonic or hashed | Monotonically increasing (e.g., ObjectId, timestamp) -- all writes go to one shard |
| Query isolation | Queries include shard key (targeted) | Queries without shard key (scatter-gather to all shards) |

**Common shard key strategies:**
- `{ _id: "hashed" }` -- even distribution but scatter-gather for range queries
- `{ region: 1, _id: 1 }` -- zone-based sharding + good distribution
- `{ tenantId: 1, _id: 1 }` -- multi-tenant apps, queries scoped to tenant

**Chunks and Balancing:**
- Data is divided into chunks (default 128 MB each in newer versions)
- The balancer process migrates chunks between shards to maintain even distribution
- Chunk splitting happens automatically when a chunk exceeds the size threshold
- The balancer runs on the config server primary

### 7.3 Read Preferences

```javascript
// Where to route read operations in a replica set
const options = {
  readPreference: 'secondaryPreferred'
};

// "primary"              -- all reads from primary (default, strongest consistency)
// "primaryPreferred"     -- primary if available, otherwise secondary
// "secondary"            -- only from secondaries (may read stale data)
// "secondaryPreferred"   -- secondary if available, otherwise primary
// "nearest"              -- lowest network latency member (useful for geo-distributed)

// With tags for geo-aware routing
{
  readPreference: 'secondary',
  readPreferenceTags: [
    { dc: 'us-east' },       // prefer us-east
    { dc: 'us-west' },       // fallback to us-west
    {}                         // final fallback: any secondary
  ]
}

// In Mongoose connection string
mongoose.connect('mongodb://host1,host2,host3/mydb?replicaSet=myRS&readPreference=secondaryPreferred');

// Per-query in Mongoose
const users = await User.find({ status: 'active' }).read('secondaryPreferred');
```

### 7.4 Connection Pooling

```javascript
// Mongoose connection with pool settings
mongoose.connect('mongodb://localhost:27017/mydb', {
  maxPoolSize: 100,       // max connections in pool (default: 100)
  minPoolSize: 10,        // min connections maintained (default: 0)
  maxIdleTimeMS: 30000,   // close idle connections after 30s
  waitQueueTimeoutMS: 10000,  // error if waiting > 10s for a connection
  serverSelectionTimeoutMS: 5000,
  socketTimeoutMS: 45000,
  connectTimeoutMS: 10000,
  retryWrites: true,
  retryReads: true,
  w: 'majority'
});

// Monitor pool events
mongoose.connection.on('connected', () => console.log('Connected'));
mongoose.connection.on('disconnected', () => console.log('Disconnected'));
mongoose.connection.on('error', (err) => console.error('Connection error:', err));

// Graceful shutdown
process.on('SIGINT', async () => {
  await mongoose.connection.close();
  process.exit(0);
});
```

**Pool sizing guidelines:**
- Default of 100 is usually sufficient
- Formula: connections >= peak concurrent DB operations per app instance
- Too many connections waste memory on the server (~1 MB per connection)
- Total connections across all app instances should stay within the server limit (`db.serverStatus().connections`)

### 7.5 Profiling Slow Queries

```javascript
// Enable profiler
db.setProfilingLevel(0);    // Off
db.setProfilingLevel(1, { slowms: 100 });  // Log queries slower than 100ms
db.setProfilingLevel(2);    // Log ALL queries (development only)

// Check current profiling level
db.getProfilingStatus();

// Query the profiler
db.system.profile.find({
  millis: { $gt: 200 },
  ns: "mydb.orders"
}).sort({ ts: -1 }).limit(10);

// Useful profiler fields:
// op         -- operation type (query, insert, update, etc.)
// ns         -- namespace (database.collection)
// millis     -- execution time
// nreturned  -- documents returned
// nscanned   -- index keys examined (keysExamined in newer versions)
// planSummary -- IXSCAN, COLLSCAN, etc.
// command    -- the actual command/query
```

**Optimization checklist:**
1. Check for `COLLSCAN` -- add an appropriate index
2. Check `keysExamined` vs `nReturned` ratio -- refine the index
3. Look for in-memory `SORT` -- adjust index to cover sort
4. Check for unnecessary `$lookup` -- consider embedding or denormalization
5. Review projection -- only return needed fields
6. Check document size -- use the subset pattern for large documents
7. Monitor `db.currentOp()` for long-running operations
8. Use `maxTimeMS()` to set query timeouts

```javascript
// Set query timeout
db.orders.find({ status: "processing" }).maxTimeMS(5000);

// In Mongoose
const results = await Order.find({ status: "processing" }).maxTimeMS(5000);
```

---

## 8. Common Interview Questions (25+)

### Fundamentals

**Q1: What is the maximum document size in MongoDB?**

16 MB. This is a hard limit enforced by the BSON specification. For larger files, use GridFS, which splits files into 255 KB chunks stored across two collections (`fs.files` and `fs.chunks`).

---

**Q2: What is an ObjectId? How is it generated?**

ObjectId is a 12-byte BSON type used as the default `_id` field. It consists of:
- 4 bytes: Unix timestamp (seconds)
- 5 bytes: random value (unique per machine and process)
- 3 bytes: incrementing counter (initialized to a random value)

This makes ObjectIds roughly sortable by creation time. You can extract the timestamp with `ObjectId.getTimestamp()`. ObjectIds are generated client-side by default, so inserting documents does not require a round trip to the server.

---

**Q3: What is the difference between `find()` and `findOne()`?**

`find()` returns a cursor to all matching documents (lazily evaluated, batched). `findOne()` returns a single document (the first match) or `null`. Under the hood, `findOne()` applies `limit(1)` to the query.

---

**Q4: Explain the difference between `$push` and `$addToSet`.**

`$push` always appends the value to the array, allowing duplicates. `$addToSet` only appends if the value is not already present in the array. For complex objects, `$addToSet` compares the entire document structure. Neither operator can be used on the same field in a single update operation.

---

**Q5: What happens if you insert a document without an `_id` field?**

MongoDB automatically generates an ObjectId and assigns it as the `_id`. The `_id` field is always the primary key and has a unique index by default. You can provide your own `_id` of any BSON type, but you must ensure uniqueness.

---

### Schema Design

**Q6: When would you embed vs reference?**

Embed when:
- The child data is always accessed with the parent
- The relationship is one-to-few
- The child data does not change independently
- Atomicity of the parent + child update is important
- Total document size stays well under 16 MB

Reference when:
- The child data has many-to-many relationships
- The child data is large or grows unboundedly
- The child data is accessed independently
- You need to avoid data duplication
- The child data changes frequently and is referenced by many parents

---

**Q7: How do you handle many-to-many relationships in MongoDB?**

Three approaches:
1. **Array of references on one side**: Store an array of ObjectIds. Works for small-to-medium cardinality. Query with `$in` or `$lookup`.
2. **Array of references on both sides**: Store references in both collections. Requires application-level consistency management.
3. **Junction collection**: Create a separate collection with documents containing both foreign keys (like a SQL junction table). Best for large cardinality, when you need to store metadata about the relationship, or when the arrays would grow unboundedly.

---

**Q8: What is the Bucket Pattern and when do you use it?**

The Bucket Pattern groups related data into time-bounded (or logically bounded) buckets. Instead of one document per measurement, you store N measurements per bucket document. This reduces document count, index size, and improves query performance for time-series data. Ideal for IoT sensor data, activity logs, or stock tickers. MongoDB 5.0+ also offers native time series collections that implement this pattern automatically.

---

### Mongoose

**Q9: What is the difference between `Model.create()` and `new Model().save()`?**

`Model.create(doc)` is a shorthand that internally calls `new Model(doc).save()`. Key differences:
- `create()` can accept an array and returns a promise that resolves to the document(s)
- `new Model().save()` gives you access to the document instance before saving, allowing you to call instance methods or inspect values
- Both trigger `save` middleware
- For transactions, `create()` accepts an options object with `session` as the second argument: `Model.create([doc], { session })`

---

**Q10: What are Mongoose middleware execution order and gotchas?**

Execution order for `save`: `validate` -> `save` (pre hooks) -> actual save -> `save` (post hooks).

Common gotchas:
- `updateOne()`, `findOneAndUpdate()` trigger query middleware, NOT document middleware. `this` refers to the query, not the document.
- `pre('save')` does not fire on `updateOne()` or `updateMany()`. If you need pre-save logic on updates, use `pre('findOneAndUpdate')` or find-then-save.
- Calling `next()` does not stop the rest of the middleware function from executing. Use `return next()` to exit early.
- Parallel middleware (`pre(true, fn)`) is deprecated in Mongoose 7+.

---

**Q11: Explain `lean()` in Mongoose. When should you use it?**

`lean()` tells Mongoose to skip hydrating the result documents. Instead of returning full Mongoose documents (with methods, change tracking, virtuals, getters/setters), it returns plain JavaScript objects. Benefits: 2-5x faster, less memory. Use for read-only operations like API responses, reports, or when passing data to templates. Do not use when you need `.save()`, virtuals, instance methods, or middleware.

---

**Q12: What are discriminators in Mongoose?**

Discriminators are a schema inheritance mechanism. They allow multiple models to share a single MongoDB collection, differentiated by a discriminator key (e.g., `__t` or a custom field). Each discriminator model can have additional fields beyond the base schema. Queries on the base model return all types; queries on a discriminator model automatically filter by type. Use cases: event sourcing (different event types), notification types, polymorphic content.

---

### Indexing

**Q13: Why might adding an index slow down write performance?**

Every index must be updated on every insert, update, or delete that affects the indexed fields. More indexes mean more B-tree updates per write operation. Indexes also consume RAM (the working set). An excessive number of indexes can cause memory pressure, evicting data from the WiredTiger cache and leading to more disk I/O on both reads and writes.

---

**Q14: What is a covered query?**

A query where all fields in the filter, sort, and projection are part of the index. MongoDB satisfies the query entirely from the index without fetching documents from the collection. Requirements: (1) all queried fields are in the index, (2) all projected fields are in the index, (3) `_id` is excluded from the projection (unless it is in the index). You can verify with `explain()` -- `totalDocsExamined` should be 0.

---

**Q15: Explain the ESR rule for compound index design.**

ESR stands for Equality, Sort, Range. When designing a compound index, place fields in this order:
1. **Equality** -- fields with exact match filters (e.g., `{ status: "active" }`)
2. **Sort** -- fields used in the sort clause
3. **Range** -- fields with range filters (e.g., `{ age: { $gt: 25 } }`)

This ordering allows the index to narrow results with equality matches, traverse in sorted order (avoiding in-memory sort), and then filter by range.

---

**Q16: What is the difference between a sparse index and a partial index?**

A **sparse index** only includes documents where the indexed field exists (even if null for multikey). A **partial index** is more flexible -- it uses a `partialFilterExpression` to index only documents that match an arbitrary condition (e.g., `{ status: "active" }`). Partial indexes are strictly more powerful than sparse indexes. Sparse indexes are essentially partial indexes with an `{ $exists: true }` condition.

---

### Aggregation

**Q17: How does `$lookup` differ from SQL JOIN?**

`$lookup` performs a left outer join. Key differences:
- It creates an array field in the output (the joined documents)
- Without an index on the foreign field, `$lookup` does a collection scan on the foreign collection for each input document
- The pipeline form of `$lookup` allows filtering, sorting, and projecting the joined documents
- Unlike SQL, MongoDB does not optimize join order -- the "from" collection is always the one being joined into

---

**Q18: What is the difference between `$out` and `$merge`?**

`$out` replaces the entire target collection with the aggregation results. It atomically swaps the collection. It cannot output to a different database (before 4.4) and cannot write to a sharded collection.

`$merge` is more flexible: it can insert new documents, merge/replace/keep existing documents, or fail on conflicts. It can write to a sharded collection and to a different database. It does not replace the target -- it incrementally updates it.

---

### Transactions

**Q19: Do you always need multi-document transactions in MongoDB?**

No. Single-document operations are already atomic in MongoDB. Since documents can embed related data, many operations that would require transactions in a relational database are atomic by design in MongoDB. Use multi-document transactions only when you genuinely need atomic operations across multiple documents or collections (e.g., financial transfers, order placement with inventory update). Overuse of transactions can hurt performance.

---

**Q20: What is the difference between read concern "local" and "majority"?**

`"local"` returns the most recent data from the queried instance. It may return data that has not been replicated to a majority of nodes, meaning a rollback could undo it. `"majority"` only returns data that has been acknowledged by a majority of replica set members, guaranteeing durability. The trade-off is that `"majority"` may return slightly older data since it waits for replication confirmation.

---

### Performance & Scaling

**Q21: How does sharding work in MongoDB?**

MongoDB distributes data across shards based on a shard key. The `mongos` router examines queries and routes them to the relevant shard(s). If the query includes the shard key, it is a **targeted query** (goes to one shard). If not, it is a **scatter-gather query** (goes to all shards). Data is divided into chunks (ranges of shard key values), and the balancer migrates chunks between shards to maintain even distribution.

---

**Q22: What makes a good shard key?**

A good shard key has:
- **High cardinality**: Many distinct values to enable fine-grained distribution
- **Even distribution**: Values should be evenly spread, not skewed
- **Non-monotonic**: Monotonically increasing keys (like timestamps or auto-incrementing IDs) cause all writes to go to a single shard
- **Query isolation**: Most queries should include the shard key, enabling targeted queries

Examples: `{ tenantId: 1, orderId: 1 }` for multi-tenant apps, `{ userId: "hashed" }` for user-based workloads.

---

**Q23: What is the oplog?**

The oplog (`local.oplog.rs`) is a capped collection on each replica set member that records all write operations (insert, update, delete) as idempotent operations. Secondaries tail the primary's oplog to replicate data. The oplog size determines how far behind a secondary can fall before needing a full resync. Change streams are built on top of the oplog.

---

**Q24: How do you handle slow queries in production?**

1. Enable the profiler at level 1 with an appropriate `slowms` threshold
2. Examine slow queries in `system.profile` or MongoDB Atlas Performance Advisor
3. Run `explain("executionStats")` on slow queries
4. Check for `COLLSCAN` and create appropriate indexes
5. Verify the ESR rule for compound indexes
6. Check for in-memory `SORT` stages
7. Review projections -- only return needed fields
8. Consider denormalization if `$lookup` is the bottleneck
9. Set `maxTimeMS` to prevent runaway queries
10. Monitor connection pool utilization and server resources

---

**Q25: What is the WiredTiger cache and how does it affect performance?**

WiredTiger is MongoDB's default storage engine. It maintains an internal cache (default: 50% of RAM minus 1 GB, or 256 MB, whichever is larger). This cache holds frequently accessed data and indexes in memory. When the working set (actively used data + indexes) exceeds the cache size, WiredTiger must read from disk, causing performance degradation. To optimize: ensure the cache is large enough for your working set, use appropriate indexes to reduce working set size, and consider the subset pattern to keep documents small.

---

**Q26: Explain change streams and their use cases.**

Change streams allow applications to listen for real-time data changes in a collection, database, or entire deployment. They use the oplog under the hood and provide a resumable, ordered stream of change events.

```javascript
const changeStream = db.collection('orders').watch([
  { $match: { 'fullDocument.status': 'shipped' } }
]);

changeStream.on('change', (change) => {
  console.log(change.operationType);  // insert, update, replace, delete
  console.log(change.fullDocument);   // the document (with fullDocument option)
});
```

Use cases: real-time notifications, cache invalidation, data synchronization between services, audit logging, triggering downstream processing.

---

**Q27: What is the difference between `updateOne()` and `findOneAndUpdate()`?**

`updateOne()` modifies a document and returns `{ acknowledged, matchedCount, modifiedCount }`. It does not return the document itself. `findOneAndUpdate()` modifies and returns the document (either the original or the updated version based on `returnDocument`). Use `findOneAndUpdate()` when you need the document after update (e.g., for optimistic concurrency with version checks). Use `updateOne()` when you only care about whether the update succeeded.

---

**Q28: How would you implement optimistic concurrency control in MongoDB?**

Use a version field and conditional updates:

```javascript
const doc = await Model.findById(id);
// ... modify doc in application ...

const result = await Model.updateOne(
  { _id: id, __v: doc.__v },           // match on version
  { $set: { field: newValue }, $inc: { __v: 1 } }
);

if (result.modifiedCount === 0) {
  throw new Error('Document was modified by another process');
}
```

Mongoose has built-in optimistic concurrency via the `optimisticConcurrency` schema option, which automatically checks `__v` on `save()`.

---

## 9. Coding Challenges

### 9.1 Design a Schema for an E-Commerce App

```javascript
const mongoose = require('mongoose');
const { Schema } = mongoose;

// ==================== USER ====================
const addressSchema = new Schema({
  label: { type: String, enum: ['home', 'work', 'other'], default: 'home' },
  street: { type: String, required: true },
  city: { type: String, required: true },
  state: String,
  zip: { type: String, required: true },
  country: { type: String, required: true, default: 'US' },
  isDefault: { type: Boolean, default: false }
}, { _id: true });

const userSchema = new Schema({
  email: {
    type: String,
    required: true,
    unique: true,
    lowercase: true,
    trim: true
  },
  password: { type: String, required: true, select: false },
  firstName: { type: String, required: true, trim: true },
  lastName: { type: String, required: true, trim: true },
  role: { type: String, enum: ['customer', 'admin', 'vendor'], default: 'customer' },
  addresses: [addressSchema],
  wishlist: [{ type: Schema.Types.ObjectId, ref: 'Product' }],
  isActive: { type: Boolean, default: true }
}, { timestamps: true });

userSchema.virtual('fullName').get(function () {
  return `${this.firstName} ${this.lastName}`;
});

userSchema.index({ email: 1 });
userSchema.index({ 'addresses.city': 1, 'addresses.state': 1 });

// ==================== CATEGORY ====================
const categorySchema = new Schema({
  name: { type: String, required: true, unique: true },
  slug: { type: String, required: true, unique: true, lowercase: true },
  parent: { type: Schema.Types.ObjectId, ref: 'Category', default: null },
  ancestors: [{ type: Schema.Types.ObjectId, ref: 'Category' }],  // materialized path
  image: String,
  isActive: { type: Boolean, default: true }
}, { timestamps: true });

categorySchema.index({ slug: 1 });
categorySchema.index({ parent: 1 });

// ==================== PRODUCT ====================
const reviewSchema = new Schema({
  user: { type: Schema.Types.ObjectId, ref: 'User', required: true },
  rating: { type: Number, required: true, min: 1, max: 5 },
  title: String,
  text: { type: String, required: true },
  isVerifiedPurchase: { type: Boolean, default: false }
}, { timestamps: true });

const variantSchema = new Schema({
  sku: { type: String, required: true, unique: true },
  name: String,                              // e.g., "Red / Large"
  attributes: { type: Map, of: String },     // { color: "red", size: "L" }
  price: { type: Number, required: true },
  compareAtPrice: Number,                    // original price before discount
  stock: { type: Number, required: true, default: 0, min: 0 },
  weight: Number,
  images: [String]
});

const productSchema = new Schema({
  name: { type: String, required: true },
  slug: { type: String, required: true, unique: true },
  description: { type: String, required: true },
  category: { type: Schema.Types.ObjectId, ref: 'Category', required: true },
  tags: [String],
  brand: String,
  vendor: { type: Schema.Types.ObjectId, ref: 'User' },
  variants: [variantSchema],
  images: [String],
  ratings: {
    average: { type: Number, default: 0, min: 0, max: 5 },
    count: { type: Number, default: 0 }
  },
  recentReviews: [reviewSchema],             // subset pattern: last 5 reviews
  status: { type: String, enum: ['draft', 'active', 'archived'], default: 'draft' },
  isFeatured: { type: Boolean, default: false }
}, { timestamps: true });

productSchema.index({ slug: 1 });
productSchema.index({ category: 1, status: 1 });
productSchema.index({ tags: 1 });
productSchema.index({ name: 'text', description: 'text', tags: 'text' },
  { weights: { name: 10, tags: 5, description: 1 } });
productSchema.index({ 'variants.sku': 1 });
productSchema.index({ 'ratings.average': -1, 'ratings.count': -1 });

// ==================== ORDER ====================
const orderItemSchema = new Schema({
  product: { type: Schema.Types.ObjectId, ref: 'Product', required: true },
  variant: { type: Schema.Types.ObjectId, required: true },
  // Extended reference: snapshot product info at time of order
  productSnapshot: {
    name: String,
    sku: String,
    image: String,
    price: Number
  },
  quantity: { type: Number, required: true, min: 1 },
  unitPrice: { type: Number, required: true },
  totalPrice: { type: Number, required: true }
}, { _id: true });

const orderSchema = new Schema({
  orderNumber: { type: String, required: true, unique: true },
  customer: { type: Schema.Types.ObjectId, ref: 'User', required: true },
  customerInfo: {                            // extended reference
    name: String,
    email: String
  },
  items: [orderItemSchema],
  shippingAddress: addressSchema,
  billingAddress: addressSchema,
  subtotal: { type: Number, required: true },
  tax: { type: Number, required: true },
  shippingCost: { type: Number, default: 0 },
  discount: { type: Number, default: 0 },
  total: { type: Number, required: true },
  status: {
    type: String,
    enum: ['pending', 'confirmed', 'processing', 'shipped', 'delivered', 'cancelled', 'refunded'],
    default: 'pending'
  },
  payment: {
    method: { type: String, enum: ['card', 'paypal', 'bank'], required: true },
    transactionId: String,
    status: { type: String, enum: ['pending', 'completed', 'failed', 'refunded'] },
    paidAt: Date
  },
  tracking: {
    carrier: String,
    trackingNumber: String,
    shippedAt: Date,
    deliveredAt: Date
  },
  notes: String
}, { timestamps: true });

orderSchema.index({ customer: 1, createdAt: -1 });
orderSchema.index({ orderNumber: 1 });
orderSchema.index({ status: 1, createdAt: -1 });
orderSchema.index({ 'payment.status': 1 });

// ==================== REVIEW (full collection) ====================
const fullReviewSchema = new Schema({
  product: { type: Schema.Types.ObjectId, ref: 'Product', required: true, index: true },
  user: { type: Schema.Types.ObjectId, ref: 'User', required: true },
  order: { type: Schema.Types.ObjectId, ref: 'Order' },
  rating: { type: Number, required: true, min: 1, max: 5 },
  title: String,
  text: { type: String, required: true },
  images: [String],
  isVerifiedPurchase: { type: Boolean, default: false },
  helpfulVotes: { type: Number, default: 0 }
}, { timestamps: true });

fullReviewSchema.index({ product: 1, createdAt: -1 });
fullReviewSchema.index({ user: 1 });

// ==================== CART ====================
const cartSchema = new Schema({
  user: { type: Schema.Types.ObjectId, ref: 'User', required: true, unique: true },
  items: [{
    product: { type: Schema.Types.ObjectId, ref: 'Product', required: true },
    variant: { type: Schema.Types.ObjectId, required: true },
    quantity: { type: Number, required: true, min: 1 },
    addedAt: { type: Date, default: Date.now }
  }],
  updatedAt: { type: Date, default: Date.now }
}, { timestamps: true });

cartSchema.index({ user: 1 });
```

### 9.2 Aggregation Pipelines for Analytics

#### Sales Dashboard

```javascript
// Monthly sales breakdown with comparisons
async function getMonthlySalesReport(year) {
  return Order.aggregate([
    {
      $match: {
        status: { $nin: ['cancelled', 'refunded'] },
        createdAt: {
          $gte: new Date(`${year}-01-01`),
          $lt: new Date(`${year + 1}-01-01`)
        }
      }
    },
    {
      $group: {
        _id: { month: { $month: '$createdAt' } },
        revenue: { $sum: '$total' },
        orders: { $sum: 1 },
        avgOrderValue: { $avg: '$total' },
        uniqueCustomers: { $addToSet: '$customer' },
        itemsSold: { $sum: { $size: '$items' } }
      }
    },
    {
      $addFields: {
        uniqueCustomerCount: { $size: '$uniqueCustomers' },
        month: '$_id.month'
      }
    },
    { $project: { uniqueCustomers: 0, _id: 0 } },
    { $sort: { month: 1 } }
  ]);
}

// Top customers by lifetime value
async function getTopCustomers(limit = 20) {
  return Order.aggregate([
    {
      $match: { status: { $nin: ['cancelled', 'refunded'] } }
    },
    {
      $group: {
        _id: '$customer',
        totalSpent: { $sum: '$total' },
        orderCount: { $sum: 1 },
        avgOrderValue: { $avg: '$total' },
        firstOrder: { $min: '$createdAt' },
        lastOrder: { $max: '$createdAt' }
      }
    },
    { $sort: { totalSpent: -1 } },
    { $limit: limit },
    {
      $lookup: {
        from: 'users',
        localField: '_id',
        foreignField: '_id',
        pipeline: [
          { $project: { firstName: 1, lastName: 1, email: 1 } }
        ],
        as: 'customer'
      }
    },
    { $unwind: '$customer' },
    {
      $project: {
        _id: 0,
        customerId: '$_id',
        name: { $concat: ['$customer.firstName', ' ', '$customer.lastName'] },
        email: '$customer.email',
        totalSpent: { $round: ['$totalSpent', 2] },
        orderCount: 1,
        avgOrderValue: { $round: ['$avgOrderValue', 2] },
        firstOrder: 1,
        lastOrder: 1,
        daysSinceLastOrder: {
          $dateDiff: {
            startDate: '$lastOrder',
            endDate: '$$NOW',
            unit: 'day'
          }
        }
      }
    }
  ]);
}

// Product performance with category breakdown
async function getProductPerformance() {
  return Order.aggregate([
    { $match: { status: { $nin: ['cancelled', 'refunded'] } } },
    { $unwind: '$items' },
    {
      $group: {
        _id: '$items.product',
        totalRevenue: { $sum: '$items.totalPrice' },
        totalQuantity: { $sum: '$items.quantity' },
        orderCount: { $sum: 1 }
      }
    },
    {
      $lookup: {
        from: 'products',
        localField: '_id',
        foreignField: '_id',
        pipeline: [
          { $project: { name: 1, category: 1, 'ratings.average': 1 } }
        ],
        as: 'product'
      }
    },
    { $unwind: '$product' },
    {
      $lookup: {
        from: 'categories',
        localField: 'product.category',
        foreignField: '_id',
        pipeline: [{ $project: { name: 1 } }],
        as: 'category'
      }
    },
    { $unwind: '$category' },
    {
      $facet: {
        byCategory: [
          {
            $group: {
              _id: '$category.name',
              totalRevenue: { $sum: '$totalRevenue' },
              productCount: { $sum: 1 },
              avgRating: { $avg: '$product.ratings.average' }
            }
          },
          { $sort: { totalRevenue: -1 } }
        ],
        topProducts: [
          { $sort: { totalRevenue: -1 } },
          { $limit: 10 },
          {
            $project: {
              _id: 0,
              productId: '$_id',
              name: '$product.name',
              category: '$category.name',
              totalRevenue: { $round: ['$totalRevenue', 2] },
              totalQuantity: 1,
              orderCount: 1
            }
          }
        ],
        summary: [
          {
            $group: {
              _id: null,
              totalRevenue: { $sum: '$totalRevenue' },
              totalProducts: { $sum: 1 },
              totalItemsSold: { $sum: '$totalQuantity' }
            }
          }
        ]
      }
    }
  ]);
}
```

### 9.3 Implement Pagination with Mongoose

#### Offset-Based Pagination (simple but slow for large offsets)

```javascript
async function getProductsOffsetPagination(query, page = 1, limit = 20) {
  const skip = (page - 1) * limit;

  const [products, totalCount] = await Promise.all([
    Product.find(query)
      .sort({ createdAt: -1 })
      .skip(skip)
      .limit(limit)
      .lean(),
    Product.countDocuments(query)
  ]);

  return {
    data: products,
    pagination: {
      currentPage: page,
      totalPages: Math.ceil(totalCount / limit),
      totalItems: totalCount,
      itemsPerPage: limit,
      hasNextPage: page * limit < totalCount,
      hasPrevPage: page > 1
    }
  };
}

// Usage:
// GET /api/products?page=3&limit=20
const result = await getProductsOffsetPagination({ status: 'active' }, 3, 20);
```

#### Cursor-Based Pagination (efficient for large datasets)

```javascript
async function getProductsCursorPagination(query, cursor, limit = 20, direction = 'next') {
  const filter = { ...query };

  if (cursor) {
    // Cursor is the _id (or a composite sort key) of the last seen document
    if (direction === 'next') {
      filter._id = { $lt: new mongoose.Types.ObjectId(cursor) };
    } else {
      filter._id = { $gt: new mongoose.Types.ObjectId(cursor) };
    }
  }

  const sortOrder = direction === 'next' ? -1 : 1;

  let products = await Product.find(filter)
    .sort({ _id: sortOrder })
    .limit(limit + 1)          // fetch one extra to determine hasMore
    .lean();

  const hasMore = products.length > limit;
  if (hasMore) {
    products = products.slice(0, limit);
  }

  // Reverse if going backwards
  if (direction === 'prev') {
    products.reverse();
  }

  return {
    data: products,
    pagination: {
      hasNextPage: direction === 'next' ? hasMore : true,
      hasPrevPage: direction === 'prev' ? hasMore : !!cursor,
      nextCursor: products.length > 0 ? products[products.length - 1]._id : null,
      prevCursor: products.length > 0 ? products[0]._id : null
    }
  };
}

// Usage:
// First page:   GET /api/products?limit=20
// Next page:    GET /api/products?cursor=507f1f77bcf86cd799439011&limit=20
// Prev page:    GET /api/products?cursor=507f1f77bcf86cd799439012&limit=20&direction=prev
```

#### Cursor-Based with Custom Sort Field

```javascript
async function getProductsSortedCursorPagination(
  query,
  sortField = 'createdAt',
  sortOrder = -1,
  cursor = null,
  limit = 20
) {
  const filter = { ...query };

  if (cursor) {
    // cursor = { value: <sortFieldValue>, id: <_id> }
    // Use a tiebreaker on _id for documents with the same sort field value
    const decoded = JSON.parse(Buffer.from(cursor, 'base64').toString());
    const op = sortOrder === -1 ? '$lt' : '$gt';
    const tieOp = '$lt'; // consistent tiebreaker direction

    filter.$or = [
      { [sortField]: { [op]: decoded.value } },
      {
        [sortField]: decoded.value,
        _id: { [tieOp]: new mongoose.Types.ObjectId(decoded.id) }
      }
    ];
  }

  let products = await Product.find(filter)
    .sort({ [sortField]: sortOrder, _id: -1 })
    .limit(limit + 1)
    .lean();

  const hasMore = products.length > limit;
  if (hasMore) {
    products = products.slice(0, limit);
  }

  // Build cursor for last document
  const lastDoc = products[products.length - 1];
  const nextCursor = lastDoc
    ? Buffer.from(JSON.stringify({
        value: lastDoc[sortField],
        id: lastDoc._id
      })).toString('base64')
    : null;

  return {
    data: products,
    pagination: {
      hasNextPage: hasMore,
      nextCursor
    }
  };
}

// Usage:
// GET /api/products?sortBy=price&order=asc&limit=20
// GET /api/products?sortBy=price&order=asc&cursor=eyJ2YWx1ZSI6...&limit=20
```

### 9.4 Build a Text Search Feature

```javascript
// ==================== Setup ====================

const productSchema = new Schema({
  name: { type: String, required: true },
  description: String,
  category: String,
  tags: [String],
  brand: String,
  price: Number,
  rating: Number,
  status: { type: String, default: 'active' }
});

// Create a text index with weights
productSchema.index(
  {
    name: 'text',
    description: 'text',
    tags: 'text',
    brand: 'text',
    category: 'text'
  },
  {
    weights: {
      name: 10,
      brand: 5,
      tags: 5,
      category: 3,
      description: 1
    },
    name: 'product_search_index'
  }
);

const Product = mongoose.model('Product', productSchema);

// ==================== Search Implementation ====================

async function searchProducts({
  query,
  category,
  minPrice,
  maxPrice,
  minRating,
  sortBy = 'relevance',   // 'relevance' | 'price_asc' | 'price_desc' | 'rating' | 'newest'
  page = 1,
  limit = 20
}) {
  // Build the match stage
  const matchStage = { status: 'active' };

  if (query) {
    matchStage.$text = { $search: query };
  }
  if (category) {
    matchStage.category = category;
  }
  if (minPrice !== undefined || maxPrice !== undefined) {
    matchStage.price = {};
    if (minPrice !== undefined) matchStage.price.$gte = minPrice;
    if (maxPrice !== undefined) matchStage.price.$lte = maxPrice;
  }
  if (minRating !== undefined) {
    matchStage.rating = { $gte: minRating };
  }

  // Build sort
  let sortStage;
  switch (sortBy) {
    case 'relevance':
      sortStage = query
        ? { score: { $meta: 'textScore' }, rating: -1 }
        : { rating: -1 };
      break;
    case 'price_asc':
      sortStage = { price: 1 };
      break;
    case 'price_desc':
      sortStage = { price: -1 };
      break;
    case 'rating':
      sortStage = { rating: -1 };
      break;
    case 'newest':
      sortStage = { createdAt: -1 };
      break;
    default:
      sortStage = { score: { $meta: 'textScore' } };
  }

  // Build the aggregation pipeline
  const pipeline = [
    { $match: matchStage }
  ];

  // Add text score if searching by query
  if (query) {
    pipeline.push({
      $addFields: { score: { $meta: 'textScore' } }
    });
  }

  pipeline.push(
    { $sort: sortStage },
    {
      $facet: {
        results: [
          { $skip: (page - 1) * limit },
          { $limit: limit },
          {
            $project: {
              name: 1,
              description: 1,
              category: 1,
              tags: 1,
              brand: 1,
              price: 1,
              rating: 1,
              score: { $ifNull: ['$score', 0] }
            }
          }
        ],
        totalCount: [
          { $count: 'count' }
        ],
        // Facets for filter sidebar
        priceRanges: [
          {
            $bucket: {
              groupBy: '$price',
              boundaries: [0, 25, 50, 100, 250, 500, 1000],
              default: '1000+',
              output: { count: { $sum: 1 } }
            }
          }
        ],
        categories: [
          { $group: { _id: '$category', count: { $sum: 1 } } },
          { $sort: { count: -1 } }
        ],
        brands: [
          { $group: { _id: '$brand', count: { $sum: 1 } } },
          { $sort: { count: -1 } },
          { $limit: 20 }
        ],
        ratingDistribution: [
          {
            $bucket: {
              groupBy: '$rating',
              boundaries: [0, 1, 2, 3, 4, 5],
              default: 'unrated',
              output: { count: { $sum: 1 } }
            }
          }
        ]
      }
    }
  );

  const [result] = await Product.aggregate(pipeline);

  const totalCount = result.totalCount[0]?.count || 0;

  return {
    results: result.results,
    facets: {
      priceRanges: result.priceRanges,
      categories: result.categories,
      brands: result.brands,
      ratingDistribution: result.ratingDistribution
    },
    pagination: {
      currentPage: page,
      totalPages: Math.ceil(totalCount / limit),
      totalResults: totalCount,
      resultsPerPage: limit
    }
  };
}

// ==================== Autocomplete / Suggestions ====================

async function getSearchSuggestions(query, limit = 8) {
  if (!query || query.length < 2) return [];

  const regex = new RegExp(`^${escapeRegex(query)}`, 'i');

  const [nameSuggestions, tagSuggestions] = await Promise.all([
    Product.find(
      { name: regex, status: 'active' },
      { name: 1, _id: 0 }
    ).limit(limit).lean(),

    Product.distinct('tags', {
      tags: regex,
      status: 'active'
    })
  ]);

  const suggestions = [
    ...nameSuggestions.map(p => ({ type: 'product', text: p.name })),
    ...tagSuggestions.slice(0, 5).map(t => ({ type: 'tag', text: t }))
  ];

  return suggestions.slice(0, limit);
}

function escapeRegex(string) {
  return string.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

// ==================== Atlas Search (production alternative) ====================
// For production, MongoDB Atlas Search provides superior full-text search
// with fuzzy matching, synonyms, facets, and relevance tuning.
//
// Example Atlas Search aggregation:
// {
//   $search: {
//     index: "product_search",
//     compound: {
//       must: [{
//         text: {
//           query: "wireless headphones",
//           path: ["name", "description", "tags"],
//           fuzzy: { maxEdits: 1 }
//         }
//       }],
//       filter: [{
//         range: { path: "price", gte: 20, lte: 200 }
//       }]
//     },
//     highlight: { path: ["name", "description"] }
//   }
// }
```

---

## Quick Reference Cheat Sheet

```
CRUD:
  insertOne / insertMany
  find / findOne
  updateOne / updateMany / findOneAndUpdate / replaceOne
  deleteOne / deleteMany / findOneAndDelete

Update Operators:
  $set, $unset, $inc, $mul, $min, $max, $rename, $currentDate
  $push, $pull, $addToSet, $pop, $each, $sort, $slice

Query Operators:
  $eq, $ne, $gt, $gte, $lt, $lte, $in, $nin
  $and, $or, $not, $nor
  $exists, $type, $regex
  $all, $elemMatch, $size

Aggregation (common stages):
  $match -> $addFields -> $group -> $sort -> $project -> $limit
  $lookup -> $unwind
  $facet -> $bucket
  $merge / $out

Index Types:
  Single field, Compound, Multikey, Text, 2dsphere, Hashed
  Options: unique, sparse, partial, TTL

Mongoose Key Features:
  Schema types, virtuals, middleware (pre/post), validators
  Instance methods vs static methods vs query helpers
  populate / lean / discriminators

ESR Rule: Equality -> Sort -> Range (compound index field order)

Scaling: Replica Sets (availability) + Sharding (horizontal scale)
```
