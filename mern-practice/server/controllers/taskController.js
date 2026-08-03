const Task = require('../models/Task');
const upload = require('../utils/multerConfig');

// @desc    Get all tasks for the logged-in user
// @route   GET /api/tasks
// @access  Private
const getTasks = async (req, res, next) => {
  try {
    // ── Build the query filter ──────────────────────────────────────
    // Start with the user filter — a user should ONLY see their own tasks.
    const filter = { user: req.user.id };

    // Optional status filter: ?status=in-progress
    if (req.query.status) {
      filter.status = req.query.status;
    }

    // Optional priority filter: ?priority=high
    if (req.query.priority) {
      filter.priority = req.query.priority;
    }

    // Search by title using regex: ?search=deploy
    // The 'i' flag makes it case-insensitive. In production with large
    // datasets, consider MongoDB text indexes or Atlas Search instead
    // of regex — regex can't use indexes efficiently for leading wildcards.
    if (req.query.search) {
      filter.title = { $regex: req.query.search, $options: 'i' };
    }

    // ── Sorting ─────────────────────────────────────────────────────
    // Two query formats are accepted:
    //   1. ?sort=-dueDate          (single field with optional - prefix)
    //   2. ?sortBy=dueDate&sortOrder=desc  (separate fields, frontend style)
    // Default: newest first. We whitelist sortable fields to prevent
    // injection of arbitrary MongoDB expressions.
    const allowedSortFields = ['createdAt', 'dueDate', 'priority', 'status', 'title'];
    let sortBy = '-createdAt'; // default

    if (req.query.sort) {
      const sortField = req.query.sort.replace(/^-/, '');
      if (allowedSortFields.includes(sortField)) {
        sortBy = req.query.sort;
      }
    } else if (req.query.sortBy && allowedSortFields.includes(req.query.sortBy)) {
      const prefix = req.query.sortOrder === 'desc' ? '-' : '';
      sortBy = `${prefix}${req.query.sortBy}`;
    }

    // ── Pagination ──────────────────────────────────────────────────
    // ?page=2&limit=10. Defaults: page 1, 10 items per page.
    // parseInt with radix 10 to avoid octal interpretation of "08", "09".
    const page = parseInt(req.query.page, 10) || 1;
    const limit = parseInt(req.query.limit, 10) || 10;
    const skip = (page - 1) * limit;

    // Get total count for pagination metadata (before applying skip/limit)
    const total = await Task.countDocuments(filter);

    const tasks = await Task.find(filter)
      .sort(sortBy)
      .skip(skip)
      .limit(limit);

    // ── Build pagination metadata ───────────────────────────────────
    // Tells the frontend whether there are more pages in either direction.
    const pagination = {};

    if (skip + limit < total) {
      pagination.next = { page: page + 1, limit };
    }

    if (page > 1) {
      pagination.prev = { page: page - 1, limit };
    }

    pagination.totalPages = Math.ceil(total / limit);

    res.status(200).json({
      success: true,
      count: tasks.length,
      pagination,
      data: tasks,
    });
  } catch (error) {
    next(error);
  }
};

// @desc    Get single task by ID
// @route   GET /api/tasks/:id
// @access  Private
const getTask = async (req, res, next) => {
  try {
    const task = await Task.findById(req.params.id);

    if (!task) {
      return res.status(404).json({
        success: false,
        error: 'Task not found',
      });
    }

    // Ownership check — a user should not be able to read another
    // user's tasks. We compare strings because ObjectIds are objects
    // and === would always be false.
    if (task.user._id.toString() !== req.user.id) {
      return res.status(403).json({
        success: false,
        error: 'Not authorized to access this task',
      });
    }

    res.status(200).json({
      success: true,
      data: task,
    });
  } catch (error) {
    next(error);
  }
};

// @desc    Create a new task
// @route   POST /api/tasks
// @access  Private
const createTask = async (req, res, next) => {
  try {
    // Attach the logged-in user's ID to the task. The client never
    // sends the user field — we derive it from the auth token. This
    // prevents users from creating tasks under someone else's account.
    req.body.user = req.user.id;

    const task = await Task.create(req.body);

    res.status(201).json({
      success: true,
      data: task,
    });
  } catch (error) {
    next(error);
  }
};

// @desc    Update a task
// @route   PUT /api/tasks/:id
// @access  Private
const updateTask = async (req, res, next) => {
  try {
    let task = await Task.findById(req.params.id);

    if (!task) {
      return res.status(404).json({
        success: false,
        error: 'Task not found',
      });
    }

    // Ownership check
    if (task.user._id.toString() !== req.user.id) {
      return res.status(403).json({
        success: false,
        error: 'Not authorized to update this task',
      });
    }

    // findByIdAndUpdate with { new: true } returns the UPDATED document.
    // runValidators ensures schema validations (enum, maxlength, etc.)
    // also run on updates, not just on creation.
    task = await Task.findByIdAndUpdate(req.params.id, req.body, {
      new: true,
      runValidators: true,
    });

    res.status(200).json({
      success: true,
      data: task,
    });
  } catch (error) {
    next(error);
  }
};

// @desc    Delete a task
// @route   DELETE /api/tasks/:id
// @access  Private
const deleteTask = async (req, res, next) => {
  try {
    const task = await Task.findById(req.params.id);

    if (!task) {
      return res.status(404).json({
        success: false,
        error: 'Task not found',
      });
    }

    // Ownership check
    if (task.user._id.toString() !== req.user.id) {
      return res.status(403).json({
        success: false,
        error: 'Not authorized to delete this task',
      });
    }

    // Use deleteOne() instead of remove() — remove() is deprecated in
    // Mongoose 7+. findByIdAndDelete is also an option but since we
    // already have the document, deleteOne is cleaner.
    await task.deleteOne();

    res.status(200).json({
      success: true,
      data: {},
    });
  } catch (error) {
    next(error);
  }
};

// @desc    Get task statistics (counts by status)
// @route   GET /api/tasks/stats
// @access  Private
const getTaskStats = async (req, res, next) => {
  try {
    // Uses the static method defined on the Task model. Statics are
    // the right place for aggregation logic because they keep the
    // controller thin and the model reusable.
    const stats = await Task.getTaskStats(req.user.id);

    res.status(200).json({
      success: true,
      data: stats,
    });
  } catch (error) {
    next(error);
  }
};

// @desc    Upload an attachment for a task
// @route   PUT /api/tasks/:id/attachment
// @access  Private
const uploadAttachment = async (req, res, next) => {
  try {
    const task = await Task.findById(req.params.id);

    if (!task) {
      return res.status(404).json({
        success: false,
        error: 'Task not found',
      });
    }

    // Ownership check
    if (task.user._id.toString() !== req.user.id) {
      return res.status(403).json({
        success: false,
        error: 'Not authorized to update this task',
      });
    }

    if (!req.file) {
      return res.status(400).json({
        success: false,
        error: 'Please upload a file',
      });
    }

    // Save the file path to the task document. The actual file is
    // already written to disk by multer before this code runs.
    task.attachment = req.file.filename;
    await task.save();

    res.status(200).json({
      success: true,
      data: task,
    });
  } catch (error) {
    next(error);
  }
};

module.exports = {
  getTasks,
  getTask,
  createTask,
  updateTask,
  deleteTask,
  getTaskStats,
  uploadAttachment,
};
