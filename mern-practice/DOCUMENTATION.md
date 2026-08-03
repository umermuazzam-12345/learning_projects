# MERN Stack Task Manager — Complete Project Documentation

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Key Features and Modules](#2-key-features-and-modules)
3. [Architecture and Folder Structure](#3-architecture-and-folder-structure)
4. [Backend Deep Dive](#4-backend-deep-dive)
5. [Frontend Deep Dive](#5-frontend-deep-dive)
6. [Best Practices and Design Patterns](#6-best-practices-and-design-patterns)
7. [Important Concepts — Backend](#7-important-concepts--backend)
8. [Important Concepts — Frontend](#8-important-concepts--frontend)
9. [What You Can Learn From This Project](#9-what-you-can-learn-from-this-project)
10. [Code Quality Insights and Notable Patterns](#10-code-quality-insights-and-notable-patterns)
11. [MERN Stack and System Design Concepts Demonstrated](#11-mern-stack-and-system-design-concepts-demonstrated)
12. [Interview Preparation Guide](#12-interview-preparation-guide)
13. [Example Interview Scenarios](#13-example-interview-scenarios)
14. [API Reference](#14-api-reference)

---

## 1. Project Overview

### What This Project Does

This is a **full-stack Task Manager application** built with the MERN stack (MongoDB, Express.js, React, Node.js). It allows users to register, log in, and manage personal tasks with features like filtering, sorting, pagination, file uploads, and dashboard analytics.

### Why a Task Manager?

A task manager is the ideal practice project because it naturally requires:

- **CRUD operations** — Create, Read, Update, Delete tasks
- **Authentication** — Users must register/login; each user sees only their own data
- **Relationships** — Tasks belong to Users (one-to-many)
- **Complex queries** — Filtering by status/priority, searching by title, sorting, pagination
- **File handling** — Avatar and attachment uploads
- **State management** — Multiple interconnected UI states (auth, tasks, filters, modals)
- **Form handling** — Multiple forms with validation on both client and server
- **Responsive UI** — Layout that works on desktop and mobile

### How It Works (Request Flow)

```
Browser (React on :3000)
    |
    |  HTTP request with JWT in Authorization header
    v
Express Server (:5000)
    |
    ├── CORS middleware (allows cross-origin)
    ├── JSON body parser (parses req.body)
    ├── Morgan logger (logs request)
    |
    ├── Route matcher (/api/auth/* or /api/tasks/*)
    |       |
    |       ├── Validation middleware (express-validator)
    |       ├── Auth middleware (JWT verification)
    |       └── Controller function (business logic)
    |               |
    |               v
    |           Mongoose Model
    |               |
    |               v
    |           MongoDB (localhost:27017)
    |
    └── Error handler middleware (formats error response)
```

---

## 2. Key Features and Modules

### Backend Modules

| Module | File(s) | Purpose |
|--------|---------|---------|
| **Server Entry** | `server.js` | Express app setup, middleware stack, route mounting, error handling |
| **Database** | `config/db.js` | MongoDB connection with Mongoose, event listeners, graceful shutdown |
| **User Model** | `models/User.js` | User schema with password hashing, JWT generation, password comparison |
| **Task Model** | `models/Task.js` | Task schema with virtuals, hooks, statics, compound indexes |
| **Auth Controller** | `controllers/authController.js` | Register, login, get current user |
| **Task Controller** | `controllers/taskController.js` | Full CRUD + filtering + pagination + sorting + file upload + stats |
| **Auth Middleware** | `middleware/auth.js` | JWT token verification, user attachment to request |
| **Error Handler** | `middleware/errorHandler.js` | Centralized error formatting (CastError, 11000, ValidationError) |
| **Validation** | `middleware/validate.js` | Reusable express-validator wrapper |
| **File Upload** | `utils/multerConfig.js` | Multer configuration for disk storage, file filtering, size limits |

### Frontend Modules

| Module | File(s) | Purpose |
|--------|---------|---------|
| **Auth Context** | `context/AuthContext.js` | Global auth state with useReducer (login, register, logout, loadUser) |
| **Task Context** | `context/TaskContext.js` | Global task state with useReducer (CRUD, filters, pagination, stats) |
| **API Layer** | `utils/api.js` | Axios instance with request/response interceptors |
| **Custom Hooks** | `hooks/useDebounce.js`, `hooks/useLocalStorage.js` | Reusable stateful logic |
| **Layout** | `components/layout/*` | Navbar, Sidebar, Layout wrapper, ProtectedRoute |
| **Common UI** | `components/common/*` | Spinner, Alert, Modal (portal), Pagination |
| **Task Components** | `components/tasks/*` | TaskCard, TaskForm, TaskFilters, TaskStats |
| **Pages** | `pages/*` | Login, Register, Dashboard, TaskList, TaskDetail, Profile, NotFound |

### Feature Matrix

| Feature | Backend | Frontend |
|---------|---------|----------|
| User registration | `POST /api/auth/register` with validation | RegisterPage with form validation |
| User login | `POST /api/auth/login` with JWT | LoginPage with token storage |
| Auto-login on refresh | `GET /api/auth/me` | AuthContext.loadUser on mount |
| Create task | `POST /api/tasks` with ownership | TaskForm + Modal in TaskListPage |
| Read tasks (list) | `GET /api/tasks` with query params | TaskListPage with TaskCards |
| Read task (detail) | `GET /api/tasks/:id` with ownership check | TaskDetailPage |
| Update task | `PUT /api/tasks/:id` with ownership check | TaskForm in edit mode |
| Delete task | `DELETE /api/tasks/:id` with ownership check | Confirmation modal |
| Filter by status | `?status=in-progress` query param | TaskFilters status buttons |
| Filter by priority | `?priority=high` query param | TaskFilters priority dropdown |
| Search by title | `?search=deploy` with regex | Debounced search input in Navbar/Filters |
| Sort results | `?sort=-dueDate` with whitelist | TaskFilters sort dropdown |
| Pagination | `?page=2&limit=10` with metadata | Pagination component |
| Task statistics | `GET /api/tasks/stats` (aggregation) | TaskStats cards on Dashboard |
| File upload | `PUT /api/tasks/:id/attachment` (multer) | ProfilePage avatar upload |
| Protected routes | Auth middleware on all task routes | ProtectedRoute component |

---

## 3. Architecture and Folder Structure

```
mern-practice/
│
├── package.json                 # Root: concurrently runs both servers
├── .gitignore                   # Ignores node_modules, .env, uploads, build
│
├── server/                      # ═══ EXPRESS + MONGODB BACKEND ═══
│   ├── package.json             # Backend dependencies
│   ├── .env                     # Environment variables (never commit in real projects)
│   ├── server.js                # Entry point: middleware stack → routes → error handler
│   │
│   ├── config/
│   │   └── db.js                # Mongoose connection + event listeners + graceful shutdown
│   │
│   ├── models/                  # ── Data layer (Mongoose schemas) ──
│   │   ├── User.js              # Schema + pre-save hook + instance methods
│   │   └── Task.js              # Schema + virtual + pre-find hook + static + compound index
│   │
│   ├── controllers/             # ── Business logic layer ──
│   │   ├── authController.js    # register, login, getMe + sendTokenResponse helper
│   │   └── taskController.js    # CRUD + filtering + pagination + stats + upload
│   │
│   ├── middleware/              # ── Cross-cutting concerns ──
│   │   ├── auth.js              # JWT verification → req.user
│   │   ├── errorHandler.js      # CastError, 11000, ValidationError → JSON
│   │   └── validate.js          # express-validator wrapper factory
│   │
│   ├── routes/                  # ── Route definitions (thin) ──
│   │   ├── authRoutes.js        # /register, /login, /me
│   │   └── taskRoutes.js        # CRUD + /stats + /:id/attachment
│   │
│   ├── utils/
│   │   └── multerConfig.js      # Disk storage, image filter, 5MB limit
│   │
│   └── uploads/                 # Uploaded files stored here (gitignored)
│
└── client/                      # ═══ REACT FRONTEND ═══
    ├── package.json             # Frontend dependencies
    ├── public/                  # Static HTML template
    │
    └── src/
        ├── index.js             # React entry: BrowserRouter + StrictMode
        ├── App.js               # Route definitions + context providers
        ├── App.css              # All styles (~1800 lines, CSS custom properties)
        │
        ├── context/             # ── Global state management ──
        │   ├── AuthContext.js    # useReducer: user, token, isAuthenticated, loading
        │   └── TaskContext.js    # useReducer: tasks, task, pagination, filters, stats
        │
        ├── hooks/               # ── Custom reusable hooks ──
        │   ├── useDebounce.js   # Debounce any value with configurable delay
        │   └── useLocalStorage.js # Sync state ↔ localStorage with JSON handling
        │
        ├── utils/
        │   └── api.js           # Axios instance + interceptors (attach JWT, handle 401)
        │
        ├── components/
        │   ├── layout/          # ── Structural components ──
        │   │   ├── Navbar.js    # Search, user dropdown, mobile hamburger
        │   │   ├── Sidebar.js   # NavLinks with active state, mobile drawer
        │   │   ├── Layout.js    # Composition: Navbar + Sidebar + main content
        │   │   └── ProtectedRoute.js  # Auth guard: redirect to /login if unauthenticated
        │   │
        │   ├── common/          # ── Reusable UI primitives ──
        │   │   ├── Spinner.js   # Loading indicator (small/medium/large)
        │   │   ├── Alert.js     # Dismissible notification (success/error/warning/info)
        │   │   ├── Modal.js     # Portal-based overlay with ESC key + click-outside
        │   │   └── Pagination.js # Page numbers with ellipsis, prev/next
        │   │
        │   └── tasks/           # ── Domain-specific components ──
        │       ├── TaskCard.js  # Card with priority strip, status badge, quick actions
        │       ├── TaskForm.js  # Create/edit form with validation and tag chips
        │       ├── TaskFilters.js # Search + status + priority + sort controls
        │       └── TaskStats.js # Dashboard stat cards (total, by status, overdue)
        │
        └── pages/               # ── Route-level page components ──
            ├── LoginPage.js     # Email/password form, validation, redirect if authenticated
            ├── RegisterPage.js  # Name/email/password/confirm form, validation
            ├── DashboardPage.js # Stats + recent tasks + quick-add
            ├── TaskListPage.js  # Filters + grid/list toggle + pagination + create modal
            ├── TaskDetailPage.js # View/edit modes + delete confirmation
            ├── ProfilePage.js   # User info + avatar upload + edit form
            └── NotFoundPage.js  # 404 with link back to dashboard
```

### Why This Structure?

This follows the **"separation by feature type"** pattern, which is the most common in Express + React projects:

- **Backend**: Organized by *role* (models, controllers, middleware, routes). Each layer has a single responsibility. A request flows: Route → Middleware → Controller → Model → Database.
- **Frontend**: Organized by *component type* (pages, components, context, hooks, utils). Pages compose smaller components, which consume context and hooks.

This is different from "feature-based" organization (where all auth files live in an `auth/` folder). Both are valid — type-based is more common in tutorials and smaller projects, while feature-based scales better in large apps with many domains.

---

## 4. Backend Deep Dive

### 4.1 Express Middleware Pipeline

The order of middleware in `server.js` is critical. Express processes them top-to-bottom:

```
Request arrives
    │
    ├── 1. cors()                     ← Must be first — preflight OPTIONS requests fail without it
    ├── 2. morgan('dev')              ← Logging before anything else so you see all requests
    ├── 3. express.json()             ← Parse body BEFORE routes try to read req.body
    ├── 4. express.urlencoded()       ← Parse form data
    ├── 5. express.static('uploads')  ← Serve files (no auth needed for static assets)
    │
    ├── 6. Route handlers             ← Each has its own sub-middleware (validate, protect)
    │      ├── validation middleware  ← Reject bad input BEFORE hitting the database
    │      ├── auth middleware        ← Verify JWT, attach req.user
    │      └── controller            ← Business logic + database operations
    │
    ├── 7. 404 handler               ← Catches unmatched routes (must be after all routes)
    └── 8. errorHandler               ← Must be LAST — Express uses the 4-param signature to identify it
```

**Key insight**: If you put the error handler before routes, it won't catch route errors. If you put the 404 handler before routes, every request returns 404. Order matters.

### 4.2 Mongoose Model Patterns

#### User Model — What Each Feature Teaches

```javascript
// SELECT: FALSE — Field-level security
password: { type: String, select: false }
// WHY: Prevents accidental password leaks. Every User.find() query
// automatically excludes the password. You must explicitly opt in
// with .select('+password') when you actually need it (login).

// PRE-SAVE HOOK — Lifecycle middleware
UserSchema.pre('save', async function (next) {
  if (!this.isModified('password')) return next();
  // ...hash password
});
// WHY: Runs automatically before every .save(). The isModified check
// prevents re-hashing when you update unrelated fields like name.
// Without it, updating a user's name would corrupt their password.

// INSTANCE METHOD — Encapsulated behavior
UserSchema.methods.getSignedJwtToken = function () { ... };
UserSchema.methods.matchPassword = async function (entered) { ... };
// WHY: Keeps JWT and password logic on the model, not in the controller.
// If you change your JWT strategy, you change ONE place, not every
// controller that issues tokens.
```

#### Task Model — What Each Feature Teaches

```javascript
// COMPOUND INDEX — Query optimization
TaskSchema.index({ user: 1, status: 1 });
// WHY: Most queries filter by user AND status. Without this index,
// MongoDB scans every document. With it, it jumps directly to the
// matching user+status combination. This is O(log n) vs O(n).

// VIRTUAL — Computed properties
TaskSchema.virtual('isOverdue').get(function () {
  if (!this.dueDate) return false;
  return this.status !== 'done' && new Date() > this.dueDate;
});
// WHY: Derived data that doesn't belong in the database. Storing it
// would require updating it every second as time passes. Computing
// it on read is cheap and always accurate.

// PRE-FIND HOOK — Auto-population
TaskSchema.pre(/^find/, function (next) {
  this.populate({ path: 'user', select: 'name' });
  next();
});
// WHY: Every task query automatically includes the user's name.
// Without this, you'd write .populate('user') in every controller
// query — repetitive and easy to forget.

// STATIC METHOD — Collection-level operations
TaskSchema.statics.getTaskStats = async function (userId) {
  return this.aggregate([ ... ]);
};
// WHY: Aggregation is a collection-level operation (like SQL GROUP BY).
// Statics are called on the Model (Task.getTaskStats), not on a
// document instance. Keeps complex queries in the model layer.
```

### 4.3 Authentication Flow

```
REGISTRATION:
1. Client sends { name, email, password } to POST /api/auth/register
2. express-validator checks field presence and format
3. User.create() triggers the pre-save hook → password gets hashed
4. sendTokenResponse() calls user.getSignedJwtToken() → JWT created
5. Response: { success: true, token: "eyJ...", user: { name, email, ... } }
6. Client stores token in localStorage

LOGIN:
1. Client sends { email, password } to POST /api/auth/login
2. User.findOne({ email }).select('+password') — explicitly include password
3. user.matchPassword() → bcrypt.compare(entered, stored_hash)
4. Same sendTokenResponse() flow as registration
5. Client stores token in localStorage

AUTHENTICATED REQUEST:
1. Client sends request with header: Authorization: Bearer eyJ...
2. auth.js middleware extracts token from header
3. jwt.verify() decodes token → { id: "user_id", iat, exp }
4. User.findById(decoded.id) → attach full user to req.user
5. Controller accesses req.user.id for ownership checks

TOKEN REFRESH (on page reload):
1. React app loads → AuthContext.loadUser() runs
2. Axios interceptor attaches token from localStorage
3. GET /api/auth/me → returns user data
4. AuthContext updates: isAuthenticated = true, user = { ... }
```

### 4.4 Query Building Pattern (Task Controller)

The `getTasks` controller demonstrates a pattern used in virtually every production API:

```javascript
// Step 1: Start with a base filter (ownership)
const filter = { user: req.user.id };

// Step 2: Conditionally add filters from query params
if (req.query.status)   filter.status = req.query.status;
if (req.query.priority) filter.priority = req.query.priority;
if (req.query.search)   filter.title = { $regex: req.query.search, $options: 'i' };

// Step 3: Whitelist-based sorting (security)
const allowedSortFields = ['createdAt', 'dueDate', 'priority', 'status', 'title'];
let sortBy = '-createdAt';
if (req.query.sort) {
  const sortField = req.query.sort.replace(/^-/, '');
  if (allowedSortFields.includes(sortField)) sortBy = req.query.sort;
}

// Step 4: Pagination with skip/limit
const page = parseInt(req.query.page, 10) || 1;
const limit = parseInt(req.query.limit, 10) || 10;
const skip = (page - 1) * limit;

// Step 5: Execute with count for metadata
const total = await Task.countDocuments(filter);
const tasks = await Task.find(filter).sort(sortBy).skip(skip).limit(limit);

// Step 6: Build pagination metadata
const pagination = { totalPages: Math.ceil(total / limit) };
if (skip + limit < total) pagination.next = { page: page + 1, limit };
if (page > 1) pagination.prev = { page: page - 1, limit };
```

This pattern is reusable across any resource (products, orders, users, etc.). In interviews, you can explain each step and the reasoning behind it.

### 4.5 Error Handling Strategy

The project uses a **centralized error handling** pattern instead of try/catch in every route:

```
Controller throws/calls next(error)
        │
        v
errorHandler middleware catches ALL errors
        │
        ├── Mongoose CastError (bad ObjectId)  → 404 "Resource not found"
        ├── Mongoose code 11000 (duplicate key) → 400 "Duplicate value for: email"
        ├── Mongoose ValidationError            → 400 "Name is required. Email is invalid"
        └── Everything else                     → 500 "Server Error"
```

**Why centralized?**
- DRY: Error formatting logic exists in ONE place
- Consistent: Every error response has the same shape `{ success, error, stack? }`
- Maintainable: Adding a new error type means editing one file, not every controller
- Secure: Stack traces only in development, never in production

---

## 5. Frontend Deep Dive

### 5.1 State Management Architecture

The project uses **Context API + useReducer**, which is the built-in React alternative to Redux:

```
┌─────────────────────────────────────────────────────┐
│                      App.js                          │
│  ┌─────────────────────────────────────────────────┐ │
│  │              AuthProvider                        │ │
│  │  state: { user, token, isAuthenticated, loading }│ │
│  │  actions: login, register, logout, loadUser     │ │
│  │  ┌─────────────────────────────────────────────┐│ │
│  │  │            TaskProvider                      ││ │
│  │  │  state: { tasks, task, pagination, filters } ││ │
│  │  │  actions: getTasks, createTask, updateTask...││ │
│  │  │  ┌─────────────────────────────────────────┐ ││ │
│  │  │  │          Routes / Pages                  │││ │
│  │  │  │  const { user } = useAuth()             │││ │
│  │  │  │  const { tasks } = useTask()            │││ │
│  │  │  └─────────────────────────────────────────┘ ││ │
│  │  └─────────────────────────────────────────────┘│ │
│  └─────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────┘
```

#### Why useReducer over useState?

```javascript
// useState approach — scattered, hard to track
const [user, setUser] = useState(null);
const [token, setToken] = useState(null);
const [isAuthenticated, setIsAuthenticated] = useState(false);
const [loading, setLoading] = useState(true);
// Login requires updating 4 pieces of state — easy to forget one

// useReducer approach — centralized, predictable
dispatch({ type: 'LOGIN_SUCCESS', payload: { token, user } });
// One dispatch updates everything atomically. The reducer function
// is a pure function that's easy to test and reason about.
```

#### Why Context + useReducer instead of Redux?

For this project size, Context + useReducer is sufficient because:
- Only 2 state domains (auth and tasks) — Redux shines with 10+
- No complex middleware needs (no sagas, thunks beyond async/await)
- No need for Redux DevTools, time-travel debugging, or state persistence
- Less boilerplate: no action creators, action type constants, or store configuration

When would you upgrade to Redux? When you have deeply nested component trees where many unrelated components need the same state, or when you need middleware for complex async flows.

### 5.2 Axios Interceptor Pattern

```javascript
// REQUEST INTERCEPTOR — runs before EVERY request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// RESPONSE INTERCEPTOR — runs after EVERY response
api.interceptors.response.use(
  (response) => response,          // Success: pass through
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';  // Force redirect on expired token
    }
    return Promise.reject(error);
  }
);
```

**Why interceptors instead of adding the token in every request?**
- DRY: Token attachment happens once, not in every API call
- Centralized 401 handling: Expired tokens are caught in one place
- Separation of concerns: Components don't need to know about auth headers

### 5.3 Custom Hooks Pattern

#### useDebounce — Why It Matters

```javascript
function useDebounce(value, delay = 500) {
  const [debouncedValue, setDebouncedValue] = useState(value);

  useEffect(() => {
    const timer = setTimeout(() => setDebouncedValue(value), delay);
    return () => clearTimeout(timer);  // Cleanup: cancel pending timer
  }, [value, delay]);

  return debouncedValue;
}

// Usage in TaskFilters:
const debouncedSearch = useDebounce(searchTerm, 300);

useEffect(() => {
  getTasks({ search: debouncedSearch });
}, [debouncedSearch]);
```

Without debouncing, typing "deploy" in the search box would fire 6 API requests (d, de, dep, depl, deplo, deploy). With debouncing at 300ms, it waits until the user stops typing and fires ONE request.

#### useLocalStorage — Why It Matters

```javascript
function useLocalStorage(key, initialValue) {
  // Lazy initializer — only runs on first render, not on re-renders
  const [storedValue, setStoredValue] = useState(() => {
    try {
      const item = window.localStorage.getItem(key);
      return item ? JSON.parse(item) : initialValue;
    } catch (error) {
      return initialValue;
    }
  });

  const setValue = (value) => {
    setStoredValue(value);
    window.localStorage.setItem(key, JSON.stringify(value));
  };

  return [storedValue, setValue];
}
```

This hook abstracts the boilerplate of reading/writing JSON to localStorage. The lazy initializer (`useState(() => ...)`) is a performance optimization — without it, localStorage.getItem would run on every render, not just the first.

### 5.4 Protected Route Pattern

```javascript
const ProtectedRoute = ({ children }) => {
  const { isAuthenticated, loading } = useAuth();

  if (loading) return <Spinner />;          // Don't redirect while checking token
  if (!isAuthenticated) return <Navigate to="/login" />;
  return children;
};

// Usage in App.js:
<Route path="/dashboard" element={
  <ProtectedRoute>
    <Layout>
      <DashboardPage />
    </Layout>
  </ProtectedRoute>
} />
```

**Key insight**: The `loading` check is crucial. Without it, on page refresh:
1. React renders → isAuthenticated is initially false → redirects to /login
2. Token check completes → isAuthenticated becomes true (too late, already redirected)

The loading state prevents the premature redirect. This is a common bug in auth implementations.

### 5.5 Modal with React Portal

```javascript
const Modal = ({ isOpen, onClose, title, children, size }) => {
  // Portal renders OUTSIDE the React component tree (into document.body)
  return createPortal(
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={e => e.stopPropagation()}>
        {children}
      </div>
    </div>,
    document.body
  );
};
```

**Why portals?** Without a portal, a modal rendered inside a component with `overflow: hidden` or a low `z-index` parent would be clipped or hidden. Portals render the DOM node at the top of the tree (document.body), bypassing all parent CSS constraints, while still maintaining the React component hierarchy for events and context.

### 5.6 Component Composition Pattern

The project demonstrates the React composition model throughout:

```
DashboardPage (page-level orchestrator)
├── TaskStats (self-fetching, self-contained)
├── TaskForm (receives onSubmit prop, reused in create + edit)
└── TaskCard (presentational, receives task data)

TaskListPage
├── TaskFilters (updates shared context)
├── TaskCard[] (map over tasks from context)
├── Pagination (receives pagination data from context)
└── Modal > TaskForm (create new task)

Layout (structural wrapper)
├── Navbar (consumes AuthContext)
├── Sidebar (uses NavLink for active state)
└── {children} (whatever page is active)
```

This shows the three component types:
1. **Page components** — Orchestrate layout and data flow
2. **Feature components** — Contain domain logic (TaskForm, TaskFilters)
3. **Common components** — Reusable UI primitives (Modal, Alert, Spinner)

---

## 6. Best Practices and Design Patterns

### Backend Best Practices

| Practice | Where | Why |
|----------|-------|-----|
| **Environment variables** | `.env` + `dotenv` | Secrets never hardcoded, config changes without code changes |
| **Centralized error handling** | `errorHandler.js` | DRY, consistent error responses, one place to modify |
| **Input validation at boundary** | `validate.js` + route-level checks | Reject bad data before it reaches business logic |
| **Password hashing with bcrypt** | `User.js` pre-save hook | Passwords never stored in plain text |
| **JWT for stateless auth** | `auth.js` middleware | No server-side sessions needed, scales horizontally |
| **User enumeration prevention** | `authController.js` login | Same "Invalid credentials" message for wrong email AND wrong password |
| **Ownership checks** | Every task controller method | Users can only access their own data |
| **Whitelist-based sorting** | `taskController.js` | Prevents MongoDB injection via sort parameter |
| **select: false on password** | `User.js` | Password hash excluded by default from all queries |
| **Graceful shutdown** | `server.js` + `db.js` | Clean MongoDB disconnection on SIGINT and unhandled rejections |
| **Route ordering** | `/stats` before `/:id` | Prevents "stats" from being treated as a task ID |
| **Stack traces only in dev** | `errorHandler.js` | Never expose server internals in production |

### Frontend Best Practices

| Practice | Where | Why |
|----------|-------|-----|
| **Context + useReducer** | `AuthContext.js`, `TaskContext.js` | Predictable state updates, centralized logic |
| **Custom hooks** | `useDebounce.js`, `useLocalStorage.js` | Extract and reuse stateful logic across components |
| **Axios interceptors** | `api.js` | Centralized auth token attachment and 401 handling |
| **Debounced search** | `TaskFilters.js`, `Navbar.js` | Prevents excessive API calls on every keystroke |
| **Portal-based modals** | `Modal.js` | Avoids CSS stacking context issues |
| **Protected routes** | `ProtectedRoute.js` | Declarative auth guards with loading state |
| **Controlled forms** | `TaskForm.js`, `LoginPage.js` | React controls form state, not the DOM |
| **Client + server validation** | Forms + express-validator | Client for UX, server for security (never trust client alone) |
| **Lazy initializer in useState** | `useLocalStorage.js` | Expensive localStorage reads only on first render |
| **Cleanup in useEffect** | `useDebounce.js`, `Alert.js` | Prevents memory leaks and stale state updates |
| **CSS custom properties** | `App.css` | Centralized theming, easy to modify colors/spacing globally |
| **Responsive design** | `App.css` media queries | Mobile-first approach, sidebar collapses on small screens |

### Design Patterns Implemented

| Pattern | Where | Description |
|---------|-------|-------------|
| **MVC (Model-View-Controller)** | Backend structure | Models = data, Controllers = logic, Routes = URL mapping, Frontend = view |
| **Middleware Pipeline** | Express middleware chain | Each middleware does one thing, passes to the next |
| **Factory Pattern** | `validate.js` | Returns configured middleware from a function |
| **Singleton** | `api.js` (Axios instance) | One configured Axios instance shared across the app |
| **Observer Pattern** | React Context | Components subscribe to state changes, re-render on updates |
| **Reducer Pattern** | `useReducer` in contexts | Predictable state machine with action/state/dispatch |
| **Composition** | Layout wrapping pages | Components composed together instead of inherited |
| **Guard Pattern** | `ProtectedRoute.js` | Checks condition before allowing access |
| **Repository Pattern** | Mongoose models | Data access abstracted behind model methods |

---

## 7. Important Concepts — Backend

### 7.1 MongoDB & Mongoose

| Concept | Where Used | What to Study |
|---------|-----------|---------------|
| **Schema definition** | `User.js`, `Task.js` | Types, required, default, enum, maxlength, match (regex), trim |
| **References (ObjectId)** | `Task.js → user field` | One-to-many relationship: one user has many tasks |
| **Population** | `Task.js` pre-find hook | Replacing ObjectId with actual document data (like SQL JOIN) |
| **Virtuals** | `Task.js → isOverdue` | Computed properties not stored in DB |
| **Pre-save hooks** | `User.js → password hashing` | Lifecycle middleware that runs before document saves |
| **Pre-find hooks** | `Task.js → auto-populate` | Lifecycle middleware that runs before queries |
| **Instance methods** | `User.js → matchPassword, getSignedJwtToken` | Methods available on document instances |
| **Static methods** | `Task.js → getTaskStats` | Methods available on the Model itself |
| **Compound indexes** | `Task.js → { user: 1, status: 1 }` | Optimize multi-field queries |
| **Aggregation pipeline** | `Task.js → getTaskStats` | $match → $group → $project (like SQL GROUP BY) |
| **select: false** | `User.js → password` | Field excluded from queries by default |
| **Timestamps** | `Task.js → { timestamps: true }` | Auto-managed createdAt and updatedAt |

### 7.2 Express.js

| Concept | Where Used | What to Study |
|---------|-----------|---------------|
| **Middleware chain** | `server.js` | Order matters: cors → parser → routes → 404 → error handler |
| **Router** | `authRoutes.js`, `taskRoutes.js` | Modular route definitions mounted at prefixes |
| **Router-level middleware** | `taskRoutes.js → router.use(protect)` | Apply middleware to all routes in a router |
| **Route-level middleware** | `authRoutes.js → validate([...])` | Apply middleware to specific routes |
| **Error middleware** | `errorHandler.js` | 4-param signature `(err, req, res, next)` |
| **Static file serving** | `server.js → express.static` | Serve uploaded images/files |
| **Request object enrichment** | `auth.js → req.user = ...` | Middleware adds data for downstream handlers |
| **Query parameters** | `taskController.js` | `req.query.status`, `req.query.page`, etc. |
| **URL parameters** | `taskController.js` | `req.params.id` from `/:id` |
| **Status codes** | All controllers | 200 OK, 201 Created, 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found |

### 7.3 Authentication & Security

| Concept | Where Used | What to Study |
|---------|-----------|---------------|
| **JWT (JSON Web Tokens)** | `User.js`, `auth.js` | Stateless authentication, payload = { id }, signed with secret |
| **bcrypt password hashing** | `User.js` | Salt + hash, one-way function, timing-safe comparison |
| **Bearer token scheme** | `auth.js` | Standard header format: `Authorization: Bearer eyJ...` |
| **User enumeration prevention** | `authController.js` | Same error for wrong email AND wrong password |
| **Ownership authorization** | `taskController.js` | Authentication ≠ Authorization; verify resource belongs to user |
| **Input validation** | `validate.js`, route files | Never trust client input; validate at the boundary |
| **File upload security** | `multerConfig.js` | MIME + extension check, size limit, no executable uploads |
| **Environment secrets** | `.env` | JWT_SECRET, DB URI never in source code |

### 7.4 Node.js

| Concept | Where Used | What to Study |
|---------|-----------|---------------|
| **CommonJS modules** | All backend files | `require()` / `module.exports` (vs ES modules `import`/`export`) |
| **Async/await** | Controllers, models | Handling Promises without .then() chains |
| **Process events** | `server.js` | `unhandledRejection` safety net, `SIGINT` graceful shutdown |
| **Path module** | `multerConfig.js`, `server.js` | Cross-platform file path handling |
| **fs module** | `server.js` | Check/create uploads directory |

---

## 8. Important Concepts — Frontend

### 8.1 React Core

| Concept | Where Used | What to Study |
|---------|-----------|---------------|
| **Functional components** | Every component | Modern React — no class components |
| **useState** | Forms, toggles, local state | State within a single component |
| **useEffect** | Data fetching, subscriptions | Side effects with dependency arrays |
| **useReducer** | AuthContext, TaskContext | Complex state with multiple sub-values |
| **useContext** | useAuth(), useTask() hooks | Consuming context without prop drilling |
| **useRef** | Navbar dropdown, Modal | DOM references and mutable values that don't trigger re-renders |
| **useCallback** | TaskContext action creators | Memoize functions to prevent unnecessary re-renders of children |
| **useMemo** | Pagination page numbers | Memoize expensive computations |
| **useParams** | TaskDetailPage | Read URL parameters from React Router |
| **useNavigate** | After login/register/delete | Programmatic navigation |
| **useLocation** | Sidebar active link | Current URL for conditional styling |
| **Lazy initializer** | useLocalStorage | `useState(() => expensive())` — runs once, not on every render |
| **Cleanup functions** | useDebounce, Alert auto-close | `return () => clearTimeout(timer)` — prevent memory leaks |
| **Conditional rendering** | ProtectedRoute, edit modes | `{condition && <Component />}` and ternary patterns |
| **List rendering with keys** | TaskCard lists, tags | `tasks.map(t => <TaskCard key={t._id} />)` |
| **Controlled components** | All forms | React state drives input values, not the DOM |
| **Event handling** | Forms, buttons, clicks | `onChange`, `onSubmit`, `onClick` with handler functions |
| **Children prop** | Layout, Modal, ProtectedRoute | Component composition via `{children}` |

### 8.2 React Router v6+

| Concept | Where Used | What to Study |
|---------|-----------|---------------|
| **BrowserRouter** | `index.js` | HTML5 history API for clean URLs |
| **Routes / Route** | `App.js` | Declarative route definitions |
| **Navigate** | ProtectedRoute, root redirect | Redirect component |
| **NavLink** | Sidebar | Link with active styling support |
| **useParams** | TaskDetailPage | Extract `:id` from URL |
| **useNavigate** | After mutations | Programmatic navigation (e.g., after delete) |
| **Nested layouts** | Layout wrapping protected routes | Shared Navbar/Sidebar via composition |
| **Catch-all route** | `path="*"` → NotFoundPage | Handle undefined routes |

### 8.3 State Management

| Concept | Where Used | What to Study |
|---------|-----------|---------------|
| **Context API** | AuthContext, TaskContext | Global state without prop drilling |
| **useReducer** | Both contexts | Action dispatch → reducer → new state |
| **Action types** | LOGIN_SUCCESS, GET_TASKS, etc. | String constants that describe what happened |
| **Payload** | dispatch({ type, payload }) | Data accompanying the action |
| **Provider pattern** | AuthProvider, TaskProvider | Wrap component tree to provide state |
| **Custom hooks** | useAuth(), useTask() | Clean API for consuming context |
| **Immutable updates** | Reducer functions | `[...state.tasks, newTask]`, `.filter()`, `.map()` |
| **Token persistence** | AuthContext + localStorage | Survive page refreshes |

### 8.4 CSS

| Concept | Where Used | What to Study |
|---------|-----------|---------------|
| **CSS Custom Properties** | `:root` variables in App.css | Centralized theming (colors, spacing, shadows, radii) |
| **Flexbox** | Navbar, card layouts, forms | One-dimensional layouts |
| **CSS Grid** | Task card grid, stats grid, dashboard | Two-dimensional layouts |
| **Media queries** | Responsive breakpoints | `@media (max-width: 768px)` for mobile |
| **Transitions** | Hover effects, sidebar toggle | `transition: all 0.3s ease` |
| **Keyframe animations** | Spinner, modal entrance | `@keyframes spin`, `@keyframes fadeIn` |
| **Pseudo-elements** | Priority strip on cards | `::before` for decorative elements |
| **BEM-like naming** | `.task-card__title`, `.btn--primary` | Structured CSS class naming |
| **Stacking context** | Modal overlay (z-index) | Understanding how z-index works with portals |

---

## 9. What You Can Learn From This Project

### As a Backend Developer

1. **How to structure an Express API** — Separation into routes/controllers/models/middleware. When to use route-level vs router-level middleware.

2. **How Mongoose actually works** — Not just schemas, but hooks (pre-save, pre-find), virtuals, statics vs methods, population, compound indexes, and the aggregation pipeline. Most tutorials only cover basic CRUD.

3. **Authentication from scratch** — JWT creation, verification, and the full flow: register → hash password → store → login → compare → issue token → verify on every request. Understanding why cookies vs Bearer tokens, why bcrypt salt rounds matter, why you prevent user enumeration.

4. **Real-world query building** — Filtering, sorting (with whitelist), search (with regex), and cursor-based pagination. This pattern transfers to any API you'll ever build.

5. **Error handling architecture** — Why centralized error handling beats scattered try/catch blocks, and how Express identifies error middleware by its 4-parameter signature.

6. **File upload handling** — Multer configuration, disk vs memory storage tradeoffs, security considerations (MIME checking, size limits, file type restrictions).

### As a Frontend Developer

7. **State management without Redux** — Context + useReducer is the standard React approach for medium-sized apps. Understanding when this is sufficient vs when you need Redux/Zustand/Jotai.

8. **Custom hooks** — How to extract reusable logic. useDebounce and useLocalStorage are patterns you'll use in every project.

9. **Auth flow in SPAs** — Token storage, auto-login on refresh (loadUser), axios interceptors for auto-attaching tokens, handling expired tokens globally.

10. **Form handling** — Controlled components, client-side validation, error display, handling different form states (create vs edit), tag/chip inputs.

11. **Component architecture** — Pages vs features vs common components. When to keep state local vs lifting it to context. How to compose layouts.

12. **Responsive CSS without a library** — Custom properties for theming, flexbox/grid for layout, media queries for breakpoints. Understanding what Bootstrap/Tailwind actually do under the hood.

### As a Full-Stack Developer

13. **Client-server contract** — How the frontend shapes requests (query params, headers, body) and how the backend shapes responses (consistent JSON structure, pagination metadata, error formats).

14. **The full request lifecycle** — From user click → React handler → axios request → interceptor → Express middleware chain → controller → Mongoose → MongoDB → response → interceptor → state update → re-render.

15. **Validation at two layers** — Client-side validation for immediate feedback (UX), server-side validation for security (never trust the client). Understanding why you need both.

16. **Environment separation** — `.env` for secrets, `NODE_ENV` for conditional behavior (morgan logging, error stack traces), CORS configuration for cross-origin requests.

---

## 10. Code Quality Insights and Notable Patterns

### Pattern 1: The "sendTokenResponse" Helper

```javascript
// In authController.js
const sendTokenResponse = (user, statusCode, res) => {
  const token = user.getSignedJwtToken();
  const userObj = user.toObject();
  delete userObj.password;
  res.status(statusCode).json({ success: true, token, user: userObj });
};
```

**Why notable**: Both `register` and `login` need to issue a token and send the same response shape. Extracting this into a helper means:
- If you add refresh tokens later, you change one function
- If you change the response shape, you change one function
- No risk of the two endpoints drifting out of sync

This is the **DRY principle** in action — not abstracting for the sake of it, but because two code paths genuinely need the same behavior.

### Pattern 2: Ownership Check Pattern

```javascript
// Repeated in getTask, updateTask, deleteTask
if (task.user._id.toString() !== req.user.id) {
  return res.status(403).json({ success: false, error: 'Not authorized' });
}
```

**Why notable**: Authentication (who are you?) is handled by middleware. Authorization (can you do this?) is handled in the controller. This is a deliberate separation:
- Auth middleware is generic — it works for any protected route
- Ownership checks are resource-specific — they depend on the data model

In a larger app, you might extract this into an authorization middleware, but for 3 endpoints sharing the same pattern, inline is clearer.

### Pattern 3: Route Ordering Defense

```javascript
// In taskRoutes.js
router.get('/stats', getTaskStats);  // MUST be before /:id
router.get('/:id', getTask);
```

**Why notable**: Express matches routes top-down. If `/:id` came first, a request to `/stats` would match with `id = "stats"`, Mongoose would try to cast "stats" as an ObjectId, and you'd get a CastError. This is a common Express gotcha that trips up developers in production.

### Pattern 4: Conditional Filter Building

```javascript
const filter = { user: req.user.id };
if (req.query.status) filter.status = req.query.status;
if (req.query.priority) filter.priority = req.query.priority;
```

**Why notable**: The filter object starts with the mandatory constraint (ownership) and conditionally adds optional filters. This is much cleaner than building a complex conditional query string. The resulting object is passed directly to `Task.find(filter)` — Mongoose/MongoDB handles the rest.

### Pattern 5: Reducer with Immutable Updates

```javascript
// In TaskContext reducer
case 'UPDATE_TASK':
  return {
    ...state,
    tasks: state.tasks.map(task =>
      task._id === action.payload._id ? action.payload : task
    ),
    loading: false,
  };

case 'DELETE_TASK':
  return {
    ...state,
    tasks: state.tasks.filter(task => task._id !== action.payload),
    loading: false,
  };
```

**Why notable**: React state must be treated as immutable. These use `.map()` to create a new array with one item replaced (update) and `.filter()` to create a new array without one item (delete). Never mutate state directly — React won't detect the change and won't re-render.

### Pattern 6: Axios Instance as Singleton

```javascript
// api.js
const api = axios.create({
  baseURL: 'http://localhost:5000/api',
  headers: { 'Content-Type': 'application/json' },
});
// + interceptors
export default api;
```

**Why notable**: Every file that imports `api` gets the same configured instance with the same interceptors. This is the Singleton pattern — one instance, shared everywhere. Without this, you'd have to configure headers and interceptors in every component that makes API calls.

### Pattern 7: useEffect Cleanup for Debouncing

```javascript
useEffect(() => {
  const timer = setTimeout(() => setDebouncedValue(value), delay);
  return () => clearTimeout(timer);  // Cleanup: cancel if value changes before delay
}, [value, delay]);
```

**Why notable**: The cleanup function runs BEFORE the next effect and on unmount. Without it:
- Typing "abc" creates 3 timers
- All 3 eventually fire, causing 3 state updates
- With cleanup, each keystroke cancels the previous timer, so only the last one fires

This is a fundamental React pattern for preventing stale closures and memory leaks.

### Pattern 8: Loading State Prevents Flash of Wrong Content

```javascript
// ProtectedRoute.js
if (loading) return <Spinner />;
if (!isAuthenticated) return <Navigate to="/login" />;
return children;
```

**Why notable**: On page refresh, the auth state starts as `{ isAuthenticated: false, loading: true }`. Without the loading check, the user sees a flash of the login page before being redirected back to the dashboard. This is a UX bug that most tutorials skip.

---

## 11. MERN Stack and System Design Concepts Demonstrated

### System Design Concepts

| Concept | How It's Demonstrated |
|---------|----------------------|
| **Client-Server Architecture** | React SPA (client) communicates with Express API (server) over HTTP |
| **RESTful API Design** | Resources (tasks, users) accessed via HTTP methods (GET, POST, PUT, DELETE) at meaningful URLs |
| **Stateless Authentication** | JWT tokens — server doesn't store sessions, each request carries its own auth proof |
| **Data Modeling** | One-to-many relationship (User → Tasks), embedded arrays (tags), references (ObjectId) |
| **Input Validation** | Multi-layer: client-side (UX), server-side express-validator (security), Mongoose schema (data integrity) |
| **Pagination** | Offset-based pagination with metadata (totalPages, next, prev) for large datasets |
| **Search** | Regex-based text search on title field (production would use text indexes or Atlas Search) |
| **File Storage** | Local disk storage with multer (production would use S3, GCS, or Cloudinary) |
| **Error Handling Strategy** | Centralized, consistent error responses with environment-aware detail levels |
| **Environment Configuration** | Secrets and config in environment variables, not in source code |
| **CORS** | Cross-Origin Resource Sharing enabled for frontend-backend communication |
| **Graceful Shutdown** | Server closes connections and DB on SIGINT/unhandled rejections |
| **API Health Check** | `/api/health` endpoint for monitoring and load balancer health probes |

### Concepts This Project Does NOT Cover (and What You'd Add in Production)

| Missing Concept | What You'd Add | Why |
|----------------|---------------|-----|
| **Rate limiting** | `express-rate-limit` on auth routes | Prevent brute-force login attacks |
| **Refresh tokens** | Separate refresh token with longer expiry | JWT access tokens should be short-lived (15 min) |
| **Email verification** | Nodemailer + verification token | Confirm email ownership |
| **Password reset** | Crypto token + email flow | Self-service password recovery |
| **Caching** | Redis for frequently accessed data | Reduce DB load |
| **Logging** | Winston/Pino with log levels | Structured, persistent logging for production |
| **Testing** | Jest + Supertest (backend), React Testing Library (frontend) | Automated quality assurance |
| **CI/CD** | GitHub Actions pipeline | Automated testing and deployment |
| **Containerization** | Dockerfile + docker-compose | Consistent dev/prod environments |
| **Cloud file storage** | AWS S3 or Cloudinary | Scalable file storage instead of local disk |
| **WebSockets** | Socket.io for real-time updates | Live collaboration (e.g., task status changes) |
| **Role-based access** | Admin middleware checking `req.user.role` | Different permissions for different user types |
| **API versioning** | `/api/v1/tasks` prefix | Non-breaking API evolution |
| **Request throttling** | Debounce on server or queue | Handle burst traffic |

---

## 12. Interview Preparation Guide

### How This Project Maps to Common Interview Topics

#### Topic 1: "Tell me about a full-stack project you've worked on"

**What to say**: "I built a task management application with the MERN stack. The backend is a REST API with Express and MongoDB, featuring JWT authentication, input validation with express-validator, centralized error handling, and a query builder pattern for filtering, sorting, and pagination. The frontend is a React SPA using Context API with useReducer for state management, custom hooks for reusable logic like debouncing, and Axios interceptors for centralized auth token management."

**Key details to mention**:
- The middleware pipeline architecture and why order matters
- Mongoose features beyond basic CRUD (hooks, virtuals, statics, aggregation)
- The auth flow end-to-end (register → hash → store → login → compare → JWT → verify)
- Frontend state management choices and tradeoffs (Context vs Redux)

#### Topic 2: "How do you handle authentication?"

**What to say**: "I use JWT-based stateless authentication. On registration, the password is hashed with bcrypt using a salt round of 10. On login, I find the user with `.select('+password')` to opt-in to the password field (which is excluded by default for security), then use bcrypt.compare for timing-safe comparison. I return a generic 'Invalid credentials' message regardless of whether the email or password was wrong — this prevents user enumeration attacks. The token is sent to the client, stored in localStorage, and attached to every request via an Axios request interceptor. On the server, an auth middleware verifies the token and attaches the user to the request. For expired tokens, a response interceptor catches 401s and redirects to login."

**Follow-up you should be ready for**:
- "Why localStorage over cookies?" → Simpler for SPAs, but vulnerable to XSS. HttpOnly cookies are more secure but require CSRF protection. Tradeoff depends on threat model.
- "Why not store the user role in the JWT?" → You can, but it creates a stale-data problem. If an admin revokes a user's role, the JWT still says they're authorized until it expires.
- "What about refresh tokens?" → Production systems use short-lived access tokens (15 min) + long-lived refresh tokens (7 days). This project uses a single 7-day token for simplicity but the model methods would extend naturally to a dual-token system.

#### Topic 3: "How do you structure a REST API?"

**What to say**: "I follow a layered architecture: Routes define URL patterns and wire up middleware, Controllers contain business logic and handle request/response, Models define data schemas and encapsulate data-access logic (methods, statics, hooks). Middleware handles cross-cutting concerns — auth verification, input validation, error formatting. Routes are mounted at prefixes (`/api/tasks`), and each router applies middleware either globally (like `router.use(protect)` for all task routes) or per-route (like validation rules on the create endpoint)."

**Key design decisions to mention**:
- Route ordering: `/stats` before `/:id` to avoid parameter collision
- Whitelist-based sorting to prevent injection
- Pagination metadata (totalPages, next, prev) so the client doesn't need to calculate
- Consistent response shape: `{ success, data, error, count, pagination }`

#### Topic 4: "How do you handle errors?"

**What to say**: "I use centralized error handling. Controllers don't format errors — they call `next(error)` or let exceptions propagate. A global error handler middleware (identified by Express via its 4-parameter signature) catches everything and translates Mongoose-specific errors into user-friendly JSON responses: CastError becomes 404, duplicate key (code 11000) becomes 400, ValidationError collects all messages. Stack traces are included in development but stripped in production. There's also a process-level `unhandledRejection` handler as a safety net."

#### Topic 5: "Explain your frontend state management approach"

**What to say**: "I use React's Context API with useReducer, which gives you Redux-like patterns (actions, dispatchers, reducers) without the library overhead. I have two contexts — AuthContext for authentication state and TaskContext for task CRUD and filters. Each context exposes a custom hook (useAuth, useTask) that provides both state and action creators. The reducer pattern ensures state updates are predictable and centralized — a single `dispatch({ type: 'DELETE_TASK', payload: id })` updates the entire task list immutably using `.filter()`."

**Follow-up you should be ready for**:
- "When would you use Redux instead?" → When you have many state domains (10+), need middleware (sagas for complex async), need DevTools for debugging, or have deeply nested trees where Context re-renders become a performance problem.
- "What about Zustand or Jotai?" → Lighter alternatives to Redux. Zustand gives you a global store without Context boilerplate. Jotai gives you atomic state. For this project size, Context + useReducer is sufficient.

#### Topic 6: "How do you optimize database queries?"

**What to say**: "In this project, I use compound indexes on fields that are commonly queried together — `{ user: 1, status: 1 }` because most task queries filter by both user and status. I also use Mongoose's `select: false` on the password field to exclude it from all queries by default, and pre-find hooks to auto-populate the user reference so it doesn't need to be repeated in every controller. For analytics, I use MongoDB's aggregation pipeline ($match → $group → $project) which runs on the database server rather than fetching all documents and computing in Node.js."

#### Topic 7: "How do you handle form validation?"

**What to say**: "Validation happens at three layers. First, client-side validation in React gives immediate feedback — I check field presence, format, and business rules (like password matching) before sending the request. Second, express-validator middleware on the route checks the same rules server-side, because client validation can be bypassed. Third, Mongoose schema validation (required, enum, maxlength, match regex) is the final safety net at the data layer. Each layer serves a different purpose: UX, security, and data integrity."

#### Topic 8: "What React patterns do you use?"

**What to say**: "Several patterns worth mentioning:
- **Custom hooks** for extracting reusable logic — `useDebounce` prevents excessive API calls during search, `useLocalStorage` abstracts JSON serialization for persistent state.
- **Portals** for modals — `createPortal` renders the modal outside the React tree to avoid CSS stacking context issues.
- **Composition over inheritance** — The Layout component wraps pages with Navbar and Sidebar using the `children` prop instead of HOCs or inheritance.
- **Controlled components** for all forms — React state is the single source of truth for form values, not the DOM.
- **useEffect cleanup** — The debounce hook returns a cleanup function to cancel pending timers, preventing stale updates and memory leaks."

---

## 13. Example Interview Scenarios

### Scenario 1: "Design a REST API for a task management system"

**How to answer using this project**:

"I'd structure it around two resources — Users and Tasks — with the following endpoints:

```
Auth:
  POST   /api/auth/register     → Create account, return JWT
  POST   /api/auth/login        → Authenticate, return JWT
  GET    /api/auth/me           → Get current user (protected)

Tasks (all protected):
  GET    /api/tasks             → List with filtering, sorting, pagination
  POST   /api/tasks             → Create (user ID from token, not body)
  GET    /api/tasks/stats       → Aggregated counts (before /:id route!)
  GET    /api/tasks/:id         → Get one (with ownership check)
  PUT    /api/tasks/:id         → Update (with ownership check)
  DELETE /api/tasks/:id         → Delete (with ownership check)
```

For the list endpoint, I'd support query parameters: `?status=in-progress&priority=high&search=deploy&sort=-dueDate&page=2&limit=10`. I'd build the MongoDB filter object conditionally, whitelist sortable fields to prevent injection, and return pagination metadata so the client knows if there are more pages.

For auth, I'd separate authentication (who are you? — JWT middleware) from authorization (can you do this? — ownership check in controllers). The middleware verifies the token and attaches the user; the controller checks if the user owns the resource."

### Scenario 2: "How would you handle a user uploading a profile picture?"

**How to answer using this project**:

"On the backend, I'd use multer with diskStorage for local development (or S3 in production). The configuration defines: (1) where files go (uploads/ directory), (2) how filenames are generated (timestamp prefix to avoid collisions), (3) which file types are allowed (check both MIME type and extension — MIME alone can be spoofed), and (4) a size limit (5MB to prevent abuse).

The flow: the client sends a multipart/form-data request, multer middleware processes it before the controller runs, the controller finds `req.file` already populated, validates ownership of the resource being updated, and saves the filename to the database. The file itself is already on disk — multer handled that.

On the frontend, I'd use a file input with `onChange` handler that checks the file type and size client-side for immediate feedback, then sends it via FormData with axios. I'd show a preview using `URL.createObjectURL(file)` before upload confirmation."

### Scenario 3: "Walk me through what happens when a user logs in"

**How to answer using this project**:

"Starting from the user clicking 'Login':

1. **React**: The form's `onSubmit` handler calls `e.preventDefault()`, validates fields client-side, calls `login(email, password)` from the AuthContext.

2. **AuthContext**: The `login` function dispatches `SET_LOADING`, then calls `api.post('/auth/login', { email, password })` using the configured Axios instance.

3. **Axios interceptor**: The request interceptor attaches any existing token (not relevant for login but the interceptor runs on all requests).

4. **Express**: The request hits `POST /api/auth/login`. The express-validator middleware checks that email is a valid format and password is present.

5. **Controller**: `User.findOne({ email }).select('+password')` — the `select('+password')` overrides the schema's `select: false` to include the hash. If no user found, return 401 with generic 'Invalid credentials' (no user enumeration).

6. **bcrypt comparison**: `user.matchPassword(password)` calls `bcrypt.compare(plaintext, hash)` — this is timing-safe to prevent timing attacks. If no match, same generic 401.

7. **Token creation**: `user.getSignedJwtToken()` creates a JWT with `{ id: user._id }` payload, signed with `JWT_SECRET`, expiring in 7 days.

8. **Response**: `{ success: true, token: 'eyJ...', user: { name, email, ... } }` — password is explicitly deleted from the response object.

9. **AuthContext**: Receives the response, dispatches `LOGIN_SUCCESS` with token and user. The reducer sets `isAuthenticated: true`, stores the token in localStorage.

10. **React**: The ProtectedRoute component re-evaluates — `isAuthenticated` is now true, so it renders the Dashboard instead of redirecting to login.

11. **Subsequent requests**: The Axios request interceptor reads the token from localStorage and attaches it as `Authorization: Bearer eyJ...` on every API call."

### Scenario 4: "How would you add real-time updates to this app?"

**How to answer** (showing you can think beyond what's built):

"I'd add Socket.io. On the server, I'd create a socket connection after the HTTP server starts and authenticate socket connections using the same JWT (passed as a query param on connection). When a task is created, updated, or deleted via the REST API, the controller would emit an event to the relevant user's socket room. On the client, I'd create a useSocket custom hook that connects on mount, joins the user's room, and listens for task events. When an event arrives, it dispatches to the TaskContext reducer — same actions as the CRUD functions, just triggered by socket instead of API response. This gives you real-time sync across tabs/devices without changing the existing state management architecture."

### Scenario 5: "This app uses localStorage for tokens. What are the security implications?"

**How to answer**:

"localStorage is vulnerable to XSS — if an attacker injects JavaScript (via a stored XSS vulnerability), they can read `localStorage.getItem('token')` and steal the JWT. The safer alternative is HttpOnly cookies, which JavaScript can't access. However, cookies require CSRF protection (SameSite attribute, CSRF tokens) and complicate the CORS setup.

For this practice project, localStorage is acceptable because:
1. The app doesn't accept arbitrary HTML input (no rich text editor, no dangerouslySetInnerHTML)
2. React auto-escapes JSX content, providing XSS protection by default
3. The simpler auth flow makes the learning curve gentler

In production, I'd use HttpOnly cookies with SameSite=Strict, short-lived access tokens (15 min), and a secure refresh token rotation mechanism. The Axios interceptor pattern would change from reading localStorage to relying on the browser automatically sending cookies."

### Scenario 6: "How would you scale this to handle 100,000 users?"

**How to answer** (system design thinking):

"Several changes:

**Database**: Replace the single MongoDB instance with a replica set for read scaling and high availability. Add MongoDB Atlas Search instead of regex for text search. Consider sharding by user ID if the dataset grows beyond a single server.

**File storage**: Move from local disk to AWS S3 or Cloudinary. Local disk doesn't work across multiple server instances and has no CDN.

**Caching**: Add Redis for frequently accessed data like user profiles and task stats. Cache the aggregation pipeline results with a short TTL.

**Authentication**: Switch to short-lived access tokens (15 min) + refresh tokens with rotation. Add rate limiting on auth endpoints (5 attempts per minute) to prevent brute-force.

**API**: Add request throttling, response compression (gzip), and consider GraphQL if the frontend needs flexible data fetching.

**Infrastructure**: Containerize with Docker, deploy to Kubernetes or ECS, put behind a load balancer. The stateless JWT auth means any server can handle any request — no sticky sessions needed.

**Monitoring**: Add structured logging (Pino), APM (Datadog/New Relic), and the health check endpoint already exists for load balancer probes."

---

## 14. API Reference

### Authentication Endpoints

#### Register
```
POST /api/auth/register
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "password123"
}

Response (201):
{
  "success": true,
  "token": "eyJhbGciOiJIUzI1NiIs...",
  "user": {
    "_id": "...",
    "name": "John Doe",
    "email": "john@example.com",
    "role": "user",
    "avatar": "default-avatar.png",
    "createdAt": "2024-01-15T..."
  }
}
```

#### Login
```
POST /api/auth/login
Content-Type: application/json

{
  "email": "john@example.com",
  "password": "password123"
}

Response (200): Same shape as register
```

#### Get Current User
```
GET /api/auth/me
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...

Response (200):
{
  "success": true,
  "data": { "_id": "...", "name": "John Doe", ... }
}
```

### Task Endpoints (All require Authorization header)

#### List Tasks (with filtering, sorting, pagination)
```
GET /api/tasks?status=in-progress&priority=high&search=deploy&sort=-dueDate&page=1&limit=10
Authorization: Bearer eyJ...

Response (200):
{
  "success": true,
  "count": 3,
  "pagination": {
    "next": { "page": 2, "limit": 10 },
    "prev": null,
    "totalPages": 5
  },
  "data": [
    {
      "_id": "...",
      "title": "Deploy to production",
      "description": "...",
      "status": "in-progress",
      "priority": "high",
      "dueDate": "2024-02-01T...",
      "tags": ["deployment", "urgent"],
      "user": { "_id": "...", "name": "John Doe" },
      "isOverdue": false,
      "createdAt": "...",
      "updatedAt": "..."
    }
  ]
}
```

#### Create Task
```
POST /api/tasks
Authorization: Bearer eyJ...
Content-Type: application/json

{
  "title": "Deploy to production",
  "description": "Push the v2 release",
  "status": "todo",
  "priority": "high",
  "dueDate": "2024-02-01",
  "tags": ["deployment", "urgent"]
}

Response (201): { "success": true, "data": { ... } }
```

#### Get Single Task
```
GET /api/tasks/:id
Authorization: Bearer eyJ...

Response (200): { "success": true, "data": { ... } }
```

#### Update Task
```
PUT /api/tasks/:id
Authorization: Bearer eyJ...
Content-Type: application/json

{ "status": "done" }

Response (200): { "success": true, "data": { ...updated task... } }
```

#### Delete Task
```
DELETE /api/tasks/:id
Authorization: Bearer eyJ...

Response (200): { "success": true, "data": {} }
```

#### Get Task Stats
```
GET /api/tasks/stats
Authorization: Bearer eyJ...

Response (200):
{
  "success": true,
  "data": {
    "todo": 5,
    "in-progress": 3,
    "done": 12,
    "total": 20
  }
}
```

#### Upload Attachment
```
PUT /api/tasks/:id/attachment
Authorization: Bearer eyJ...
Content-Type: multipart/form-data

file: [image file, max 5MB, jpeg/png/gif/webp only]

Response (200): { "success": true, "data": { ...task with attachment field... } }
```

### Error Response Shapes

```javascript
// Validation error (400)
{
  "success": false,
  "errors": [
    { "field": "email", "message": "Please provide a valid email" },
    { "field": "password", "message": "Password must be at least 6 characters" }
  ]
}

// Authentication error (401)
{ "success": false, "error": "Not authorized — token is invalid or expired" }

// Authorization error (403)
{ "success": false, "error": "Not authorized to access this task" }

// Not found (404)
{ "success": false, "error": "Task not found" }

// Server error (500, development only includes stack)
{ "success": false, "error": "Server Error", "stack": "Error: ...\n    at ..." }
```

---

## Quick Reference: Running the Project

```bash
# Install all dependencies
npm install && npm run install-all

# Start MongoDB (must be running on localhost:27017)
# Windows: net start MongoDB
# Mac: brew services start mongodb-community
# Linux: sudo systemctl start mongod

# Run both servers concurrently
npm run dev

# Or run separately:
npm run server    # Backend on http://localhost:5000
npm run client    # Frontend on http://localhost:3000

# Test the API directly:
# Health check
curl http://localhost:5000/api/health

# Register
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Test User","email":"test@example.com","password":"password123"}'
```

---

*This documentation reflects the project as built. Read through the source code alongside this guide — the inline comments explain the "why" behind each pattern, while this document explains how all the pieces fit together.*
