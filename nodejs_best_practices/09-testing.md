# 09 — Testing Strategies

If it's not tested, it's broken — you just don't know it yet. This section covers what to test, how to structure tests, and practical patterns with Jest and Supertest.

---

## The Testing Pyramid

```
        ╱ ╲
       ╱ E2E ╲          Few — slow, expensive, test full flows
      ╱───────╲
     ╱Integration╲      Some — test layers working together
    ╱─────────────╲
   ╱    Unit Tests  ╲    Many — fast, isolated, test single functions
  ╱─────────────────╲
```

| Type | What It Tests | Speed | Quantity |
|------|--------------|-------|----------|
| **Unit** | Single function/method in isolation | Fast | Many |
| **Integration** | Multiple layers together (API → DB) | Medium | Some |
| **E2E** | Full user flows through the real app | Slow | Few |

---

## Setup

```bash
npm install --save-dev jest supertest mongodb-memory-server
```

### `package.json`

```json
{
  "scripts": {
    "test": "jest --detectOpenHandles --forceExit",
    "test:watch": "jest --watch",
    "test:coverage": "jest --coverage"
  }
}
```

### `jest.config.js`

```js
module.exports = {
  testEnvironment: 'node',
  testMatch: ['**/tests/**/*.test.js'],
  coveragePathIgnorePatterns: ['/node_modules/', '/tests/'],
  setupFilesAfterSetup: ['./tests/setup.js'],
  // Timeout for async tests (default 5s is often too short for DB tests)
  testTimeout: 10000,
};
```

### `tests/setup.js` — In-Memory MongoDB for Tests

```js
const mongoose = require('mongoose');
const { MongoMemoryServer } = require('mongodb-memory-server');

let mongoServer;

// Before all tests: start in-memory MongoDB
beforeAll(async () => {
  mongoServer = await MongoMemoryServer.create();
  const uri = mongoServer.getUri();
  await mongoose.connect(uri);
});

// After each test: clear all collections
afterEach(async () => {
  const collections = mongoose.connection.collections;
  for (const key in collections) {
    await collections[key].deleteMany({});
  }
});

// After all tests: disconnect and stop MongoDB
afterAll(async () => {
  await mongoose.disconnect();
  await mongoServer.stop();
});
```

**Why in-memory MongoDB?** — It's fast, isolated (each test run starts clean), and doesn't require a running MongoDB instance. Great for CI/CD.

---

## Unit Tests

Unit tests verify a single function in isolation. Mock all external dependencies.

### Testing a service — `tests/unit/user.service.test.js`

```js
const userService = require('../../src/services/user.service');
const User = require('../../src/models/user.model');
const ApiError = require('../../src/utils/ApiError');

describe('User Service', () => {
  describe('getUserById', () => {
    it('should return user when found', async () => {
      // Arrange: create a user in the test DB
      const userData = {
        name: 'John Doe',
        email: 'john@example.com',
        password: 'Password123',
      };
      const createdUser = await User.create(userData);

      // Act: call the service
      const user = await userService.getUserById(createdUser._id);

      // Assert: verify the result
      expect(user).toBeDefined();
      expect(user.name).toBe('John Doe');
      expect(user.email).toBe('john@example.com');
      expect(user.password).toBeUndefined(); // Password should be excluded
    });

    it('should throw 404 when user not found', async () => {
      // Arrange: use a non-existent ID
      const fakeId = '507f1f77bcf86cd799439011';

      // Act & Assert: should throw ApiError
      await expect(userService.getUserById(fakeId)).rejects.toThrow(ApiError);
      await expect(userService.getUserById(fakeId)).rejects.toMatchObject({
        statusCode: 404,
        message: 'User not found',
      });
    });
  });

  describe('updateUser', () => {
    it('should update user fields', async () => {
      const user = await User.create({
        name: 'John',
        email: 'john@example.com',
        password: 'Password123',
      });

      const updated = await userService.updateUser(user._id, {
        name: 'John Updated',
      });

      expect(updated.name).toBe('John Updated');
      expect(updated.email).toBe('john@example.com'); // unchanged
    });

    it('should not allow updating role via updateUser', async () => {
      const user = await User.create({
        name: 'John',
        email: 'john@example.com',
        password: 'Password123',
        role: 'user',
      });

      const updated = await userService.updateUser(user._id, {
        role: 'admin', // Attempting to escalate privileges
      });

      expect(updated.role).toBe('user'); // Should still be 'user'
    });
  });
});
```

### Testing utility functions — `tests/unit/ApiError.test.js`

```js
const ApiError = require('../../src/utils/ApiError');

describe('ApiError', () => {
  it('should create an error with status code and message', () => {
    const error = new ApiError(404, 'Not found');

    expect(error.statusCode).toBe(404);
    expect(error.message).toBe('Not found');
    expect(error.success).toBe(false);
    expect(error.isOperational).toBe(true);
    expect(error).toBeInstanceOf(Error);
  });

  it('should include validation errors array', () => {
    const errors = [
      { field: 'email', message: 'Invalid email' },
      { field: 'name', message: 'Name is required' },
    ];
    const error = new ApiError(400, 'Validation Error', errors);

    expect(error.errors).toHaveLength(2);
    expect(error.errors[0].field).toBe('email');
  });

  it('should capture stack trace', () => {
    const error = new ApiError(500, 'Server error');
    expect(error.stack).toBeDefined();
  });
});
```

---

## Integration Tests

Integration tests verify that multiple layers work together. Test your API endpoints through HTTP.

### Testing API endpoints — `tests/integration/auth.test.js`

```js
const request = require('supertest');
const app = require('../../src/app');
const User = require('../../src/models/user.model');

describe('Auth Endpoints', () => {
  describe('POST /api/v1/auth/register', () => {
    it('should register a new user', async () => {
      const res = await request(app)
        .post('/api/v1/auth/register')
        .send({
          name: 'John Doe',
          email: 'john@example.com',
          password: 'Password123',
          confirmPassword: 'Password123',
        });

      expect(res.status).toBe(201);
      expect(res.body.success).toBe(true);
      expect(res.body.data.user.email).toBe('john@example.com');
      expect(res.body.data.accessToken).toBeDefined();
      expect(res.body.data.user.password).toBeUndefined(); // No password in response

      // Verify user was actually saved to DB
      const user = await User.findOne({ email: 'john@example.com' });
      expect(user).toBeDefined();
    });

    it('should return 409 if email already exists', async () => {
      // Arrange: create a user first
      await User.create({
        name: 'Existing User',
        email: 'john@example.com',
        password: 'Password123',
      });

      // Act: try to register with the same email
      const res = await request(app)
        .post('/api/v1/auth/register')
        .send({
          name: 'John Doe',
          email: 'john@example.com',
          password: 'Password123',
          confirmPassword: 'Password123',
        });

      expect(res.status).toBe(409);
      expect(res.body.success).toBe(false);
    });

    it('should return 400 with validation errors for invalid input', async () => {
      const res = await request(app)
        .post('/api/v1/auth/register')
        .send({
          name: '', // Too short
          email: 'not-an-email',
          password: '123', // Too short, no uppercase
        });

      expect(res.status).toBe(400);
      expect(res.body.errors).toBeDefined();
      expect(res.body.errors.length).toBeGreaterThan(0);
    });
  });

  describe('POST /api/v1/auth/login', () => {
    beforeEach(async () => {
      // Create a user to log in with
      await User.create({
        name: 'John Doe',
        email: 'john@example.com',
        password: 'Password123',
      });
    });

    it('should login with valid credentials', async () => {
      const res = await request(app)
        .post('/api/v1/auth/login')
        .send({
          email: 'john@example.com',
          password: 'Password123',
        });

      expect(res.status).toBe(200);
      expect(res.body.data.accessToken).toBeDefined();
      expect(res.body.data.user.email).toBe('john@example.com');
    });

    it('should return 401 with wrong password', async () => {
      const res = await request(app)
        .post('/api/v1/auth/login')
        .send({
          email: 'john@example.com',
          password: 'WrongPassword123',
        });

      expect(res.status).toBe(401);
      expect(res.body.message).toBe('Invalid email or password');
    });
  });
});
```

### Testing protected routes — `tests/integration/user.test.js`

```js
const request = require('supertest');
const app = require('../../src/app');
const User = require('../../src/models/user.model');
const jwt = require('jsonwebtoken');
const config = require('../../src/config');

describe('User Endpoints', () => {
  let authToken;
  let testUser;

  beforeEach(async () => {
    // Create a user and generate a token
    testUser = await User.create({
      name: 'Test User',
      email: 'test@example.com',
      password: 'Password123',
    });
    authToken = jwt.sign({ id: testUser._id }, config.jwt.secret, {
      expiresIn: '1h',
    });
  });

  describe('GET /api/v1/users/me', () => {
    it('should return current user profile', async () => {
      const res = await request(app)
        .get('/api/v1/users/me')
        .set('Authorization', `Bearer ${authToken}`);

      expect(res.status).toBe(200);
      expect(res.body.data.email).toBe('test@example.com');
    });

    it('should return 401 without auth token', async () => {
      const res = await request(app).get('/api/v1/users/me');

      expect(res.status).toBe(401);
    });

    it('should return 401 with invalid token', async () => {
      const res = await request(app)
        .get('/api/v1/users/me')
        .set('Authorization', 'Bearer invalid-token-here');

      expect(res.status).toBe(401);
    });
  });
});
```

---

## Test Helpers and Fixtures

### `tests/fixtures/user.fixture.js`

```js
const mongoose = require('mongoose');
const jwt = require('jsonwebtoken');
const config = require('../../src/config');

const userOne = {
  _id: new mongoose.Types.ObjectId(),
  name: 'Alice',
  email: 'alice@example.com',
  password: 'Password123',
  role: 'user',
};

const admin = {
  _id: new mongoose.Types.ObjectId(),
  name: 'Admin',
  email: 'admin@example.com',
  password: 'Password123',
  role: 'admin',
};

const userOneToken = jwt.sign({ id: userOne._id }, config.jwt.secret, {
  expiresIn: '1h',
});

const adminToken = jwt.sign({ id: admin._id }, config.jwt.secret, {
  expiresIn: '1h',
});

module.exports = { userOne, admin, userOneToken, adminToken };
```

---

## What to Test — Prioritization

Focus on the highest-value tests first:

### Must Test (Critical Paths)

- Authentication (register, login, token refresh)
- Authorization (role-based access)
- Core business logic (order creation, payment processing)
- Input validation (malformed data, edge cases)
- Error handling (404s, server errors)

### Should Test

- CRUD operations for each resource
- Pagination and filtering
- Edge cases (empty arrays, very long strings, special characters)

### Nice to Have

- Performance under load
- Email sending (mock the email service)
- File upload handling

---

## Test Naming Convention

Use descriptive names that read like sentences:

```js
// Pattern: should [expected behavior] when [condition]
it('should return 404 when user does not exist');
it('should hash password before saving');
it('should not allow updating role to admin');
it('should return paginated results with correct metadata');
```

---

## Running Tests

```bash
# Run all tests
npm test

# Run tests in watch mode (re-run on file change)
npm run test:watch

# Run with coverage report
npm run test:coverage

# Run a specific test file
npx jest tests/integration/auth.test.js

# Run tests matching a pattern
npx jest --grep "should register"
```

### Coverage Report

```
--------------------|---------|----------|---------|---------|
File                | % Stmts | % Branch | % Funcs | % Lines |
--------------------|---------|----------|---------|---------|
All files           |   85.2  |    78.4  |   90.1  |   85.2  |
 services/          |   92.3  |    85.7  |   95.0  |   92.3  |
 controllers/       |   80.1  |    72.0  |   88.0  |   80.1  |
 middlewares/       |   78.5  |    70.2  |   85.0  |   78.5  |
--------------------|---------|----------|---------|---------|
```

Aim for 80%+ coverage on critical paths. Don't chase 100% — diminishing returns on trivial code.

---

## Key Takeaways

1. **Use the testing pyramid** — many unit tests, some integration, few E2E
2. **Use in-memory MongoDB** — fast, isolated, no external dependencies
3. **Test the behavior, not the implementation** — your tests should survive refactors
4. **Create test fixtures** — reusable users, tokens, and test data
5. **Test error cases too** — validation failures, auth failures, 404s are just as important as happy paths
6. **Run tests in CI** — every push should run the full test suite
