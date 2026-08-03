const User = require('../models/User');
const Task = require('../models/Task');

// All handlers in this file are admin-only — that's enforced at the
// route layer with `authorize('admin')`. We don't re-check the role
// here because middleware-level enforcement is the single source of
// truth (DRY + harder to forget when adding new endpoints).

// @desc    List all users (paginated)
// @route   GET /api/admin/users
// @access  Admin
const getAllUsers = async (req, res, next) => {
  try {
    const page = parseInt(req.query.page, 10) || 1;
    const limit = parseInt(req.query.limit, 10) || 20;
    const skip = (page - 1) * limit;

    const total = await User.countDocuments();
    const users = await User.find()
      .sort('-createdAt')
      .skip(skip)
      .limit(limit);

    const pagination = { totalPages: Math.ceil(total / limit) };
    if (skip + limit < total) pagination.next = { page: page + 1, limit };
    if (page > 1) pagination.prev = { page: page - 1, limit };

    res.status(200).json({
      success: true,
      count: users.length,
      total,
      pagination,
      data: users,
    });
  } catch (error) {
    next(error);
  }
};

// @desc    Update a user's role
// @route   PUT /api/admin/users/:id/role
// @access  Admin
const updateUserRole = async (req, res, next) => {
  try {
    const { role } = req.body;

    if (!['user', 'admin'].includes(role)) {
      return res.status(400).json({
        success: false,
        error: "Role must be either 'user' or 'admin'",
      });
    }

    // Prevent an admin from accidentally demoting themselves and
    // locking everyone out (in a single-admin setup).
    if (req.params.id === req.user.id && role !== 'admin') {
      return res.status(400).json({
        success: false,
        error: 'You cannot demote yourself',
      });
    }

    const user = await User.findByIdAndUpdate(
      req.params.id,
      { role },
      { new: true, runValidators: true }
    );

    if (!user) {
      return res.status(404).json({
        success: false,
        error: 'User not found',
      });
    }

    res.status(200).json({
      success: true,
      data: user,
    });
  } catch (error) {
    next(error);
  }
};

// @desc    Delete a user (and cascade their tasks)
// @route   DELETE /api/admin/users/:id
// @access  Admin
const deleteUser = async (req, res, next) => {
  try {
    // Prevent self-deletion — admin shouldn't be able to wipe themselves.
    if (req.params.id === req.user.id) {
      return res.status(400).json({
        success: false,
        error: 'You cannot delete your own account',
      });
    }

    const user = await User.findById(req.params.id);
    if (!user) {
      return res.status(404).json({
        success: false,
        error: 'User not found',
      });
    }

    // Cascade delete: remove all tasks owned by this user. Without this
    // you'd have orphaned tasks pointing to a non-existent user — a
    // common source of bugs in production systems.
    await Task.deleteMany({ user: user._id });
    await user.deleteOne();

    res.status(200).json({
      success: true,
      data: {},
    });
  } catch (error) {
    next(error);
  }
};

// @desc    System-wide stats (for admin dashboard)
// @route   GET /api/admin/stats
// @access  Admin
const getSystemStats = async (req, res, next) => {
  try {
    // Run independent queries in parallel — Promise.all is faster than
    // awaiting each one sequentially.
    const [totalUsers, totalAdmins, totalTasks, tasksByStatus] = await Promise.all([
      User.countDocuments(),
      User.countDocuments({ role: 'admin' }),
      Task.countDocuments(),
      Task.aggregate([
        { $group: { _id: '$status', count: { $sum: 1 } } },
      ]),
    ]);

    // Reshape aggregation result into a friendlier object.
    const statusCounts = { todo: 0, 'in-progress': 0, done: 0 };
    tasksByStatus.forEach((s) => {
      statusCounts[s._id] = s.count;
    });

    res.status(200).json({
      success: true,
      data: {
        users: { total: totalUsers, admins: totalAdmins, regular: totalUsers - totalAdmins },
        tasks: { total: totalTasks, ...statusCounts },
      },
    });
  } catch (error) {
    next(error);
  }
};

// @desc    List all tasks system-wide (admins can see everyone's tasks)
// @route   GET /api/admin/tasks
// @access  Admin
const getAllTasks = async (req, res, next) => {
  try {
    const page = parseInt(req.query.page, 10) || 1;
    const limit = parseInt(req.query.limit, 10) || 20;
    const skip = (page - 1) * limit;

    const total = await Task.countDocuments();
    const tasks = await Task.find()
      .sort('-createdAt')
      .skip(skip)
      .limit(limit);

    const pagination = { totalPages: Math.ceil(total / limit) };
    if (skip + limit < total) pagination.next = { page: page + 1, limit };
    if (page > 1) pagination.prev = { page: page - 1, limit };

    res.status(200).json({
      success: true,
      count: tasks.length,
      total,
      pagination,
      data: tasks,
    });
  } catch (error) {
    next(error);
  }
};

module.exports = {
  getAllUsers,
  updateUserRole,
  deleteUser,
  getSystemStats,
  getAllTasks,
};
