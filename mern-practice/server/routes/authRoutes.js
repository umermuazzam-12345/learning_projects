const express = require('express');
const { body } = require('express-validator');
const {
  register,
  login,
  getMe,
  updateProfile,
  updateAvatar,
} = require('../controllers/authController');
const { protect } = require('../middleware/auth');
const validate = require('../middleware/validate');
const upload = require('../utils/multerConfig');

const router = express.Router();

// ── POST /api/auth/register ──────────────────────────────────────────
// Public. Creates a new user and returns a JWT.
// Validation runs BEFORE the controller — if it fails, the controller
// never executes. This is more efficient than validating inside the
// controller and keeps concerns separated.
router.post(
  '/register',
  validate([
    body('name')
      .trim()
      .notEmpty()
      .withMessage('Name is required')
      .isLength({ max: 50 })
      .withMessage('Name cannot exceed 50 characters'),
    body('email')
      .isEmail()
      .withMessage('Please provide a valid email')
      .normalizeEmail(), // Sanitiser — lowercases domain part
    body('password')
      .isLength({ min: 6 })
      .withMessage('Password must be at least 6 characters'),
  ]),
  register
);

// ── POST /api/auth/login ─────────────────────────────────────────────
// Public. Authenticates a user and returns a JWT.
router.post(
  '/login',
  validate([
    body('email').isEmail().withMessage('Please provide a valid email'),
    body('password').notEmpty().withMessage('Password is required'),
  ]),
  login
);

// ── GET /api/auth/me ─────────────────────────────────────────────────
// Private. Returns the currently authenticated user's profile.
// The protect middleware verifies the JWT and attaches req.user.
router.get('/me', protect, getMe);

// ── PUT /api/auth/profile ────────────────────────────────────────────
// Private. Updates the authenticated user's name and/or email.
router.put(
  '/profile',
  protect,
  validate([
    body('name')
      .optional()
      .trim()
      .notEmpty()
      .withMessage('Name cannot be empty')
      .isLength({ max: 50 })
      .withMessage('Name cannot exceed 50 characters'),
    body('email')
      .optional()
      .isEmail()
      .withMessage('Please provide a valid email')
      .normalizeEmail(),
  ]),
  updateProfile
);

// ── PUT /api/auth/avatar ─────────────────────────────────────────────
// Private. Uploads a new avatar image. The frontend sends the file
// in a form field named "avatar" (multipart/form-data).
router.put('/avatar', protect, upload.single('avatar'), updateAvatar);

module.exports = router;
