# Project 1: Todo API (Beginner)

A simple REST API for managing todos. This project practices:
- Layered architecture (routes → controllers → services → models)
- Environment configuration
- Error handling
- Input validation
- Basic authentication

---

## Setup

```bash
cd projects/01-todo-api
npm install
cp .env.example .env
npm run dev
```

## Practice Exercises

Work through these in order. Each one reinforces a concept from the guide.

### Exercise 1: Fix the Folder Structure
The project follows the recommended layered architecture. Read through each file and understand the flow from route → controller → service → model.

### Exercise 2: Add Environment Validation
Open `src/config/index.js` — it's missing Joi validation. Add schema validation for all env vars (see guide section 02).

### Exercise 3: Complete the Auth System
- `src/services/auth.service.js` has `register` and `login` — add `refreshToken` and `logout`
- `src/api/middlewares/auth.middleware.js` — add role-based `authorize()` middleware

### Exercise 4: Add Validation
- Create Joi schemas in `src/api/validators/todo.validator.js`
- Wire them into routes using the validate middleware

### Exercise 5: Add Tests
- Write unit tests for `todo.service.js`
- Write integration tests for the todo endpoints using Supertest

### Exercise 6: Add Features
- Add a `PUT /api/v1/todos/:id` endpoint to update a todo
- Add filtering: `GET /api/v1/todos?completed=true`
- Add pagination: `GET /api/v1/todos?page=1&limit=10`

---

## API Endpoints

| Method | URL | Auth | Description |
|--------|-----|------|-------------|
| POST | /api/v1/auth/register | No | Register new user |
| POST | /api/v1/auth/login | No | Login |
| GET | /api/v1/todos | Yes | Get user's todos |
| POST | /api/v1/todos | Yes | Create a todo |
| GET | /api/v1/todos/:id | Yes | Get a specific todo |
| DELETE | /api/v1/todos/:id | Yes | Delete a todo |
| GET | /health | No | Health check |
