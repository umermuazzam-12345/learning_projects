const express = require('express');
const { body } = require('express-validator');
const {
  getTasks,
  getTask,
  createTask,
  updateTask,
  deleteTask,
  getTaskStats,
  uploadAttachment,
} = require('../controllers/taskController');
const { protect } = require('../middleware/auth');
const validate = require('../middleware/validate');
const upload = require('../utils/multerConfig');

const router = express.Router();

// ── Apply auth middleware to ALL routes in this file ──────────────────
// router.use() applies middleware to every route defined after this line.
// This is cleaner than adding `protect` to each route individually and
// makes it impossible to accidentally forget it on a new route.
router.use(protect);

// ── GET /api/tasks/stats ─────────────────────────────────────────────
// IMPORTANT: This route MUST be defined BEFORE /:id routes. Express
// matches routes top-down, so "/stats" would be treated as an :id
// parameter if /:id came first (it would try to find a task with
// id="stats" and fail with a CastError).
router.get('/stats', getTaskStats);

// ── GET /api/tasks ───────────────────────────────────────────────────
// Supports query params: ?status=todo&priority=high&search=deploy
//                        &sort=-dueDate&page=1&limit=10
router.get('/', getTasks);

// ── POST /api/tasks ──────────────────────────────────────────────────
router.post(
  '/',
  validate([
    body('title')
      .trim()
      .notEmpty()
      .withMessage('Title is required')
      .isLength({ max: 100 })
      .withMessage('Title cannot exceed 100 characters'),
    body('status')
      .optional()
      .isIn(['todo', 'in-progress', 'done'])
      .withMessage('Status must be todo, in-progress, or done'),
    body('priority')
      .optional()
      .isIn(['low', 'medium', 'high'])
      .withMessage('Priority must be low, medium, or high'),
    body('description')
      .optional()
      .isLength({ max: 500 })
      .withMessage('Description cannot exceed 500 characters'),
  ]),
  createTask
);

// ── GET /api/tasks/:id ───────────────────────────────────────────────
router.get('/:id', getTask);

// ── PUT /api/tasks/:id ───────────────────────────────────────────────
router.put('/:id', updateTask);

// ── DELETE /api/tasks/:id ────────────────────────────────────────────
router.delete('/:id', deleteTask);

// ── PUT /api/tasks/:id/attachment ────────────────────────────────────
// upload.single('file') tells multer to expect a single file in a form
// field named "file". Multer processes the multipart form data and
// makes the file available at req.file.
router.put('/:id/attachment', upload.single('file'), uploadAttachment);

module.exports = router;
