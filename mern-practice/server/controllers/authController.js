const User = require('../models/User');

// ── Helper: send token response ──────────────────────────────────────
// Extracted into a helper because both register and login need to create
// a token and send the same response shape. DRY principle — if you ever
// change the response format (e.g. add refresh tokens), you do it once.
const sendTokenResponse = (user, statusCode, res) => {
  const token = user.getSignedJwtToken();

  // Remove password from the response object. Even though select:false
  // hides it in queries, after .save() the document still has it in memory.
  const userObj = user.toObject();
  delete userObj.password;

  res.status(statusCode).json({
    success: true,
    token,
    user: userObj,
  });
};

// @desc    Register a new user
// @route   POST /api/auth/register
// @access  Public
const register = async (req, res, next) => {
  try {
    const { name, email, password } = req.body;

    const user = await User.create({ name, email, password });

    // 201 = "Created" — more semantically correct than 200 for resource creation
    sendTokenResponse(user, 201, res);
  } catch (error) {
    // Pass to the global error handler which knows how to format
    // Mongoose validation errors, duplicate keys, etc.
    next(error);
  }
};

// @desc    Login user
// @route   POST /api/auth/login
// @access  Public
const login = async (req, res, next) => {
  try {
    const { email, password } = req.body;

    // Validate that email and password were provided. We do this here
    // in addition to express-validator because the validator checks the
    // format, while this checks presence for the auth logic.
    if (!email || !password) {
      return res.status(400).json({
        success: false,
        error: 'Please provide email and password',
      });
    }

    // select('+password') overrides the select:false on the schema.
    // We need the hash to compare, but it's excluded by default to
    // prevent accidental leaks in other queries.
    const user = await User.findOne({ email }).select('+password');

    if (!user) {
      // Use a generic message for both "user not found" and "wrong password"
      // to prevent user enumeration attacks. An attacker shouldn't be able
      // to discover which emails are registered.
      return res.status(401).json({
        success: false,
        error: 'Invalid credentials',
      });
    }

    const isMatch = await user.matchPassword(password);

    if (!isMatch) {
      return res.status(401).json({
        success: false,
        error: 'Invalid credentials',
      });
    }

    sendTokenResponse(user, 200, res);
  } catch (error) {
    next(error);
  }
};

// @desc    Get currently logged-in user
// @route   GET /api/auth/me
// @access  Private
const getMe = async (req, res, next) => {
  try {
    // req.user is set by the auth middleware — no DB query needed here
    // because the middleware already fetched the full user document.
    const user = await User.findById(req.user.id);

    res.status(200).json({
      success: true,
      data: user,
    });
  } catch (error) {
    next(error);
  }
};

// @desc    Update profile (name / email)
// @route   PUT /api/auth/profile
// @access  Private
const updateProfile = async (req, res, next) => {
  try {
    // Whitelist updatable fields. NEVER trust req.body wholesale —
    // a malicious client could try to pass { role: 'admin' } or
    // { password: '...' } and bypass our security model.
    const fieldsToUpdate = {};
    if (req.body.name) fieldsToUpdate.name = req.body.name;
    if (req.body.email) fieldsToUpdate.email = req.body.email;

    const user = await User.findByIdAndUpdate(req.user.id, fieldsToUpdate, {
      new: true,
      runValidators: true,
    });

    res.status(200).json({
      success: true,
      data: user,
    });
  } catch (error) {
    next(error);
  }
};

// @desc    Update avatar
// @route   PUT /api/auth/avatar
// @access  Private
const updateAvatar = async (req, res, next) => {
  try {
    if (!req.file) {
      return res.status(400).json({
        success: false,
        error: 'Please upload an image file',
      });
    }

    // Save the filename to the user document. The actual file is
    // already on disk — multer wrote it before this handler ran.
    const user = await User.findByIdAndUpdate(
      req.user.id,
      { avatar: req.file.filename },
      { new: true, runValidators: true }
    );

    res.status(200).json({
      success: true,
      data: user,
    });
  } catch (error) {
    next(error);
  }
};

module.exports = { register, login, getMe, updateProfile, updateAvatar };
