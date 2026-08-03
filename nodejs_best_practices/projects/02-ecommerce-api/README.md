# Project 2: E-commerce API (Intermediate)

A production-style REST API for an e-commerce platform. This project practices ALL best practices from the guide in a real-world context.

---

## Setup

```bash
cd projects/02-ecommerce-api
npm install
cp .env.example .env
# Start MongoDB and Redis (Docker recommended)
docker compose up -d mongo redis
npm run dev
```

## Features Included

- User registration + JWT auth with refresh tokens
- Product CRUD with image handling
- Order creation with stock management (transactions)
- Role-based access (user vs admin)
- Input validation (Joi)
- Pagination, filtering, sorting on all list endpoints
- Structured logging (Winston)
- Request ID tracing
- API versioning (v1)
- Health check endpoint
- Reusable paginate plugin for Mongoose
- Docker + docker-compose setup

## Practice Exercises

### Exercise 1: Add a Review System
- Create `Review` model (rating 1-5, comment, user, product)
- Create review service, controller, routes
- Users can only review products they've purchased
- Calculate average rating on the product (virtual or aggregation)

### Exercise 2: Add Search
- Add full-text search to products (`name` and `description`)
- Add text index to the product model
- Wire it into `GET /api/v1/products?search=keyword`

### Exercise 3: Add Caching
- Install `ioredis`
- Cache product listings in Redis with 5-minute TTL
- Invalidate cache when a product is created/updated/deleted

### Exercise 4: Add Email Service
- Create `email.service.js` using nodemailer
- Send welcome email on registration
- Send order confirmation email

### Exercise 5: Dockerize
- Complete the Dockerfile (already started)
- Run the full stack with `docker compose up`

### Exercise 6: Write Full Test Suite
- Unit tests for all services
- Integration tests for all endpoints
- Test auth, permissions, edge cases

---

## API Endpoints

### Auth
| Method | URL | Auth | Description |
|--------|-----|------|-------------|
| POST | /api/v1/auth/register | No | Register |
| POST | /api/v1/auth/login | No | Login |
| POST | /api/v1/auth/refresh-token | No | Refresh access token |
| POST | /api/v1/auth/logout | Yes | Logout |

### Products
| Method | URL | Auth | Description |
|--------|-----|------|-------------|
| GET | /api/v1/products | No | List (paginated, filterable) |
| GET | /api/v1/products/:id | No | Get one |
| POST | /api/v1/products | Admin | Create |
| PUT | /api/v1/products/:id | Admin | Update |
| DELETE | /api/v1/products/:id | Admin | Delete |

### Orders
| Method | URL | Auth | Description |
|--------|-----|------|-------------|
| POST | /api/v1/orders | Yes | Create order |
| GET | /api/v1/orders | Yes | Get user's orders |
| GET | /api/v1/orders/:id | Yes | Get one order |
| PATCH | /api/v1/orders/:id/status | Admin | Update status |

### Other
| Method | URL | Auth | Description |
|--------|-----|------|-------------|
| GET | /health | No | Health check |
