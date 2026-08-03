// ── Global error handler ──────────────────────────────────────────────
// Express recognises a middleware with 4 parameters as an error handler.
// By centralising error handling here we avoid try/catch blocks in every
// controller — instead controllers just call next(error) or throw, and
// this middleware translates the error into a consistent JSON response.

const errorHandler = (err, req, res, next) => {
  // Clone the error properties we care about. We don't mutate the
  // original error because that can cause unexpected side effects.
  let error = {
    message: err.message || 'Server Error',
    statusCode: err.statusCode || 500,
  };

  // Log the full error in development for debugging.
  if (process.env.NODE_ENV === 'development') {
    console.error('Error:', err);
  }

  // ── Mongoose bad ObjectId (CastError) ──────────────────────────────
  // Happens when a route like /tasks/:id receives "abc" instead of a
  // valid 24-character hex string. Mongoose tries to cast it and fails.
  if (err.name === 'CastError') {
    error.message = `Resource not found with id: ${err.value}`;
    error.statusCode = 404;
  }

  // ── Mongoose duplicate key (code 11000) ────────────────────────────
  // Triggered by unique index violations, e.g. registering with an
  // email that already exists. We extract the field name from the
  // keyValue object so the client gets a meaningful message.
  if (err.code === 11000) {
    const field = Object.keys(err.keyValue).join(', ');
    error.message = `Duplicate value entered for: ${field}`;
    error.statusCode = 400;
  }

  // ── Mongoose validation error ──────────────────────────────────────
  // Fired when a required field is missing, a value is out of enum
  // range, etc. We collect all individual validation messages into one.
  if (err.name === 'ValidationError') {
    const messages = Object.values(err.errors).map((val) => val.message);
    error.message = messages.join('. ');
    error.statusCode = 400;
  }

  res.status(error.statusCode).json({
    success: false,
    error: error.message,
    // Include the stack trace only in development — never leak it to
    // production clients because it can expose file paths and internals.
    ...(process.env.NODE_ENV === 'development' && { stack: err.stack }),
  });
};

module.exports = errorHandler;
