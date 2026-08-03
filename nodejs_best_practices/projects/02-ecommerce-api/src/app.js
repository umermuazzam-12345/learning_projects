const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const rateLimit = require('express-rate-limit');
const mongoSanitize = require('express-mongo-sanitize');
const hpp = require('hpp');
const compression = require('compression');
const morgan = require('morgan');
const cookieParser = require('cookie-parser');
const config = require('./config');
const logger = require('./utils/logger');
const v1Routes = require('./api/routes/v1');
const errorHandler = require('./api/middlewares/errorHandler.middleware');
const requestId = require('./api/middlewares/requestId.middleware');
const ApiError = require('./utils/ApiError');
const mongoose = require('mongoose');

const app = express();

// Request ID tracking
app.use(requestId);

// Security middlewares
app.use(helmet());
app.use(
  cors({
    origin: config.clientUrl,
    credentials: true,
    methods: ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'],
    allowedHeaders: ['Content-Type', 'Authorization'],
  })
);

// Rate limiting
const generalLimiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  max: 100,
  message: { success: false, message: 'Too many requests, try again later' },
  standardHeaders: true,
  legacyHeaders: false,
});
app.use('/api', generalLimiter);

const authLimiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  max: 10,
  message: { success: false, message: 'Too many auth attempts, try again later' },
});
app.use('/api/v1/auth', authLimiter);

// Body parser
app.use(express.json({ limit: '10kb' }));
app.use(express.urlencoded({ extended: true, limit: '10kb' }));

// Cookie parser (for refresh tokens)
try {
  app.use(require('cookie-parser')());
} catch {
  // cookie-parser is optional, refresh tokens can be sent in body
}

// Security: sanitize and prevent pollution
app.use(mongoSanitize());
app.use(hpp({ whitelist: ['price', 'category'] }));

// Compression
app.use(compression());

// HTTP logging
const morganStream = { write: (message) => logger.http(message.trim()) };
app.use(
  morgan(':method :url :status :res[content-length] - :response-time ms', {
    stream: morganStream,
  })
);

// Health check
app.get('/health', (req, res) => {
  const health = {
    status: 'ok',
    timestamp: new Date().toISOString(),
    uptime: process.uptime(),
    environment: config.env,
    database: mongoose.connection.readyState === 1 ? 'connected' : 'disconnected',
  };

  if (health.database !== 'connected') {
    health.status = 'degraded';
    return res.status(503).json(health);
  }

  res.status(200).json(health);
});

// API routes (versioned)
app.use('/api/v1', v1Routes);

// 404 handler
app.use((req, res, next) => {
  next(new ApiError(404, `Route not found: ${req.originalUrl}`));
});

// Global error handler (must be last)
app.use(errorHandler);

module.exports = app;
