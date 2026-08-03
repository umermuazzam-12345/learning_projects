# 05 — Authentication & Security

Security is not a feature you add later — it's baked into every layer. This section covers JWT authentication, password hashing, and the essential security middlewares every Node.js app needs.

---

## JWT Authentication Flow

```
1. User signs up → password is hashed and stored
2. User logs in  → server verifies password, returns JWT access token + refresh token
3. User makes requests → sends JWT in Authorization header
4. Server validates JWT → extracts user ID, attaches to req.user
5. Token expires → client uses refresh token to get a new access token
```

---

## Password Hashing with bcrypt

**Never store plain-text passwords.** Use bcrypt — it's slow by design, making brute-force attacks impractical.

### In the User Model — `src/models/user.model.js`

```js
const mongoose = require('mongoose');
const bcrypt = require('bcrypt');

const userSchema = new mongoose.Schema(
  {
    name: {
      type: String,
      required: [true, 'Name is required'],
      trim: true,
      maxlength: 50,
    },
    email: {
      type: String,
      required: [true, 'Email is required'],
      unique: true,
      lowercase: true,
      trim: true,
    },
    password: {
      type: String,
      required: [true, 'Password is required'],
      minlength: 8,
      select: false, // Never return password in queries by default
    },
    role: {
      type: String,
      enum: ['user', 'admin'],
      default: 'user',
    },
    refreshToken: {
      type: String,
      select: false,
    },
  },
  { timestamps: true }
);

// Hash password before saving
userSchema.pre('save', async function (next) {
  // Only hash if password was modified (not on every save)
  if (!this.isModified('password')) return next();

  const salt = await bcrypt.genSalt(12);
  this.password = await bcrypt.hash(this.password, salt);
  next();
});

// Instance method to compare passwords
userSchema.methods.comparePassword = async function (candidatePassword) {
  return bcrypt.compare(candidatePassword, this.password);
};

module.exports = mongoose.model('User', userSchema);
```

**Why `select: false`?** — By default, `User.find()` will NOT include the password field. You must explicitly request it with `.select('+password')` when needed (during login).

---

## JWT Token Generation

### `src/services/auth.service.js`

```js
const jwt = require('jsonwebtoken');
const config = require('../config');
const User = require('../models/user.model');
const ApiError = require('../utils/ApiError');

// Generate access token (short-lived)
const generateAccessToken = (userId) => {
  return jwt.sign({ id: userId }, config.jwt.secret, {
    expiresIn: '15m', // Short-lived for security
  });
};

// Generate refresh token (long-lived)
const generateRefreshToken = (userId) => {
  return jwt.sign({ id: userId }, config.jwt.secret, {
    expiresIn: '7d',
  });
};

const register = async (userData) => {
  const existingUser = await User.findOne({ email: userData.email });
  if (existingUser) {
    throw new ApiError(409, 'Email already registered');
  }

  const user = await User.create(userData);

  const accessToken = generateAccessToken(user._id);
  const refreshToken = generateRefreshToken(user._id);

  // Store refresh token in DB (hashed ideally, plain for simplicity here)
  user.refreshToken = refreshToken;
  await user.save({ validateBeforeSave: false });

  // Remove password from response
  const userResponse = user.toObject();
  delete userResponse.password;
  delete userResponse.refreshToken;

  return { user: userResponse, accessToken, refreshToken };
};

const login = async (email, password) => {
  // Explicitly select password (it's excluded by default)
  const user = await User.findOne({ email }).select('+password');

  if (!user || !(await user.comparePassword(password))) {
    // Vague message on purpose — don't reveal which field is wrong
    throw new ApiError(401, 'Invalid email or password');
  }

  const accessToken = generateAccessToken(user._id);
  const refreshToken = generateRefreshToken(user._id);

  user.refreshToken = refreshToken;
  await user.save({ validateBeforeSave: false });

  const userResponse = user.toObject();
  delete userResponse.password;
  delete userResponse.refreshToken;

  return { user: userResponse, accessToken, refreshToken };
};

const refreshAccessToken = async (incomingRefreshToken) => {
  if (!incomingRefreshToken) {
    throw new ApiError(401, 'Refresh token is required');
  }

  // Verify the refresh token
  const decoded = jwt.verify(incomingRefreshToken, config.jwt.secret);

  const user = await User.findById(decoded.id).select('+refreshToken');
  if (!user) {
    throw new ApiError(401, 'Invalid refresh token');
  }

  // Check if the refresh token matches what's stored in DB
  if (user.refreshToken !== incomingRefreshToken) {
    throw new ApiError(401, 'Refresh token expired or used');
  }

  // Generate new tokens
  const accessToken = generateAccessToken(user._id);
  const newRefreshToken = generateRefreshToken(user._id);

  user.refreshToken = newRefreshToken;
  await user.save({ validateBeforeSave: false });

  return { accessToken, refreshToken: newRefreshToken };
};

const logout = async (userId) => {
  // Clear the refresh token from DB
  await User.findByIdAndUpdate(userId, { refreshToken: null });
};

module.exports = { register, login, refreshAccessToken, logout };
```

---

## Auth Middleware — `src/api/middlewares/auth.middleware.js`

```js
const jwt = require('jsonwebtoken');
const config = require('../../config');
const User = require('../../models/user.model');
const ApiError = require('../../utils/ApiError');
const asyncHandler = require('../../utils/asyncHandler');

// Verify JWT and attach user to request
const auth = asyncHandler(async (req, res, next) => {
  const authHeader = req.headers.authorization;

  if (!authHeader || !authHeader.startsWith('Bearer ')) {
    throw new ApiError(401, 'Access token is required');
  }

  const token = authHeader.split(' ')[1];

  const decoded = jwt.verify(token, config.jwt.secret);
  const user = await User.findById(decoded.id);

  if (!user) {
    throw new ApiError(401, 'User no longer exists');
  }

  req.user = user;
  next();
});

// Role-based authorization
const authorize = (...roles) => {
  return (req, res, next) => {
    if (!roles.includes(req.user.role)) {
      throw new ApiError(403, 'You do not have permission to perform this action');
    }
    next();
  };
};

module.exports = { auth, authorize };
```

Usage in routes:

```js
const { auth, authorize } = require('../middlewares/auth.middleware');

// Any authenticated user
router.get('/profile', auth, userController.getProfile);

// Admin only
router.delete('/users/:id', auth, authorize('admin'), userController.deleteUser);
```

---

## Sending Tokens — Cookies vs Headers

### Option A: HTTP-Only Cookies (More Secure)

```js
// In auth controller after login
const loginController = asyncHandler(async (req, res) => {
  const { accessToken, refreshToken, user } = await authService.login(
    req.body.email,
    req.body.password
  );

  const cookieOptions = {
    httpOnly: true,     // JavaScript cannot access it (prevents XSS theft)
    secure: config.env === 'production', // HTTPS only in production
    sameSite: 'strict', // Prevents CSRF
    maxAge: 7 * 24 * 60 * 60 * 1000, // 7 days
  };

  res
    .cookie('refreshToken', refreshToken, cookieOptions)
    .status(200)
    .json(new ApiResponse(200, { user, accessToken }, 'Login successful'));
});
```

### Option B: Authorization Header (Simpler for SPAs)

```js
// Client sends token in every request:
// Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Recommendation**: Use HTTP-only cookies for the refresh token (more secure) and send the access token in the response body (frontend stores it in memory — NOT localStorage).

---

## Essential Security Middlewares

### Install security packages:

```bash
npm install helmet cors express-rate-limit express-mongo-sanitize hpp
```

### `src/app.js` — Security Setup

```js
const express = require('express');
const helmet = require('helmet');
const cors = require('cors');
const rateLimit = require('express-rate-limit');
const mongoSanitize = require('express-mongo-sanitize');
const hpp = require('hpp');
const config = require('./config');

const app = express();

// 1. Helmet — Sets various HTTP security headers
//    Prevents: XSS, clickjacking, MIME sniffing, etc.
app.use(helmet());

// 2. CORS — Control which origins can call your API
app.use(
  cors({
    origin: config.clientUrl,     // e.g., 'http://localhost:3000'
    credentials: true,            // Allow cookies to be sent
    methods: ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'],
    allowedHeaders: ['Content-Type', 'Authorization'],
  })
);

// 3. Rate Limiting — Prevent brute-force and DDoS
const generalLimiter = rateLimit({
  windowMs: 15 * 60 * 1000,  // 15 minutes
  max: 100,                    // 100 requests per window per IP
  message: {
    success: false,
    message: 'Too many requests, please try again later.',
  },
  standardHeaders: true,
  legacyHeaders: false,
});
app.use('/api', generalLimiter);

// Stricter rate limit for auth routes
const authLimiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  max: 10,  // Only 10 login attempts per 15 minutes
  message: {
    success: false,
    message: 'Too many login attempts, please try again later.',
  },
});
app.use('/api/v1/auth', authLimiter);

// 4. Body Parser — with size limits
app.use(express.json({ limit: '10kb' }));  // Prevent large payload attacks
app.use(express.urlencoded({ extended: true, limit: '10kb' }));

// 5. MongoDB Query Injection Prevention
//    Removes $ and . from req.body, req.query, req.params
//    Without this: { "email": { "$gt": "" } } could bypass auth
app.use(mongoSanitize());

// 6. HTTP Parameter Pollution Prevention
//    Without this: ?sort=price&sort=name could crash sorting logic
app.use(hpp({
  whitelist: ['price', 'rating'], // Allow duplicates for these fields
}));
```

### What each package does:

| Package | Protects Against |
|---------|-----------------|
| `helmet` | XSS, clickjacking, MIME sniffing, insecure HTTP headers |
| `cors` | Unauthorized cross-origin requests |
| `express-rate-limit` | Brute-force attacks, DDoS |
| `express-mongo-sanitize` | NoSQL injection (`{ "$gt": "" }`) |
| `hpp` | HTTP parameter pollution |

---

## Additional Security Best Practices

### 1. Never expose sensitive data in responses

```js
// BAD
res.json(user); // includes password hash, tokens, internal fields

// GOOD — always select/filter fields
const user = await User.findById(id).select('-password -refreshToken -__v');
```

### 2. Validate and limit file uploads

```js
const multer = require('multer');

const upload = multer({
  limits: {
    fileSize: 5 * 1024 * 1024, // 5MB max
  },
  fileFilter: (req, file, cb) => {
    const allowedTypes = ['image/jpeg', 'image/png', 'image/webp'];
    if (allowedTypes.includes(file.mimetype)) {
      cb(null, true);
    } else {
      cb(new ApiError(400, 'Only JPEG, PNG and WebP images are allowed'));
    }
  },
});
```

### 3. Use parameterized queries (Mongoose does this by default)

```js
// Mongoose automatically parameterizes — this is safe:
User.findOne({ email: userInput });

// If using raw MongoDB driver, always use parameters:
db.collection('users').findOne({ email: userInput }); // safe
// Never build query strings manually
```

### 4. Set security-related HTTP headers manually if needed

```js
// Prevent caching of sensitive responses
res.set('Cache-Control', 'no-store');
res.set('Pragma', 'no-cache');
```

---

## Security Checklist

- [ ] Passwords hashed with bcrypt (salt rounds >= 12)
- [ ] JWT with short expiry + refresh token rotation
- [ ] HTTP-only cookies for refresh tokens
- [ ] Helmet for security headers
- [ ] CORS restricted to known origins
- [ ] Rate limiting on all endpoints (stricter on auth)
- [ ] Request body size limits
- [ ] NoSQL injection prevention
- [ ] Input validation on all endpoints
- [ ] Sensitive fields excluded from responses (`select: false`)
- [ ] HTTPS enforced in production
- [ ] Dependencies regularly audited (`npm audit`)

---

## Key Takeaways

1. **Hash passwords with bcrypt** — never store plain text
2. **Use short-lived access tokens + long-lived refresh tokens** — limits damage if a token leaks
3. **Apply security middlewares early** — helmet, cors, rate-limit before any routes
4. **Sanitize all inputs** — protect against NoSQL injection and XSS
5. **Never reveal whether the email or password was wrong** — "Invalid email or password" is intentionally vague
