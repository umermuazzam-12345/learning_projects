# 07 — Validation & Sanitization

**Validate** = Is the data correct? (right type, format, range)  
**Sanitize** = Is the data safe? (no injection, no XSS)

Never trust user input. Validate everything at the API boundary before it reaches your business logic.

---

## Why Not Rely on Mongoose Validation Alone?

Mongoose validation happens at the **model layer** — deep inside your app. By then, bad data has already traveled through routes, controllers, and services. 

Validate at the **entry point** (middleware) so:
- Bad requests are rejected immediately (fast feedback)
- Services and models receive clean, predictable data
- Error messages are user-friendly (not Mongoose error dumps)

```
Request → Validation Middleware → Controller → Service → Model
            ↑ Reject here                        ↑ Don't wait until here
```

---

## Joi — Schema-Based Validation

Joi is the most popular validation library for Node.js. It defines schemas that describe the expected shape of data.

```bash
npm install joi
```

### Defining Validation Schemas — `src/api/validators/auth.validator.js`

```js
const Joi = require('joi');

const registerSchema = Joi.object({
  name: Joi.string().trim().min(2).max(50).required().messages({
    'string.min': 'Name must be at least 2 characters',
    'string.max': 'Name cannot exceed 50 characters',
    'any.required': 'Name is required',
  }),
  email: Joi.string().email().lowercase().trim().required().messages({
    'string.email': 'Please provide a valid email',
    'any.required': 'Email is required',
  }),
  password: Joi.string()
    .min(8)
    .max(128)
    .pattern(/^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/)
    .required()
    .messages({
      'string.min': 'Password must be at least 8 characters',
      'string.pattern.base':
        'Password must contain at least one uppercase letter, one lowercase letter, and one number',
      'any.required': 'Password is required',
    }),
  confirmPassword: Joi.string()
    .valid(Joi.ref('password'))
    .required()
    .messages({
      'any.only': 'Passwords do not match',
      'any.required': 'Please confirm your password',
    }),
});

const loginSchema = Joi.object({
  email: Joi.string().email().required().messages({
    'string.email': 'Please provide a valid email',
    'any.required': 'Email is required',
  }),
  password: Joi.string().required().messages({
    'any.required': 'Password is required',
  }),
});

module.exports = { registerSchema, loginSchema };
```

### `src/api/validators/user.validator.js`

```js
const Joi = require('joi');

const getUserSchema = Joi.object({
  params: Joi.object({
    id: Joi.string()
      .pattern(/^[0-9a-fA-F]{24}$/) // Valid MongoDB ObjectId
      .required()
      .messages({
        'string.pattern.base': 'Invalid user ID format',
      }),
  }),
});

const updateUserSchema = Joi.object({
  params: Joi.object({
    id: Joi.string()
      .pattern(/^[0-9a-fA-F]{24}$/)
      .required(),
  }),
  body: Joi.object({
    name: Joi.string().trim().min(2).max(50),
    email: Joi.string().email().lowercase().trim(),
    // Password change should be a separate endpoint
  }).min(1), // At least one field must be provided
});

const listUsersSchema = Joi.object({
  query: Joi.object({
    page: Joi.number().integer().min(1).default(1),
    limit: Joi.number().integer().min(1).max(100).default(10),
    sort: Joi.string().valid('createdAt', '-createdAt', 'name', '-name').default('-createdAt'),
    search: Joi.string().trim().max(100).allow(''),
  }),
});

module.exports = { getUserSchema, updateUserSchema, listUsersSchema };
```

---

## Validation Middleware — `src/api/middlewares/validate.middleware.js`

This is the glue between Joi schemas and Express routes:

```js
const Joi = require('joi');
const ApiError = require('../../utils/ApiError');

/**
 * Validates request data against a Joi schema.
 * Can validate req.body, req.query, and req.params.
 *
 * @param {Joi.ObjectSchema} schema - Joi schema to validate against
 * @param {string} source - Which part of req to validate: 'body', 'query', 'params', or 'all'
 */
const validate = (schema, source = 'body') => {
  return (req, res, next) => {
    let dataToValidate;

    if (source === 'all') {
      // Validate body, query, and params together
      dataToValidate = {
        body: req.body,
        query: req.query,
        params: req.params,
      };
    } else {
      dataToValidate = req[source];
    }

    const { error, value } = schema.validate(dataToValidate, {
      abortEarly: false,   // Return ALL errors, not just the first one
      stripUnknown: true,  // Remove fields not in the schema
      convert: true,       // Convert types where possible (string "5" → number 5)
    });

    if (error) {
      const errors = error.details.map((detail) => ({
        field: detail.path.join('.'),
        message: detail.message.replace(/"/g, ''),
      }));
      return next(new ApiError(400, 'Validation Error', errors));
    }

    // Replace request data with validated (and sanitized) data
    if (source === 'all') {
      req.body = value.body;
      req.query = value.query;
      req.params = value.params;
    } else {
      req[source] = value;
    }

    next();
  };
};

module.exports = validate;
```

### Usage in Routes

```js
const validate = require('../middlewares/validate.middleware');
const { registerSchema, loginSchema } = require('../validators/auth.validator');
const { getUserSchema, updateUserSchema, listUsersSchema } = require('../validators/user.validator');

// Validate request body
router.post('/auth/register', validate(registerSchema), authController.register);
router.post('/auth/login', validate(loginSchema), authController.login);

// Validate params
router.get('/users/:id', auth, validate(getUserSchema, 'all'), userController.getUserById);

// Validate body + params
router.put('/users/:id', auth, validate(updateUserSchema, 'all'), userController.updateUser);

// Validate query string
router.get('/users', auth, validate(listUsersSchema, 'all'), userController.listUsers);
```

---

## Zod — Alternative to Joi (TypeScript-Friendly)

If you prefer TypeScript or want type inference, Zod is an excellent alternative:

```bash
npm install zod
```

```js
const { z } = require('zod');

const registerSchema = z.object({
  name: z.string().min(2).max(50).trim(),
  email: z.string().email().toLowerCase().trim(),
  password: z
    .string()
    .min(8)
    .max(128)
    .regex(/^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/, 
      'Must contain uppercase, lowercase, and number'),
  confirmPassword: z.string(),
}).refine((data) => data.password === data.confirmPassword, {
  message: 'Passwords do not match',
  path: ['confirmPassword'],
});

// Zod validate middleware
const validateZod = (schema) => (req, res, next) => {
  const result = schema.safeParse(req.body);
  if (!result.success) {
    const errors = result.error.errors.map((e) => ({
      field: e.path.join('.'),
      message: e.message,
    }));
    return next(new ApiError(400, 'Validation Error', errors));
  }
  req.body = result.data; // Cleaned data
  next();
};
```

### Joi vs Zod Quick Comparison

| Feature | Joi | Zod |
|---------|-----|-----|
| TypeScript inference | Manual | Automatic |
| Bundle size | Larger | Smaller |
| Custom messages | Built-in | `.message()` or `.refine()` |
| Ecosystem | Mature, widely used | Growing fast |
| Learning curve | Lower | Lower |

Both are excellent choices. Joi is more established; Zod is newer and TypeScript-native.

---

## Sanitization — Cleaning Input

Validation checks format; sanitization removes dangerous content.

### 1. `stripUnknown: true` in Joi

This is the first layer — it removes any fields not defined in the schema:

```js
// If schema only defines { name, email }, and user sends:
// { name: "John", email: "john@test.com", role: "admin", isVerified: true }
// After validation with stripUnknown: true, you get:
// { name: "John", email: "john@test.com" }
// "role" and "isVerified" are silently removed — mass assignment prevented
```

### 2. MongoDB Injection Prevention

Already covered in the security section, but here's the reminder:

```bash
npm install express-mongo-sanitize
```

```js
const mongoSanitize = require('express-mongo-sanitize');
app.use(mongoSanitize()); // Removes $ and . from user input
```

Without this, an attacker could send:

```json
{ "email": { "$gt": "" }, "password": { "$gt": "" } }
```

This would match the first user in the database and potentially bypass authentication.

### 3. XSS Prevention

```bash
npm install xss
```

```js
const xss = require('xss');

// Sanitize user-generated content before storing
const createComment = async (userId, data) => {
  const comment = await Comment.create({
    user: userId,
    text: xss(data.text), // Strips <script> tags, event handlers, etc.
  });
  return comment;
};
```

Use XSS sanitization for any field that will be rendered as HTML (comments, bios, descriptions). For fields that are never rendered as HTML, Joi's `trim()` and `stripUnknown` are sufficient.

---

## Validation Error Response Format

When validation fails, the error response should tell the client exactly what's wrong:

```json
{
  "success": false,
  "statusCode": 400,
  "message": "Validation Error",
  "errors": [
    {
      "field": "email",
      "message": "Please provide a valid email"
    },
    {
      "field": "password",
      "message": "Password must be at least 8 characters"
    },
    {
      "field": "confirmPassword",
      "message": "Passwords do not match"
    }
  ]
}
```

This format lets frontend developers map errors to specific form fields.

---

## Common Validation Patterns

### MongoDB ObjectId

```js
const objectId = Joi.string().pattern(/^[0-9a-fA-F]{24}$/);
```

### Pagination

```js
const paginationSchema = Joi.object({
  page: Joi.number().integer().min(1).default(1),
  limit: Joi.number().integer().min(1).max(100).default(10),
});
```

### Date range

```js
const dateRangeSchema = Joi.object({
  startDate: Joi.date().iso(),
  endDate: Joi.date().iso().greater(Joi.ref('startDate')),
});
```

### Enum with custom message

```js
const statusSchema = Joi.string()
  .valid('pending', 'active', 'inactive')
  .messages({ 'any.only': 'Status must be one of: pending, active, inactive' });
```

---

## Key Takeaways

1. **Validate at the API boundary** — before data reaches controllers or services
2. **Use Joi or Zod** — schema-based validation is declarative and maintainable
3. **Return all errors at once** — `abortEarly: false` gives better UX
4. **Strip unknown fields** — prevents mass-assignment attacks
5. **Sanitize user-generated HTML** — use `xss` for content that will be rendered
6. **Consistent error format** — field + message so frontends can map errors to form fields
