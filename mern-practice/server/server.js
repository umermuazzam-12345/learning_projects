const express = require('express');
const cors = require('cors');
const morgan = require('morgan');
const path = require('path');
const fs = require('fs');

// Load env vars FIRST — before any module that reads process.env.
// dotenv reads the .env file and injects variables into process.env.
// This must happen before importing db.js or any model that uses
// JWT_SECRET, MONGO_URI, etc.
require('dotenv').config();

const connectDB = require('./config/db');
const errorHandler = require('./middleware/errorHandler');

// Route files
const authRoutes = require('./routes/authRoutes');
const taskRoutes = require('./routes/taskRoutes');
const adminRoutes = require('./routes/adminRoutes');

// ── Connect to database ──────────────────────────────────────────────
connectDB();

const app = express();

// ── Middleware stack ──────────────────────────────────────────────────
// Order matters! Middleware executes top-to-bottom. CORS and parsing
// must come before routes, and the error handler must come after.

// CORS — allows the React frontend (running on a different port) to
// make requests to this API. Without this, browsers block cross-origin
// requests due to the Same-Origin Policy.
app.use(cors());

// Request logging — morgan('dev') outputs colourised, concise logs
// like "POST /api/auth/login 200 15ms". Only in development because
// production usually uses a structured logger (e.g. Winston, Pino).
if (process.env.NODE_ENV === 'development') {
  app.use(morgan('dev'));
}

// Body parsing — express.json() parses incoming JSON payloads and
// makes them available at req.body. Without this, req.body is undefined.
app.use(express.json());

// URL-encoded parsing — for form submissions (e.g. Postman form-data
// without files). extended:true allows nested objects.
app.use(express.urlencoded({ extended: true }));

// Static files — serve uploaded files. When a request comes in for
// /uploads/filename.png, Express serves it from the uploads/ directory.
// Ensure the uploads directory exists.
const uploadsDir = path.join(__dirname, 'uploads');
if (!fs.existsSync(uploadsDir)) {
  fs.mkdirSync(uploadsDir, { recursive: true });
}
app.use('/uploads', express.static(uploadsDir));

// ── Mount routes ─────────────────────────────────────────────────────
// All auth routes are prefixed with /api/auth, task routes with /api/tasks.
// This keeps the route files clean — they only define the sub-paths.
app.use('/api/auth', authRoutes);
app.use('/api/tasks', taskRoutes);
app.use('/api/admin', adminRoutes);

// ── Health check endpoint ────────────────────────────────────────────
// Useful for monitoring tools and load balancers to verify the server
// is running without hitting a "real" endpoint.
app.get('/api/health', (req, res) => {
  res.status(200).json({
    success: true,
    message: 'API is running',
    environment: process.env.NODE_ENV,
    timestamp: new Date().toISOString(),
  });
});

// ── 404 handler ──────────────────────────────────────────────────────
// Catches requests to routes that don't exist. Must come after all
// route definitions but before the error handler.
app.use((req, res) => {
  res.status(404).json({
    success: false,
    error: `Route not found: ${req.method} ${req.originalUrl}`,
  });
});

// ── Global error handler ─────────────────────────────────────────────
// Must be the LAST app.use(). Express identifies error-handling middleware
// by its 4-parameter signature (err, req, res, next).
app.use(errorHandler);

// ── Start server ─────────────────────────────────────────────────────
const PORT = process.env.PORT || 5000;

const server = app.listen(PORT, () => {
  console.log(
    `Server running in ${process.env.NODE_ENV} mode on port ${PORT}`
  );
});

// ── Handle unhandled promise rejections ──────────────────────────────
// Safety net for async errors that aren't caught by try/catch or .catch().
// Without this, the process would crash with an UnhandledPromiseRejection
// warning (or error in Node 15+). We log and gracefully shut down.
process.on('unhandledRejection', (err) => {
  console.error(`Unhandled Rejection: ${err.message}`);
  // Close the server gracefully, then exit. server.close() stops
  // accepting new connections and waits for existing ones to finish.
  server.close(() => process.exit(1));
});
