const mongoose = require('mongoose');

const TaskSchema = new mongoose.Schema(
  {
    title: {
      type: String,
      required: [true, 'Please add a task title'],
      trim: true,
      maxlength: [100, 'Title cannot exceed 100 characters'],
    },
    description: {
      type: String,
      maxlength: [500, 'Description cannot exceed 500 characters'],
    },
    status: {
      type: String,
      enum: {
        values: ['todo', 'in-progress', 'done'],
        message: '{VALUE} is not a valid status',
      },
      default: 'todo',
    },
    priority: {
      type: String,
      enum: {
        values: ['low', 'medium', 'high'],
        message: '{VALUE} is not a valid priority',
      },
      default: 'medium',
    },
    dueDate: {
      type: Date,
    },
    tags: {
      // Array of strings — allows flexible categorisation without a
      // separate Tags collection. Good enough for a task manager; for
      // a full tagging system you'd use a separate model with refs.
      type: [String],
    },
    attachment: {
      type: String, // File path set by the upload endpoint
    },
    user: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'User',
      required: [true, 'Task must belong to a user'],
      index: true, // Single-field index for fast "all my tasks" queries
    },
  },
  {
    // timestamps: true automatically adds createdAt and updatedAt fields
    // managed by Mongoose — no need to handle them manually.
    timestamps: true,
    // Enable virtuals in JSON output. By default Mongoose strips virtuals
    // when you call .toJSON() (which Express uses for res.json()). Without
    // this, the isOverdue virtual would never appear in API responses.
    toJSON: { virtuals: true },
    toObject: { virtuals: true },
  }
);

// ── Compound index ───────────────────────────────────────────────────
// Most queries filter by user AND status (e.g. "show me my in-progress
// tasks"). A compound index on {user, status} makes these queries fast
// without needing to scan the whole collection.
TaskSchema.index({ user: 1, status: 1 });

// ── Virtual: isOverdue ───────────────────────────────────────────────
// Virtuals are computed properties that aren't stored in MongoDB. They're
// recalculated every time the document is accessed. Perfect for derived
// data like "is this task past its due date?"
TaskSchema.virtual('isOverdue').get(function () {
  if (!this.dueDate) return false;
  return this.status !== 'done' && new Date() > this.dueDate;
});

// ── Pre-find hooks — auto-populate user ──────────────────────────────
// These hooks run before find() and findOne() queries, automatically
// populating the user reference with just the name field. This saves
// you from writing .populate() in every controller query.
// Note: we use a regular function (not arrow) to access `this` (the query).
TaskSchema.pre(/^find/, function (next) {
  this.populate({
    path: 'user',
    select: 'name',
  });
  next();
});

// ── Static method — task stats aggregation ───────────────────────────
// Statics are called on the Model itself (Task.getTaskStats), not on
// a document instance. Use them for operations that work across the
// collection. This aggregation pipeline groups tasks by status and
// counts them — useful for dashboard widgets.
TaskSchema.statics.getTaskStats = async function (userId) {
  // The aggregation pipeline is MongoDB's way of doing complex queries
  // that SQL databases handle with GROUP BY. Each stage transforms the
  // data and passes it to the next stage.
  const stats = await this.aggregate([
    // Stage 1: Filter to only this user's tasks
    { $match: { user: new mongoose.Types.ObjectId(userId) } },
    // Stage 2: Group by status and count
    {
      $group: {
        _id: '$status',
        count: { $sum: 1 },
      },
    },
    // Stage 3: Reshape for a cleaner API response
    {
      $project: {
        _id: 0,
        status: '$_id',
        count: 1,
      },
    },
  ]);

  // Transform the array into a more usable object:
  // [ {status: 'todo', count: 3} ] => { todo: 3, 'in-progress': 0, done: 0 }
  const result = {
    todo: 0,
    'in-progress': 0,
    done: 0,
    total: 0,
  };

  stats.forEach((stat) => {
    result[stat.status] = stat.count;
    result.total += stat.count;
  });

  return result;
};

module.exports = mongoose.model('Task', TaskSchema);
