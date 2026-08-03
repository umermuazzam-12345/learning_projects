# 02 — Environment & Configuration

Never hardcode secrets, ports, or database URLs. Configuration should come from the environment and be validated at startup.

---

## The Problem with Hardcoding

```js
// NEVER DO THIS
const mongoose = require('mongoose');
mongoose.connect('mongodb://admin:password123@localhost:27017/myapp');

// Or this
const jwt = require('jsonwebtoken');
const token = jwt.sign(payload, 'my-super-secret-key');
```

Hardcoded values cause:
- **Security risks**: Secrets end up in Git history
- **Deployment headaches**: Different values for dev/staging/prod
- **Team friction**: Every developer needs different local settings

---

## Step 1: Use `.env` Files

Install dotenv:

```bash
npm install dotenv
```

Create `.env` in the project root:

```env
# .env — NEVER commit this file
NODE_ENV=development
PORT=5000

# Database
MONGODB_URI=mongodb://localhost:27017/myapp

# JWT
JWT_SECRET=your-256-bit-secret-here
JWT_EXPIRES_IN=7d

# Email (example: SendGrid)
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USER=apikey
SMTP_PASS=SG.xxxxxxxxxxxxx

# Frontend URL (for CORS)
CLIENT_URL=http://localhost:3000
```

Create `.env.example` with the same keys but no real values — this DOES get committed:

```env
# .env.example — commit this as a template for other developers
NODE_ENV=development
PORT=5000
MONGODB_URI=mongodb://localhost:27017/myapp
JWT_SECRET=
JWT_EXPIRES_IN=7d
SMTP_HOST=
SMTP_PORT=
SMTP_USER=
SMTP_PASS=
CLIENT_URL=http://localhost:3000
```

Add `.env` to `.gitignore`:

```gitignore
.env
.env.local
.env.production
```

---

## Step 2: Create a Config Module with Validation

Don't scatter `process.env.XYZ` calls throughout your codebase. Centralize and validate.

### `src/config/index.js`

```js
const dotenv = require('dotenv');
const path = require('path');
const Joi = require('joi');

// Load .env file
dotenv.config({ path: path.resolve(process.cwd(), '.env') });

// Define a schema for ALL required environment variables
const envSchema = Joi.object({
  NODE_ENV: Joi.string()
    .valid('development', 'production', 'test')
    .default('development'),
  PORT: Joi.number().default(5000),
  MONGODB_URI: Joi.string().required().description('MongoDB connection string'),
  JWT_SECRET: Joi.string().required().min(32).description('JWT secret key'),
  JWT_EXPIRES_IN: Joi.string().default('7d'),
  SMTP_HOST: Joi.string().default(''),
  SMTP_PORT: Joi.number().default(587),
  SMTP_USER: Joi.string().default(''),
  SMTP_PASS: Joi.string().default(''),
  CLIENT_URL: Joi.string().default('http://localhost:3000'),
})
  .unknown(); // allow other env vars (PATH, HOME, etc.)

// Validate
const { error, value: envVars } = envSchema.validate(process.env);

if (error) {
  throw new Error(`Config validation error: ${error.message}`);
}

// Export a clean config object
module.exports = {
  env: envVars.NODE_ENV,
  port: envVars.PORT,
  mongoose: {
    url: envVars.MONGODB_URI,
  },
  jwt: {
    secret: envVars.JWT_SECRET,
    expiresIn: envVars.JWT_EXPIRES_IN,
  },
  email: {
    host: envVars.SMTP_HOST,
    port: envVars.SMTP_PORT,
    user: envVars.SMTP_USER,
    pass: envVars.SMTP_PASS,
  },
  clientUrl: envVars.CLIENT_URL,
};
```

### Why validate at startup?

If `JWT_SECRET` is missing, your app will start but silently fail when someone tries to log in. By validating at startup, the app **crashes immediately** with a clear error message — you find problems in seconds, not hours.

```
Config validation error: "JWT_SECRET" is required
```

---

## Step 3: Use the Config Object Everywhere

```js
// GOOD — single source of truth
const config = require('./config');

mongoose.connect(config.mongoose.url);
jwt.sign(payload, config.jwt.secret, { expiresIn: config.jwt.expiresIn });
app.listen(config.port);
```

```js
// BAD — scattered env access
mongoose.connect(process.env.MONGODB_URI);
jwt.sign(payload, process.env.JWT_SECRET);
app.listen(process.env.PORT || 5000);
```

Benefits of the centralized config:
- **Autocomplete**: Your editor can suggest `config.jwt.secret`
- **Validation**: Missing values crash early
- **Single source**: Change a default in one place, not twenty

---

## Environment-Specific Behavior

Use `config.env` to branch behavior, not to change logic:

```js
const config = require('./config');

// Conditional middleware
if (config.env === 'development') {
  const morgan = require('morgan');
  app.use(morgan('dev'));
}

// Conditional logging
const logger = require('./utils/logger');
// Logger level is set based on config.env internally
```

Avoid deeply nested `if (env === 'production')` blocks. If behavior varies significantly per environment, consider separate config files:

```
src/config/
├── index.js          # Main config (reads from env)
├── development.js    # Dev-only overrides
├── production.js     # Prod-only overrides
└── test.js           # Test-only overrides
```

---

## Secrets Management in Production

For production environments, `.env` files are not ideal. Use:

| Method | When to Use |
|--------|-------------|
| **Platform env vars** | Heroku, Railway, Render — set in the dashboard |
| **Docker secrets** | Docker Swarm deployments |
| **AWS Parameter Store / Secrets Manager** | AWS-hosted apps |
| **Vault (HashiCorp)** | Enterprise-grade secret management |
| **Kubernetes Secrets** | K8s deployments |

The code doesn't change — `process.env.JWT_SECRET` works the same whether it comes from a `.env` file or a Kubernetes secret.

---

## Key Takeaways

1. **Never commit secrets** — use `.env` files locally, platform env vars in production
2. **Always provide `.env.example`** — new developers can copy and fill in their values
3. **Validate all env vars at startup** — fail fast with clear errors
4. **Centralize config in one module** — no `process.env` scattered in business logic
5. **Keep environment-specific logic minimal** — the app should behave the same way regardless of environment, just with different values
