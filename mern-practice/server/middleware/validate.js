const { validationResult } = require('express-validator');

// ── Reusable validation middleware factory ────────────────────────────
// Instead of repeating the "run checks then inspect results" logic in
// every route, we wrap it in a higher-order function. Pass an array of
// express-validator checks and get back a ready-to-use middleware array.
//
// Usage in routes:
//   router.post('/register', validate([
//     body('email').isEmail(),
//     body('password').isLength({ min: 6 }),
//   ]), authController.register);

const validate = (validations) => {
  return async (req, res, next) => {
    // Run every validation check in parallel. This is more efficient
    // than running them sequentially — all checks execute against the
    // request, and then we inspect the collected results once.
    await Promise.all(validations.map((validation) => validation.run(req)));

    const errors = validationResult(req);

    // If no errors, move on to the controller.
    if (errors.isEmpty()) {
      return next();
    }

    // Return a 400 with a structured errors array. The frontend can
    // iterate over this to show per-field error messages.
    return res.status(400).json({
      success: false,
      errors: errors.array().map((err) => ({
        field: err.path,
        message: err.msg,
      })),
    });
  };
};

module.exports = validate;
