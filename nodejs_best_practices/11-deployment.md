# 11 — Deployment & CI/CD

Your app works locally. Now ship it reliably to production. This section covers Docker, PM2, health checks, graceful shutdown, and CI/CD with GitHub Actions.

---

## Docker — Containerize Your App

### `Dockerfile`

```dockerfile
# Stage 1: Install dependencies
FROM node:20-alpine AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --only=production

# Stage 2: Run the application
FROM node:20-alpine
WORKDIR /app

# Create a non-root user for security
RUN addgroup -S appgroup && adduser -S appuser -G appgroup

# Copy dependencies from stage 1
COPY --from=deps /app/node_modules ./node_modules
COPY . .

# Don't run as root
USER appuser

EXPOSE 5000

# Use node directly, not npm (npm adds overhead and doesn't forward signals)
CMD ["node", "src/server.js"]
```

### Why multi-stage builds?
- Stage 1 installs dependencies (including build tools)
- Stage 2 copies only what's needed (smaller image, no dev dependencies)
- Result: ~150MB instead of ~500MB

### `.dockerignore`

```
node_modules
npm-debug.log
.git
.env
.env.*
logs
tests
coverage
.vscode
README.md
```

### `docker-compose.yml` — Local Development

```yaml
version: '3.8'

services:
  app:
    build: .
    ports:
      - '5000:5000'
    environment:
      - NODE_ENV=development
      - PORT=5000
      - MONGODB_URI=mongodb://mongo:27017/myapp
      - JWT_SECRET=dev-secret-change-in-production-min-32-chars
      - CLIENT_URL=http://localhost:3000
    depends_on:
      - mongo
      - redis
    volumes:
      - .:/app            # Hot reload: changes on host reflect in container
      - /app/node_modules # Don't overwrite container's node_modules

  mongo:
    image: mongo:7
    ports:
      - '27017:27017'
    volumes:
      - mongo_data:/data/db

  redis:
    image: redis:7-alpine
    ports:
      - '6379:6379'

volumes:
  mongo_data:
```

```bash
# Start everything
docker compose up -d

# View logs
docker compose logs -f app

# Rebuild after changing Dockerfile
docker compose up -d --build

# Stop everything
docker compose down
```

---

## PM2 — Process Manager for Production

PM2 keeps your app running, restarts on crash, and handles clustering.

```bash
npm install -g pm2
```

### `ecosystem.config.js`

```js
module.exports = {
  apps: [
    {
      name: 'my-app',
      script: 'src/server.js',
      instances: 'max',         // One instance per CPU core
      exec_mode: 'cluster',     // Cluster mode for load balancing
      autorestart: true,
      max_memory_restart: '500M', // Restart if memory exceeds 500MB
      env: {
        NODE_ENV: 'development',
      },
      env_production: {
        NODE_ENV: 'production',
      },
      // Log configuration
      error_file: 'logs/pm2-error.log',
      out_file: 'logs/pm2-out.log',
      merge_logs: true,
      log_date_format: 'YYYY-MM-DD HH:mm:ss',
    },
  ],
};
```

```bash
# Start in production
pm2 start ecosystem.config.js --env production

# View status
pm2 status

# View logs
pm2 logs

# Restart with zero downtime
pm2 reload my-app

# Monitor CPU/memory in real-time
pm2 monit
```

---

## Health Check Endpoint

Every production app needs a health check. Load balancers, Docker, and Kubernetes use it to know if your app is alive.

### `src/api/routes/health.routes.js`

```js
const express = require('express');
const router = express.Router();
const mongoose = require('mongoose');

router.get('/health', (req, res) => {
  const healthCheck = {
    status: 'ok',
    timestamp: new Date().toISOString(),
    uptime: process.uptime(),
    environment: process.env.NODE_ENV,
    memoryUsage: {
      rss: `${Math.round(process.memoryUsage().rss / 1024 / 1024)} MB`,
      heapUsed: `${Math.round(process.memoryUsage().heapUsed / 1024 / 1024)} MB`,
    },
  };

  // Check database connection
  if (mongoose.connection.readyState === 1) {
    healthCheck.database = 'connected';
  } else {
    healthCheck.status = 'degraded';
    healthCheck.database = 'disconnected';
    return res.status(503).json(healthCheck);
  }

  res.status(200).json(healthCheck);
});

module.exports = router;
```

Mount it outside the `/api/v1` prefix so it's easy to hit:

```js
// app.js
app.use(healthRoutes); // GET /health
app.use('/api/v1', routes);
```

### Docker health check

```dockerfile
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD wget --no-verbose --tries=1 --spider http://localhost:5000/health || exit 1
```

---

## Graceful Shutdown

When your app receives a shutdown signal (deploy, restart, scaling down), it should finish in-flight requests before exiting.

### Already shown in `server.js`, but here's the complete pattern:

```js
const startServer = async () => {
  await connectDB();

  const server = app.listen(config.port, () => {
    logger.info(`Server running on port ${config.port}`);
  });

  // Graceful shutdown handler
  const shutdown = (signal) => {
    logger.info(`${signal} received. Starting graceful shutdown...`);

    // Stop accepting new connections
    server.close(() => {
      logger.info('HTTP server closed.');

      // Close database connections
      mongoose.connection.close(false, () => {
        logger.info('MongoDB connection closed.');
        process.exit(0);
      });
    });

    // Force shutdown after 30 seconds if graceful shutdown hangs
    setTimeout(() => {
      logger.error('Forced shutdown — graceful shutdown timed out');
      process.exit(1);
    }, 30000);
  };

  process.on('SIGTERM', () => shutdown('SIGTERM'));
  process.on('SIGINT', () => shutdown('SIGINT'));
};
```

---

## CI/CD with GitHub Actions

### `.github/workflows/ci.yml`

```yaml
name: CI

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest

    strategy:
      matrix:
        node-version: [18, 20]

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Setup Node.js ${{ matrix.node-version }}
        uses: actions/setup-node@v4
        with:
          node-version: ${{ matrix.node-version }}
          cache: 'npm'

      - name: Install dependencies
        run: npm ci

      - name: Run linter
        run: npm run lint

      - name: Run tests
        run: npm test

      - name: Run tests with coverage
        run: npm run test:coverage

  build:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Build Docker image
        run: docker build -t my-app:${{ github.sha }} .

      # Add deployment steps here (push to registry, deploy to cloud, etc.)
```

### What the pipeline does:

1. **On every push/PR**: Lint → Test → Coverage
2. **On merge to main**: Build Docker image → (Deploy)

---

## Environment-Based Deployment Checklist

### Development
- [ ] `docker compose up` works
- [ ] Hot reload enabled
- [ ] Debug logging on
- [ ] `.env` file with local values

### Staging
- [ ] Mirrors production environment
- [ ] Uses production-like data (anonymized)
- [ ] CI/CD deploys automatically from `develop` branch

### Production
- [ ] Environment variables set in platform (not `.env` files)
- [ ] HTTPS enforced
- [ ] PM2 or Docker with restart policies
- [ ] Health checks configured
- [ ] Logging to external service (not just files)
- [ ] Rate limiting enabled
- [ ] Error monitoring (Sentry, etc.)
- [ ] Database backups scheduled
- [ ] `NODE_ENV=production`

---

## `package.json` Scripts

```json
{
  "scripts": {
    "start": "node src/server.js",
    "dev": "nodemon src/server.js",
    "test": "jest --detectOpenHandles --forceExit",
    "test:watch": "jest --watch",
    "test:coverage": "jest --coverage",
    "lint": "eslint src/",
    "lint:fix": "eslint src/ --fix",
    "format": "prettier --write \"src/**/*.js\"",
    "docker:up": "docker compose up -d",
    "docker:down": "docker compose down",
    "docker:logs": "docker compose logs -f app"
  }
}
```

---

## Key Takeaways

1. **Dockerize early** — consistent environments across dev, CI, and production
2. **Use PM2 in production** — clustering, auto-restart, monitoring
3. **Always have a health check** — load balancers and orchestrators need it
4. **Graceful shutdown** — finish in-flight requests before exiting
5. **CI/CD from day one** — lint, test, build on every push
6. **Never use `npm start` in Docker** — use `node` directly to receive signals properly
