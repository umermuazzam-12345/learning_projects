# Chapter 11: 6-Week MERN Stack Interview Study Plan

---

## Overview

| Detail | Plan |
|--------|------|
| **Duration** | 6 weeks |
| **Daily commitment** | 3-4 hours |
| **Problems per day** | 2-3 coding problems |
| **Total problems** | ~100 problems over 6 weeks |
| **Platforms** | LeetCode, HackerRank, FrontendMasters |
| **Goal** | Be fully prepared for MERN full-stack interviews |

**Daily Schedule Template:**

```
Hour 1:     Theory / Concept study (read, take notes)
Hour 2:     Coding problems / Hands-on practice
Hour 3:     Build / Implement (mini-projects, code along)
Hour 3.5-4: Review / Flashcards / Spaced repetition
```

---

## Week 1: JavaScript Deep Dive

**Goal:** Master the JavaScript fundamentals that interviewers test most heavily.

---

### Day 1 (Monday): Execution Context, Hoisting, Scope

**Topics:**
- Global execution context vs function execution context
- Creation phase vs execution phase
- Variable hoisting (`var`, `let`, `const`)
- Function hoisting (declarations vs expressions)
- Scope chain (global, function, block)
- Temporal dead zone

**Practice Problems:**
- [ ] Predict the output of 10 hoisting/scope code snippets
- [ ] Write a function that demonstrates closure over a loop variable (the classic `var` in a for-loop problem)
- [ ] LeetCode: #2620 - Counter (Easy)

**Resources:**
- MDN: Closures (https://developer.mozilla.org/en-US/docs/Web/JavaScript/Closures)
- JavaScript.info: Variable scope, closure (https://javascript.info/closure)

---

### Day 2 (Tuesday): Closures, `this`, and Binding

**Topics:**
- Closures (definition, use cases, memory implications)
- `this` keyword in all contexts (global, object, arrow, constructor, event)
- `call()`, `apply()`, `bind()` -- when and why
- Arrow functions and lexical `this`
- Implicit vs explicit binding

**Practice Problems:**
- [ ] Implement your own `bind()` function (polyfill)
- [ ] Solve 5 "what is the value of `this`?" output-prediction problems
- [ ] Write a debounce function using closures
- [ ] LeetCode: #2665 - Counter II (Easy)

**Resources:**
- You Don't Know JS: this & Object Prototypes (free on GitHub)

---

### Day 3 (Wednesday): Prototypes, Classes, and Inheritance

**Topics:**
- Prototype chain and `__proto__`
- `Object.create()`, `Object.getPrototypeOf()`
- Constructor functions and `new` keyword
- ES6 classes (syntactic sugar over prototypes)
- Inheritance with `extends` and `super`
- Static methods and properties

**Practice Problems:**
- [ ] Implement a class hierarchy: `Shape` -> `Rectangle` -> `Square` with area methods
- [ ] Implement `instanceof` from scratch
- [ ] Predict output of prototype chain questions (5 snippets)
- [ ] LeetCode: #2694 - Event Emitter (Medium)

**Resources:**
- JavaScript.info: Prototypal inheritance (https://javascript.info/prototype-inheritance)

---

### Day 4 (Thursday): Promises, Async/Await, Event Loop

**Topics:**
- Promise states (pending, fulfilled, rejected)
- Promise chaining vs `async/await`
- `Promise.all()`, `Promise.allSettled()`, `Promise.race()`, `Promise.any()`
- Error handling with try/catch and `.catch()`
- Microtasks vs macrotasks
- Event loop in detail (call stack, task queue, microtask queue)

**Practice Problems:**
- [ ] Implement `Promise.all()` from scratch
- [ ] Implement `Promise.race()` from scratch
- [ ] Solve 5 event loop output-prediction problems
- [ ] Write a `retry()` function: retries an async function N times with delay
- [ ] LeetCode: #2621 - Sleep (Easy)
- [ ] LeetCode: #2637 - Promise Time Limit (Medium)

**Resources:**
- JavaScript.info: Microtasks (https://javascript.info/microtask-queue)
- Jake Archibald: In The Loop (YouTube video)

---

### Day 5 (Friday): Array Methods, Destructuring, ES6+ Features

**Topics:**
- `map`, `filter`, `reduce`, `find`, `some`, `every`, `flat`, `flatMap`
- Spread and rest operators
- Destructuring (objects, arrays, nested, defaults)
- Template literals and tagged templates
- Optional chaining (`?.`) and nullish coalescing (`??`)
- Symbols, iterators, generators

**Practice Problems:**
- [ ] Implement `Array.prototype.map()` from scratch
- [ ] Implement `Array.prototype.reduce()` from scratch
- [ ] Implement `Array.prototype.flat()` with configurable depth
- [ ] Solve 5 array transformation problems using only `map`, `filter`, `reduce`
- [ ] LeetCode: #2626 - Array Reduce Transformation (Easy)
- [ ] LeetCode: #2634 - Filter Elements from Array (Easy)

**Resources:**
- MDN: Array methods reference

---

### Day 6 (Saturday): Advanced Patterns and Coding Challenges

**Topics:**
- Currying and partial application
- Memoization
- Debounce and throttle (deep dive)
- Module pattern (IIFE, CommonJS, ESM)
- Proxy and Reflect
- WeakMap, WeakSet use cases

**Practice Problems:**
- [ ] Implement a curry function that works for any number of arguments
- [ ] Implement a memoize function with cache eviction (LRU)
- [ ] Implement debounce with immediate/leading option
- [ ] Implement throttle
- [ ] LeetCode: #2623 - Memoize (Medium)
- [ ] LeetCode: #2627 - Debounce (Medium)

**Resources:**
- Frontend Masters: JavaScript: The Hard Parts

---

### Day 7 (Sunday): Week 1 Review and Assessment

**Activities:**
- [ ] Review all notes from the week (1 hour)
- [ ] Take a JavaScript quiz (online or self-made, 30 min)
- [ ] Solve 3 mixed JavaScript problems without hints
- [ ] Write a summary of the top 20 concepts you learned
- [ ] Identify weak areas to revisit in Week 6

**Self-Assessment Checklist:**
- [ ] I can explain closures and give 3 real-world use cases
- [ ] I can predict the value of `this` in any context
- [ ] I can explain the event loop and microtask/macrotask difference
- [ ] I can implement `Promise.all` from scratch
- [ ] I can implement debounce, throttle, and memoize
- [ ] I can explain prototypal inheritance clearly

---

## Week 2: React Mastery

**Goal:** Master React concepts, hooks, patterns, and performance optimization.

---

### Day 8 (Monday): React Core Concepts

**Topics:**
- Virtual DOM and reconciliation algorithm
- JSX compilation (what JSX becomes)
- Component lifecycle (class and hooks equivalent)
- State vs props
- Unidirectional data flow
- React strict mode and what it catches

**Practice Problems:**
- [ ] Build a Counter component with increment, decrement, and reset
- [ ] Build a Toggle component with show/hide functionality
- [ ] Convert a class component to a function component with hooks
- [ ] LeetCode: #2721 - Execute Asynchronous Functions in Parallel (Medium)

**Resources:**
- React.dev (official docs): https://react.dev/learn

---

### Day 9 (Tuesday): useState, useEffect, useRef Deep Dive

**Topics:**
- `useState` with primitive and object state
- Lazy initialization of state
- `useEffect` dependency array (empty, specific, no array)
- `useEffect` cleanup function
- `useRef` for DOM access and mutable values
- Avoiding infinite re-render loops

**Practice Problems:**
- [ ] Build a Stopwatch (start, stop, reset using useRef for interval)
- [ ] Build a component that fetches data on mount with loading/error states
- [ ] Build a "previous value" hook using useRef
- [ ] Build a window resize listener with proper cleanup

**Resources:**
- React.dev: Synchronizing with Effects (https://react.dev/learn/synchronizing-with-effects)

---

### Day 10 (Wednesday): useContext, useReducer, Custom Hooks

**Topics:**
- Context API (createContext, Provider, useContext)
- When to use Context vs prop drilling vs state management
- `useReducer` for complex state
- Building custom hooks (rules of hooks)
- Composing hooks

**Practice Problems:**
- [ ] Build a Theme context (dark/light mode toggle)
- [ ] Build a Todo app using `useReducer` (add, delete, toggle, filter)
- [ ] Build a `useLocalStorage` custom hook
- [ ] Build a `useFetch` custom hook with caching
- [ ] Build a `useDebounce` custom hook

**Resources:**
- React.dev: Reusing Logic with Custom Hooks

---

### Day 11 (Thursday): Performance Optimization

**Topics:**
- `React.memo` and when to use it
- `useMemo` and `useCallback`
- Avoiding unnecessary re-renders
- React DevTools Profiler
- Code splitting with `React.lazy` and `Suspense`
- Virtualized lists (react-window or react-virtuoso)
- State colocation (keep state close to where it is used)

**Practice Problems:**
- [ ] Identify and fix performance issues in a provided component (re-render exercise)
- [ ] Implement a virtualized list of 10,000 items
- [ ] Implement route-based code splitting in a React Router app
- [ ] Optimize a parent-child component tree using memo and useCallback

**Resources:**
- React.dev: React Compiler / useMemo reference
- Kent C. Dodds: When to useMemo and useCallback (blog post)

---

### Day 12 (Friday): Forms, Routing, and State Management

**Topics:**
- Controlled vs uncontrolled forms
- Form validation (custom + react-hook-form)
- React Router v6 (Routes, Route, Link, useNavigate, useParams, useSearchParams)
- Nested routes and layouts
- Protected routes
- Global state: Context vs Redux vs Zustand (when to use each)

**Practice Problems:**
- [ ] Build a multi-step registration form with validation
- [ ] Implement a protected route that redirects to login
- [ ] Build a mini app with React Router: Home, About, Products list, Product detail
- [ ] Implement a shopping cart using Context API with useReducer

**Resources:**
- React Router docs: https://reactrouter.com
- React Hook Form docs: https://react-hook-form.com

---

### Day 13 (Saturday): Patterns, Testing, and Advanced Topics

**Topics:**
- Component patterns: container/presentational, compound components, render props, HOCs
- Error boundaries
- Portals
- React Testing Library basics (render, screen, fireEvent, waitFor)
- Testing custom hooks
- Server-side rendering concepts (Next.js basics)

**Practice Problems:**
- [ ] Build a Modal component using portals
- [ ] Build an ErrorBoundary component with fallback UI
- [ ] Write tests for a TodoList component (add, delete, toggle)
- [ ] Write tests for a custom `useFetch` hook
- [ ] Build a compound component pattern (e.g., Tabs component)

**Resources:**
- Testing Library docs: https://testing-library.com/docs/react-testing-library/intro
- Patterns.dev: React patterns (https://www.patterns.dev)

---

### Day 14 (Sunday): Week 2 Review and Mini-Project

**Activities:**
- [ ] Review all React notes (1 hour)
- [ ] Build a mini-project (2 hours): A "Notes App" with:
  - CRUD operations for notes
  - Search and filter
  - Dark/light theme toggle (Context)
  - Local storage persistence (custom hook)
  - Responsive design
- [ ] Self-assessment quiz (30 min)

**Self-Assessment Checklist:**
- [ ] I can explain the Virtual DOM and reconciliation
- [ ] I know when to use each hook (useState, useEffect, useRef, useMemo, useCallback, useReducer, useContext)
- [ ] I can build custom hooks
- [ ] I understand React performance optimization techniques
- [ ] I can implement protected routes with React Router
- [ ] I can write basic tests with React Testing Library

---

## Week 3: Node.js, Express, and MongoDB

**Goal:** Master backend concepts, API design, and database operations.

---

### Day 15 (Monday): Node.js Core Concepts

**Topics:**
- Node.js architecture (V8, libuv, event loop)
- Modules (CommonJS vs ESM)
- File system operations (fs module, streams)
- Buffer and streams
- `process` object (env, argv, exit codes)
- Error handling patterns in Node.js

**Practice Problems:**
- [ ] Build a file reader that processes a large CSV file using streams
- [ ] Build a CLI tool that reads command line arguments and processes a file
- [ ] Implement a simple event emitter from scratch
- [ ] HackerRank: Solve 2 Node.js challenges

**Resources:**
- Node.js official docs: https://nodejs.org/docs/latest/api/
- Node.js Best Practices: https://github.com/goldbergyoni/nodebestpractices

---

### Day 16 (Tuesday): Express.js Deep Dive

**Topics:**
- Express application structure (MVC pattern)
- Routing (Router, route parameters, query params)
- Middleware (built-in, third-party, custom, error-handling)
- Request/response lifecycle
- Static files
- Template engines (awareness, not deep dive)

**Practice Problems:**
- [ ] Build a REST API with proper project structure (routes, controllers, middleware)
- [ ] Implement logging middleware that logs method, URL, status, and response time
- [ ] Implement input validation middleware using Joi or express-validator
- [ ] Implement rate limiting middleware from scratch (without a library)

**Resources:**
- Express.js docs: https://expressjs.com
- Express.js best practices: https://expressjs.com/en/advanced/best-practice-performance.html

---

### Day 17 (Wednesday): MongoDB and Mongoose

**Topics:**
- MongoDB CRUD operations (insertOne, find, updateOne, deleteOne)
- Mongoose schemas, models, and validation
- Schema types, defaults, required, enum, custom validators
- Virtuals and instance methods
- Population (references)
- Embedding vs referencing (data modeling)
- Indexes (single, compound, text, unique)

**Practice Problems:**
- [ ] Design and implement schemas for a blog (User, Post, Comment)
- [ ] Write queries: find with filters, sort, paginate, populate
- [ ] Implement a text search with MongoDB text index
- [ ] Write an aggregation pipeline to get top 5 authors by post count

**Resources:**
- MongoDB University free courses: https://learn.mongodb.com
- Mongoose docs: https://mongoosejs.com/docs/guide.html

---

### Day 18 (Thursday): Authentication and Authorization

**Topics:**
- Password hashing (bcrypt)
- JWT (access tokens, refresh tokens)
- Token storage (httpOnly cookies vs localStorage)
- Middleware for authentication
- Role-based access control (RBAC)
- OAuth concepts (Google, GitHub login)
- Security best practices (OWASP top 10 for APIs)

**Practice Problems:**
- [ ] Implement full auth flow: register, login, logout, refresh token
- [ ] Implement role-based middleware (admin, user, moderator)
- [ ] Implement "forgot password" with email reset link
- [ ] Add Google OAuth login using Passport.js

**Resources:**
- JWT.io: https://jwt.io
- OWASP API Security Top 10

---

### Day 19 (Friday): API Design and Advanced Patterns

**Topics:**
- RESTful API conventions (naming, versioning, status codes)
- Error handling (centralized error handler, custom error classes)
- Pagination (offset-based, cursor-based)
- Filtering, sorting, field selection
- File uploads with Multer
- API documentation (Swagger/OpenAPI)
- Caching with Redis basics

**Practice Problems:**
- [ ] Build a complete API for a Task Manager with:
  - CRUD operations
  - Authentication
  - Pagination, filtering, sorting
  - Error handling
  - Input validation
- [ ] Add Swagger documentation to your API
- [ ] Implement Redis caching for a frequently accessed endpoint

**Resources:**
- RESTful API design guide: https://restfulapi.net
- Swagger docs: https://swagger.io/docs/

---

### Day 20 (Saturday): Testing and Deployment

**Topics:**
- Unit testing with Jest
- Integration testing (API tests with Supertest)
- Mocking (database, external APIs)
- Environment variables and configuration
- Docker basics (Dockerfile, docker-compose)
- Deployment options (Heroku, Railway, AWS EC2, Render)
- CI/CD basics (GitHub Actions)

**Practice Problems:**
- [ ] Write unit tests for your auth controller (register, login)
- [ ] Write integration tests for your Task API (CRUD endpoints)
- [ ] Dockerize your Node.js + MongoDB app with docker-compose
- [ ] Set up a GitHub Actions workflow that runs tests on push

**Resources:**
- Jest docs: https://jestjs.io
- Supertest: https://github.com/ladejs/supertest

---

### Day 21 (Sunday): Week 3 Review and Full-Stack Mini-Project

**Activities:**
- [ ] Review all backend notes (1 hour)
- [ ] Connect your Week 2 React Notes App to your Task API (1.5 hours)
- [ ] Create a simple full-stack app with:
  - Auth (register/login)
  - CRUD operations
  - Error handling
  - At least one test
- [ ] Self-assessment

**Self-Assessment Checklist:**
- [ ] I can build a REST API with Express from scratch
- [ ] I can design MongoDB schemas with proper indexing
- [ ] I can implement JWT authentication with refresh tokens
- [ ] I can write API tests with Jest and Supertest
- [ ] I can explain the Node.js event loop
- [ ] I can implement pagination, filtering, and sorting in an API

---

## Week 4: DSA Part 1 -- Arrays, Strings, Linked Lists, Stacks, Queues

**Goal:** Solve the most common interview problems for these data structures.

**Daily Structure:**
- 30 min: Study the data structure / pattern theory
- 2.5 hours: Solve problems (aim for 3 per day)
- 30 min: Review solutions, note patterns

---

### Day 22 (Monday): Arrays -- Two Pointers, Sliding Window

**Theory:** Two pointer technique, sliding window, when to use each.

**Problems:**
- [ ] LeetCode #1: Two Sum (Easy)
- [ ] LeetCode #26: Remove Duplicates from Sorted Array (Easy)
- [ ] LeetCode #121: Best Time to Buy and Sell Stock (Easy)
- [ ] LeetCode #3: Longest Substring Without Repeating Characters (Medium)

**Pattern Notes:**
```
Two Pointers: Use when array is sorted or you need to find pairs
Sliding Window: Use for contiguous subarrays/substrings of variable size
```

---

### Day 23 (Tuesday): Arrays -- Sorting, Searching, Prefix Sum

**Theory:** Binary search, prefix sum array, common sorting patterns.

**Problems:**
- [ ] LeetCode #53: Maximum Subarray (Kadane's algorithm) (Medium)
- [ ] LeetCode #238: Product of Array Except Self (Medium)
- [ ] LeetCode #33: Search in Rotated Sorted Array (Medium)
- [ ] LeetCode #56: Merge Intervals (Medium)

---

### Day 24 (Wednesday): Strings -- Pattern Matching, Manipulation

**Theory:** String manipulation patterns, anagram checks, palindrome checks.

**Problems:**
- [ ] LeetCode #242: Valid Anagram (Easy)
- [ ] LeetCode #125: Valid Palindrome (Easy)
- [ ] LeetCode #49: Group Anagrams (Medium)
- [ ] LeetCode #5: Longest Palindromic Substring (Medium)

---

### Day 25 (Thursday): Strings -- Advanced + Hash Maps

**Theory:** Hash maps for frequency counting, string matching.

**Problems:**
- [ ] LeetCode #76: Minimum Window Substring (Hard)
- [ ] LeetCode #438: Find All Anagrams in a String (Medium)
- [ ] LeetCode #20: Valid Parentheses (Easy)
- [ ] LeetCode #Roman to Integer #13 (Easy)

---

### Day 26 (Friday): Linked Lists

**Theory:** Singly linked list, doubly linked list, fast/slow pointer technique.

**Problems:**
- [ ] LeetCode #206: Reverse Linked List (Easy)
- [ ] LeetCode #21: Merge Two Sorted Lists (Easy)
- [ ] LeetCode #141: Linked List Cycle (Easy)
- [ ] LeetCode #19: Remove Nth Node From End of List (Medium)
- [ ] LeetCode #143: Reorder List (Medium)

---

### Day 27 (Saturday): Stacks and Queues

**Theory:** Stack (LIFO), Queue (FIFO), monotonic stack, BFS with queue.

**Problems:**
- [ ] LeetCode #20: Valid Parentheses (Easy) -- if not already solved
- [ ] LeetCode #155: Min Stack (Medium)
- [ ] LeetCode #150: Evaluate Reverse Polish Notation (Medium)
- [ ] LeetCode #739: Daily Temperatures (Medium)
- [ ] LeetCode #232: Implement Queue using Stacks (Easy)

---

### Day 28 (Sunday): Week 4 Review

**Activities:**
- [ ] Re-solve 2-3 problems you struggled with (without looking at solutions)
- [ ] Review all pattern notes
- [ ] Create a cheat sheet of patterns: when to use two pointers, sliding window, stack, etc.
- [ ] Timed practice: solve 2 problems in 40 minutes (simulate interview conditions)

**Self-Assessment Checklist:**
- [ ] I can recognize when to use two pointers vs sliding window
- [ ] I can reverse a linked list iteratively and recursively
- [ ] I can solve stack-based problems (valid parentheses, next greater element)
- [ ] I can implement binary search correctly
- [ ] I can solve Kadane's algorithm from memory
- [ ] I can handle edge cases (empty arrays, single elements)

---

## Week 5: DSA Part 2 -- Trees, Graphs, Dynamic Programming, Recursion

**Goal:** Cover the more advanced data structures commonly asked in interviews.

---

### Day 29 (Monday): Binary Trees -- Traversal

**Theory:** Inorder, preorder, postorder (recursive and iterative), level-order (BFS).

**Problems:**
- [ ] LeetCode #104: Maximum Depth of Binary Tree (Easy)
- [ ] LeetCode #226: Invert Binary Tree (Easy)
- [ ] LeetCode #102: Binary Tree Level Order Traversal (Medium)
- [ ] LeetCode #543: Diameter of Binary Tree (Easy)

---

### Day 30 (Tuesday): Binary Search Trees

**Theory:** BST properties, search, insert, delete, validation.

**Problems:**
- [ ] LeetCode #98: Validate Binary Search Tree (Medium)
- [ ] LeetCode #230: Kth Smallest Element in a BST (Medium)
- [ ] LeetCode #235: Lowest Common Ancestor of a BST (Medium)
- [ ] LeetCode #108: Convert Sorted Array to BST (Easy)

---

### Day 31 (Wednesday): Graphs -- BFS and DFS

**Theory:** Graph representation (adjacency list/matrix), BFS, DFS, connected components.

**Problems:**
- [ ] LeetCode #200: Number of Islands (Medium)
- [ ] LeetCode #133: Clone Graph (Medium)
- [ ] LeetCode #207: Course Schedule (Medium) -- cycle detection
- [ ] LeetCode #733: Flood Fill (Easy)

---

### Day 32 (Thursday): Recursion and Backtracking

**Theory:** Base case and recursive case, call stack visualization, backtracking template.

**Problems:**
- [ ] LeetCode #46: Permutations (Medium)
- [ ] LeetCode #78: Subsets (Medium)
- [ ] LeetCode #39: Combination Sum (Medium)
- [ ] LeetCode #79: Word Search (Medium)

---

### Day 33 (Friday): Dynamic Programming -- Basics

**Theory:** Memoization (top-down) vs tabulation (bottom-up), identifying overlapping subproblems, optimal substructure.

**Problems:**
- [ ] LeetCode #70: Climbing Stairs (Easy)
- [ ] LeetCode #198: House Robber (Medium)
- [ ] LeetCode #322: Coin Change (Medium)
- [ ] LeetCode #300: Longest Increasing Subsequence (Medium)

---

### Day 34 (Saturday): Dynamic Programming -- Intermediate

**Theory:** 2D DP, string DP, knapsack pattern.

**Problems:**
- [ ] LeetCode #62: Unique Paths (Medium)
- [ ] LeetCode #1143: Longest Common Subsequence (Medium)
- [ ] LeetCode #416: Partition Equal Subset Sum (Medium)
- [ ] LeetCode #152: Maximum Product Subarray (Medium)

---

### Day 35 (Sunday): Week 5 Review

**Activities:**
- [ ] Re-solve the hardest 3 problems from this week
- [ ] Create a DP pattern identification guide:
  - "Can I break this into smaller subproblems?" -> DP
  - "Does the order of choices matter?" -> Backtracking
  - "Am I searching a graph/grid?" -> BFS/DFS
- [ ] Timed practice: solve 2 medium problems in 45 minutes
- [ ] Review tree/graph traversal implementations

**Self-Assessment Checklist:**
- [ ] I can traverse a binary tree in all 4 orders
- [ ] I can perform BFS and DFS on a graph
- [ ] I can identify when to use DP vs greedy vs backtracking
- [ ] I can solve basic DP problems (climbing stairs, coin change, house robber)
- [ ] I can detect cycles in a graph

---

## Week 6: System Design + Mock Interviews + Revision

**Goal:** Tie everything together. Practice under realistic conditions.

---

### Day 36 (Monday): System Design Review

**Topics:**
- Review Chapter 9 (System Design for MERN)
- Practice designing a URL Shortener (write it out fully in 30 minutes)
- Practice designing a Chat Application (30 minutes)
- Review all architecture diagrams

**Activities:**
- [ ] Draw the architecture for a URL Shortener from memory
- [ ] Design a Chat Application: schema, API, socket events, scaling
- [ ] Review caching strategies, database scaling, message queues
- [ ] Write out the system design interview framework on a notecard

---

### Day 37 (Tuesday): System Design Practice

**Topics:**
- Practice designing an E-Commerce Platform (45 minutes, timed)
- Practice designing a Social Media Feed (45 minutes, timed)
- Focus on trade-offs and scaling discussion

**Activities:**
- [ ] Design E-Commerce: product catalog, cart, orders, payment
- [ ] Design Social Feed: feed generation (push vs pull), pagination, caching
- [ ] Practice explaining your design out loud (record yourself)
- [ ] Review notification system and file upload service designs

---

### Day 38 (Wednesday): Mock Interview 1 -- Technical

**Simulate a 60-minute technical interview:**

**Round 1 (20 min): JavaScript/React Concepts**
- Pick 10 random rapid-fire questions from Chapter 10
- Answer each in 1-2 minutes
- Record yourself or have a friend ask the questions

**Round 2 (40 min): Coding Problem**
- Pick a medium LeetCode problem you have NOT solved before
- Set a 35-minute timer
- Solve on paper or a plain text editor (no autocomplete)
- Talk through your approach out loud

**After the mock:**
- [ ] Grade yourself honestly (concept explanations, code correctness, communication)
- [ ] Note areas that need more practice

---

### Day 39 (Thursday): Mock Interview 2 -- Full-Stack Coding

**Simulate a 90-minute full-stack coding challenge:**

**Build a mini full-stack feature from scratch:**
- REST API with Node.js/Express + MongoDB (3 endpoints)
- React frontend that consumes the API
- Include authentication (JWT)
- Time yourself: 90 minutes total

**Suggested project:** A "Bookmark Manager"
- Register/Login
- Add a bookmark (URL + title + tags)
- List bookmarks with search by tag
- Delete a bookmark

**After the mock:**
- [ ] Did you finish in time?
- [ ] Is the code clean and well-structured?
- [ ] Are there any bugs?
- [ ] Could you explain every decision you made?

---

### Day 40 (Friday): Mock Interview 3 -- System Design + Behavioral

**Part 1 (45 min): System Design**
- Pick one: Design Instagram, Design Uber, or Design a Notification System
- Set a timer for 40 minutes
- Use the framework: Requirements -> Estimation -> High-Level -> Deep Dive -> Scaling
- Draw on paper or whiteboard

**Part 2 (30 min): Behavioral**
- Answer these questions out loud (or with a friend):
  1. Tell me about yourself
  2. Describe your most challenging project
  3. How do you handle a disagreement with a teammate?
  4. What is your biggest weakness?
  5. Why do you want to work here? (pick a company)

**After the mock:**
- [ ] Did you cover all steps in the system design framework?
- [ ] Did you discuss trade-offs proactively?
- [ ] Were your behavioral answers concise and using STAR?

---

### Day 41 (Saturday): Weak Areas and Revision

**Activities:**
- [ ] Review your self-assessment checklists from Weeks 1-5
- [ ] Identify your 3 weakest areas
- [ ] Spend 1 hour on each weak area:
  - Re-read theory
  - Solve 2 more problems
  - Practice explaining the concept out loud
- [ ] Review your top 10 hardest problems (just read solutions, understand patterns)
- [ ] Review all behavioral answers one more time

---

### Day 42 (Sunday): Final Review and Confidence Building

**Morning (2 hours):**
- [ ] Quick review of all cheat sheets and pattern notes
- [ ] Solve 2 easy/medium problems to build confidence (pick ones you enjoy)
- [ ] Review your "Tell me about yourself" and top 3 project stories

**Afternoon (1 hour):**
- [ ] Prepare your interview day checklist:
  - [ ] Laptop charged and setup tested
  - [ ] Quiet environment
  - [ ] Water and snacks
  - [ ] Resume printed (if in-person)
  - [ ] 5 questions for the interviewer written down
  - [ ] Notepad and pen
- [ ] Lay out clothes (if in-person)
- [ ] Set alarm for morning

**Evening:**
- [ ] Relax. Do NOT study. Watch a movie, exercise, or hang out with friends.
- [ ] Get 7-8 hours of sleep.

---

## Revision Strategy

### Spaced Repetition Schedule

Review material at increasing intervals to maximize retention:

| When | What to Review |
|------|---------------|
| Same day | Notes from today's study session |
| Next day | Quick review of yesterday's key concepts |
| Day 3 | Review concepts from 3 days ago |
| Day 7 | Weekly review (all concepts from the week) |
| Day 14 | Bi-weekly review (hardest concepts from 2 weeks ago) |
| Day 30 | Monthly review (all major topics) |

### Flashcard System

Create flashcards for:
- JavaScript concepts (closures, event loop, prototypes)
- React hooks (when to use each)
- MongoDB query syntax (aggregation stages)
- DSA patterns (when to use which technique)
- System design components (load balancer, cache, queue)

Use Anki (free) or physical index cards.

### Problem Patterns Cheat Sheet

```
Array/String:
  - Sorted array? -> Two pointers or binary search
  - Subarray/substring? -> Sliding window
  - Pairs that sum to X? -> Hash map
  - Maximum/minimum subarray? -> Kadane's / DP

Linked List:
  - Find middle? -> Fast/slow pointers
  - Detect cycle? -> Fast/slow pointers
  - Reverse? -> Three pointers (prev, curr, next)

Tree:
  - Level by level? -> BFS (queue)
  - Path from root? -> DFS (recursion/stack)
  - BST search? -> Compare and go left/right

Graph:
  - Shortest path (unweighted)? -> BFS
  - Connected components? -> DFS/BFS
  - Cycle detection? -> DFS with visited set
  - Topological sort? -> DFS or Kahn's algorithm

Dynamic Programming:
  - "How many ways...?" -> DP
  - "Minimum/maximum cost...?" -> DP
  - "Is it possible...?" -> DP (boolean)
  - "Longest/shortest...?" -> DP
```

---

## Practice Platforms

| Platform | Best For | Link |
|----------|----------|------|
| **LeetCode** | DSA problems, company-tagged questions | https://leetcode.com |
| **HackerRank** | JavaScript/Node.js specific challenges | https://hackerrank.com |
| **Frontend Mentor** | React UI challenges | https://frontendmentor.io |
| **Exercism** | JavaScript track (fundamentals) | https://exercism.org/tracks/javascript |
| **NeetCode** | Curated problem lists with video explanations | https://neetcode.io |
| **freeCodeCamp** | Full-stack projects | https://freecodecamp.org |
| **GreatFrontEnd** | Frontend interview questions | https://greatfrontend.com |
| **MongoDB University** | MongoDB courses (free) | https://learn.mongodb.com |

---

## Tips for the Final Days Before the Interview

### 3 Days Before
- [ ] Stop learning new material
- [ ] Review your cheat sheets and notes only
- [ ] Solve 1-2 easy problems to stay sharp
- [ ] Confirm interview time, location/link, and interviewer names
- [ ] Research the interviewers on LinkedIn (if known)

### 1 Day Before
- [ ] Light review only (30 minutes max)
- [ ] Prepare everything you need (resume, laptop, water)
- [ ] Do something relaxing in the evening
- [ ] Go to bed at your normal time (do not stay up late studying)

### Day of the Interview
- [ ] Wake up with plenty of time (no rushing)
- [ ] Eat a good breakfast
- [ ] Review your "Tell me about yourself" one last time
- [ ] Arrive early / log in 5 minutes before the call
- [ ] Take a deep breath. You have prepared for 6 weeks. You are ready.

### Mindset Reminders
- It is okay to not know everything. How you think through problems matters more.
- Silence is worse than a wrong answer. Always communicate your thought process.
- Interviewers want you to succeed. They are looking for signals that you can do the job, not trying to trick you.
- One bad interview does not define you. Every interview is practice for the next one.
- You have already done the hardest part: putting in the work.

---

## Progress Tracker

Copy this checklist to track your daily progress:

### Week 1: JavaScript
- [ ] Day 1: Execution Context, Hoisting, Scope
- [ ] Day 2: Closures, `this`, Binding
- [ ] Day 3: Prototypes, Classes, Inheritance
- [ ] Day 4: Promises, Async/Await, Event Loop
- [ ] Day 5: Array Methods, ES6+ Features
- [ ] Day 6: Advanced Patterns
- [ ] Day 7: Week 1 Review

### Week 2: React
- [ ] Day 8: React Core Concepts
- [ ] Day 9: useState, useEffect, useRef
- [ ] Day 10: useContext, useReducer, Custom Hooks
- [ ] Day 11: Performance Optimization
- [ ] Day 12: Forms, Routing, State Management
- [ ] Day 13: Patterns, Testing, Advanced
- [ ] Day 14: Week 2 Review + Mini-Project

### Week 3: Node.js, Express, MongoDB
- [ ] Day 15: Node.js Core Concepts
- [ ] Day 16: Express.js Deep Dive
- [ ] Day 17: MongoDB and Mongoose
- [ ] Day 18: Authentication and Authorization
- [ ] Day 19: API Design and Advanced Patterns
- [ ] Day 20: Testing and Deployment
- [ ] Day 21: Week 3 Review + Full-Stack Mini-Project

### Week 4: DSA Part 1
- [ ] Day 22: Arrays -- Two Pointers, Sliding Window
- [ ] Day 23: Arrays -- Sorting, Searching, Prefix Sum
- [ ] Day 24: Strings -- Pattern Matching
- [ ] Day 25: Strings + Hash Maps
- [ ] Day 26: Linked Lists
- [ ] Day 27: Stacks and Queues
- [ ] Day 28: Week 4 Review

### Week 5: DSA Part 2
- [ ] Day 29: Binary Trees -- Traversal
- [ ] Day 30: Binary Search Trees
- [ ] Day 31: Graphs -- BFS and DFS
- [ ] Day 32: Recursion and Backtracking
- [ ] Day 33: Dynamic Programming -- Basics
- [ ] Day 34: Dynamic Programming -- Intermediate
- [ ] Day 35: Week 5 Review

### Week 6: System Design + Mock Interviews
- [ ] Day 36: System Design Review
- [ ] Day 37: System Design Practice
- [ ] Day 38: Mock Interview 1 (Technical)
- [ ] Day 39: Mock Interview 2 (Full-Stack Coding)
- [ ] Day 40: Mock Interview 3 (System Design + Behavioral)
- [ ] Day 41: Weak Areas and Revision
- [ ] Day 42: Final Review + Rest

---

**Total Problems Solved:** _____ / 100

**Confidence Level (1-10):**
- JavaScript: _____
- React: _____
- Node.js/Express: _____
- MongoDB: _____
- DSA: _____
- System Design: _____
- Behavioral: _____

---

**You have put in the work. Trust your preparation. Go get that offer.**

---

**Previous Chapter:** [Chapter 10 - Mock Interview Practice](./Chapter_10_Mock_Interview_Practice.md)
