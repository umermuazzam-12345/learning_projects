const express = require('express');
const {
  getAllUsers,
  updateUserRole,
  deleteUser,
  getSystemStats,
  getAllTasks,
} = require('../controllers/adminController');
const { protect, authorize } = require('../middleware/auth');

const router = express.Router();

// ── All admin routes require: 1) authentication, 2) admin role ───────
// router.use() applies these to EVERY route in this file. Defence in
// depth — even if a future maintainer forgets to add it on a new route,
// the guard is already there.
router.use(protect);
router.use(authorize('admin'));

router.get('/stats', getSystemStats);
router.get('/users', getAllUsers);
router.put('/users/:id/role', updateUserRole);
router.delete('/users/:id', deleteUser);
router.get('/tasks', getAllTasks);

module.exports = router;
