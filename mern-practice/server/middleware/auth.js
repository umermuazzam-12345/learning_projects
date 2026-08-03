const jwt = require('jsonwebtoken');
const User = require('../models/User');

// ── Protect routes ────────────────────────────────────────────────────
// This middleware sits in front of any route that requires a logged-in
// user. It enforces the "Authorization: Bearer <token>" convention,
// which is the de-facto standard for SPAs and mobile clients (unlike
// cookie-based auth used in traditional server-rendered apps).

const protect = async (req, res, next) => {
  let token;

  // Check for the Authorization header with the Bearer scheme.
  // We split on space because the header looks like "Bearer eyJhbG..."
  if (
    req.headers.authorization &&
    req.headers.authorization.startsWith('Bearer')
  ) {
    token = req.headers.authorization.split(' ')[1];
  }

  if (!token) {
    return res.status(401).json({
      success: false,
      error: 'Not authorized — no token provided',
    });
  }

  try {
    // jwt.verify throws if the token is expired or tampered with.
    // The decoded payload contains { id, iat, exp } because that's
    // what we put in when signing (see User.getSignedJwtToken).
    const decoded = jwt.verify(token, process.env.JWT_SECRET);

    // Attach the full user document to the request so downstream
    // controllers can access req.user.id, req.user.role, etc.
    // without a second DB query.
    req.user = await User.findById(decoded.id);

    if (!req.user) {
      return res.status(401).json({
        success: false,
        error: 'Not authorized — user no longer exists',
      });
    }

    next();
  } catch (error) {
    return res.status(401).json({
      success: false,
      error: 'Not authorized — token is invalid or expired',
    });
  }
};

// ── Authorize by role ─────────────────────────────────────────────────
// Higher-order middleware. Pass one or more allowed roles, get back
// a middleware that rejects anyone whose role isn't in the list.
//
// MUST run AFTER `protect` because it relies on req.user being set.
//
// Usage:
//   router.delete('/users/:id', protect, authorize('admin'), deleteUser);
//   router.put('/posts/:id',    protect, authorize('admin', 'moderator'), editPost);

const authorize = (...allowedRoles) => {
  return (req, res, next) => {
    // Defensive check — should never happen if `protect` runs first.
    if (!req.user) {
      return res.status(401).json({
        success: false,
        error: 'Not authorized — no user on request',
      });
    }

    if (!allowedRoles.includes(req.user.role)) {
      // 403 Forbidden — the user IS authenticated, but their role isn't
      // permitted. Compare to 401 (not authenticated) which means we
      // don't know who they are.
      return res.status(403).json({
        success: false,
        error: `Role '${req.user.role}' is not authorized for this action`,
      });
    }

    next();
  };
};

module.exports = { protect, authorize };
