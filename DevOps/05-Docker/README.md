# Module 05 — Containerization with Docker

## Learning Objectives
- Understand containers vs VMs
- Build Docker images with Dockerfiles
- Manage containers, volumes, and networks
- Use Docker Compose for multi-container apps
- Follow Docker best practices and security

> **Why Docker?** Remember "it works on my machine"? Docker eliminates that. Your MERN app runs the same everywhere — dev, staging, production.

---

## 5.1 Containers vs Virtual Machines

```
Virtual Machines:                    Containers:
┌─────────┐ ┌─────────┐            ┌─────────┐ ┌─────────┐
│  App A   │ │  App B   │            │  App A   │ │  App B   │
├─────────┤ ├─────────┤            ├─────────┤ ├─────────┤
│ Bins/Libs│ │ Bins/Libs│            │ Bins/Libs│ │ Bins/Libs│
├─────────┤ ├─────────┤            └────┬─────┘ └────┬─────┘
│ Guest OS │ │ Guest OS │                 │            │
├─────────┤ ├─────────┤            ┌────┴────────────┴─────┐
└────┬─────┘ └────┬─────┘            │   Container Runtime    │
┌────┴────────────┴─────┐            │      (Docker)          │
│     Hypervisor         │            ├────────────────────────┤
├────────────────────────┤            │      Host OS           │
│      Host OS           │            ├────────────────────────┤
├────────────────────────┤            │     Hardware           │
│     Hardware           │            └────────────────────────┘
└────────────────────────┘

VMs: Heavy (GB), slow start (minutes), full OS isolation
Containers: Light (MB), fast start (seconds), process isolation
```

### MERN Analogy:
- **VM** = Renting an entire apartment for each app (full kitchen, bathroom, bedroom)
- **Container** = Co-working space — shared building, but your own desk and locker

---

## 5.2 Docker Architecture

```
┌──────────────────────────────────────────┐
│              Docker Client               │
│         (docker CLI commands)            │
└─────────────────┬────────────────────────┘
                  │ REST API
┌─────────────────▼────────────────────────┐
│             Docker Daemon                │
│            (dockerd)                     │
│  ┌──────────┐ ┌──────────┐ ┌─────────┐  │
│  │ Images   │ │Containers│ │Networks  │  │
│  └──────────┘ └──────────┘ └─────────┘  │
│  ┌──────────┐                            │
│  │ Volumes  │                            │
│  └──────────┘                            │
└──────────────────────────────────────────┘
                  │
┌─────────────────▼────────────────────────┐
│          Docker Registry                 │
│    (Docker Hub, ECR, GCR, etc.)          │
└──────────────────────────────────────────┘
```

Key concepts:
- **Image**: A blueprint/template (like a `package.json` + all `node_modules` + your code, frozen)
- **Container**: A running instance of an image (like `node server.js` running)
- **Registry**: Where images are stored (like npm for Docker images)

---

## 5.3 Essential Docker Commands

### Images
```bash
# Pull an image
docker pull node:20-alpine
docker pull mongo:7
docker pull nginx:latest

# List images
docker images

# Remove image
docker rmi node:20-alpine

# Build image from Dockerfile
docker build -t myapp:v1 .
docker build -t myapp:v1 -f Dockerfile.prod .

# Tag image
docker tag myapp:v1 myregistry/myapp:v1

# Push to registry
docker push myregistry/myapp:v1
```

### Containers
```bash
# Run a container
docker run nginx                           # Run in foreground
docker run -d nginx                        # Run in background (detached)
docker run -d -p 8080:80 nginx             # Map port 8080→80
docker run -d --name my-nginx nginx        # Give it a name
docker run -it node:20-alpine sh           # Interactive shell

# List containers
docker ps                                  # Running containers
docker ps -a                               # All containers (including stopped)

# Container lifecycle
docker stop my-nginx                       # Graceful stop
docker start my-nginx                      # Start stopped container
docker restart my-nginx                    # Restart
docker rm my-nginx                         # Remove (must be stopped)
docker rm -f my-nginx                      # Force remove

# Inspect and debug
docker logs my-nginx                       # View logs
docker logs -f my-nginx                    # Follow logs (like tail -f)
docker exec -it my-nginx bash              # Shell into running container
docker inspect my-nginx                    # Detailed info (JSON)
docker stats                               # Resource usage

# Cleanup
docker system prune                        # Remove unused data
docker system prune -a                     # Remove ALL unused data
```

---

## 5.4 Dockerfiles

### Basic Dockerfile for a Node.js/Express App
```dockerfile
# Use official Node.js image as base
FROM node:20-alpine

# Set working directory inside container
WORKDIR /app

# Copy package files first (for better caching)
COPY package*.json ./

# Install dependencies
RUN npm ci --only=production

# Copy application code
COPY . .

# Expose port (documentation only)
EXPOSE 5000

# Command to run when container starts
CMD ["node", "server.js"]
```

### Multi-Stage Build (Production Optimized)
```dockerfile
# Stage 1: Build
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 2: Production
FROM node:20-alpine AS production
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY --from=builder /app/dist ./dist
EXPOSE 5000
USER node
CMD ["node", "dist/server.js"]
```

### React App Dockerfile (Multi-Stage)
```dockerfile
# Stage 1: Build React app
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 2: Serve with Nginx
FROM nginx:alpine
COPY --from=builder /app/build /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

### Dockerfile Instructions Reference
| Instruction | Purpose |
|-------------|---------|
| `FROM` | Base image |
| `WORKDIR` | Set working directory |
| `COPY` | Copy files from host to image |
| `ADD` | Like COPY but can extract archives and fetch URLs |
| `RUN` | Execute command during build |
| `CMD` | Default command when container starts |
| `ENTRYPOINT` | Fixed command (CMD becomes arguments) |
| `EXPOSE` | Document which port the app uses |
| `ENV` | Set environment variable |
| `ARG` | Build-time variable |
| `VOLUME` | Create mount point |
| `USER` | Set the user to run as |
| `.dockerignore` | Files to exclude from build context |

### .dockerignore
```
node_modules
npm-debug.log
.git
.gitignore
.env
Dockerfile
docker-compose.yml
README.md
.vscode
coverage
.nyc_output
```

---

## 5.5 Docker Volumes (Persistent Data)

```bash
# Named volume (Docker manages location)
docker volume create my-data
docker run -d -v my-data:/data/db mongo:7

# Bind mount (you specify the path)
docker run -d -v $(pwd)/data:/data/db mongo:7

# Read-only mount
docker run -d -v $(pwd)/config:/etc/nginx/conf.d:ro nginx

# List and manage volumes
docker volume ls
docker volume inspect my-data
docker volume rm my-data
docker volume prune              # Remove unused volumes
```

### Volume Types
```
Named Volumes:     docker run -v mydata:/app/data
                   → Docker manages storage location
                   → Persists after container removal
                   → Best for: databases, persistent data

Bind Mounts:       docker run -v /host/path:/container/path
                   → You control the location
                   → Good for: development (live code reload)

tmpfs Mounts:      docker run --tmpfs /app/temp
                   → Stored in memory only
                   → Good for: sensitive data, temp files
```

---

## 5.6 Docker Networking

```bash
# List networks
docker network ls

# Create a custom network
docker network create my-network

# Run containers on the same network
docker run -d --name api --network my-network myapp-api
docker run -d --name db --network my-network mongo:7

# Now 'api' container can reach 'db' container by name:
# mongodb://db:27017/mydb
```

### Network Types
```
bridge (default)   — Containers can communicate via IP
                     Custom bridge: containers communicate by NAME
host               — Container uses host's network directly
none               — No networking
overlay            — Multi-host networking (Docker Swarm)
```

### MERN Analogy:
Docker networks are like connecting your Express API to MongoDB. Instead of `localhost:27017`, in Docker you use the container name: `mongodb://mongo:27017`.

---

## 5.7 Docker Compose

Docker Compose lets you define multi-container applications in one file.

### Full MERN Stack docker-compose.yml
```yaml
version: '3.8'

services:
  # MongoDB Database
  mongo:
    image: mongo:7
    container_name: mern-mongo
    restart: unless-stopped
    ports:
      - "27017:27017"
    volumes:
      - mongo-data:/data/db
    environment:
      MONGO_INITDB_ROOT_USERNAME: admin
      MONGO_INITDB_ROOT_PASSWORD: secret123
    networks:
      - mern-network

  # Express API (Backend)
  api:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: mern-api
    restart: unless-stopped
    ports:
      - "5000:5000"
    environment:
      NODE_ENV: production
      MONGO_URI: mongodb://admin:secret123@mongo:27017/mydb?authSource=admin
      JWT_SECRET: my-jwt-secret
    depends_on:
      - mongo
    networks:
      - mern-network

  # React Frontend
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: mern-frontend
    restart: unless-stopped
    ports:
      - "80:80"
    depends_on:
      - api
    networks:
      - mern-network

  # Mongo Express (Database UI — optional)
  mongo-express:
    image: mongo-express
    container_name: mern-mongo-express
    restart: unless-stopped
    ports:
      - "8081:8081"
    environment:
      ME_CONFIG_MONGODB_ADMINUSERNAME: admin
      ME_CONFIG_MONGODB_ADMINPASSWORD: secret123
      ME_CONFIG_MONGODB_URL: mongodb://admin:secret123@mongo:27017/
    depends_on:
      - mongo
    networks:
      - mern-network

volumes:
  mongo-data:

networks:
  mern-network:
    driver: bridge
```

### Docker Compose Commands
```bash
# Start all services
docker compose up                  # Foreground
docker compose up -d               # Detached (background)

# Build and start
docker compose up --build

# Stop
docker compose down                # Stop and remove containers
docker compose down -v             # Also remove volumes

# View logs
docker compose logs                # All services
docker compose logs api            # Specific service
docker compose logs -f api         # Follow logs

# Scale services
docker compose up -d --scale api=3

# Execute command in service
docker compose exec api sh

# Status
docker compose ps
```

---

## 5.8 Docker Best Practices

### 1. Use Small Base Images
```dockerfile
# Bad — 900MB+
FROM node:20

# Good — ~120MB
FROM node:20-alpine

# Even better for production
FROM node:20-alpine AS builder
# ... build ...
FROM node:20-alpine
# ... copy only what's needed
```

### 2. Layer Caching
```dockerfile
# Bad — reinstalls deps on ANY code change
COPY . .
RUN npm install

# Good — only reinstalls when package.json changes
COPY package*.json ./
RUN npm ci
COPY . .
```

### 3. Don't Run as Root
```dockerfile
# Create non-root user
RUN addgroup -S appgroup && adduser -S appuser -G appgroup
USER appuser
```

### 4. Use .dockerignore
Always exclude `node_modules`, `.git`, `.env`, etc.

### 5. One Process Per Container
```
# Bad
One container running: Node + MongoDB + Nginx

# Good
Container 1: Node.js API
Container 2: MongoDB
Container 3: Nginx
```

### 6. Health Checks
```dockerfile
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD curl -f http://localhost:5000/health || exit 1
```

### 7. Use Specific Tags
```dockerfile
# Bad — could change unexpectedly
FROM node:latest

# Good — predictable
FROM node:20.11-alpine
```

---

## 5.9 Docker Registry

### Docker Hub
```bash
# Login
docker login

# Tag for Docker Hub
docker tag myapp:v1 username/myapp:v1

# Push
docker push username/myapp:v1

# Pull
docker pull username/myapp:v1
```

### Private Registry (AWS ECR Preview)
```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin 123456789.dkr.ecr.us-east-1.amazonaws.com

# Tag and push
docker tag myapp:v1 123456789.dkr.ecr.us-east-1.amazonaws.com/myapp:v1
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/myapp:v1
```

---

## Hands-On Labs

### Lab 1: Dockerize Your Express API
1. Create a simple Express API with 2-3 endpoints
2. Write a Dockerfile (use multi-stage build)
3. Build and run the container
4. Verify the API works via `curl`

### Lab 2: Full MERN Stack with Docker Compose
1. Create a React frontend + Express backend + MongoDB
2. Write Dockerfiles for frontend and backend
3. Create a `docker-compose.yml` connecting all three
4. Run `docker compose up` and verify everything works

### Lab 3: Docker Volumes and Data Persistence
1. Run MongoDB with a named volume
2. Insert some data
3. Stop and remove the container
4. Start a new MongoDB container with the same volume
5. Verify your data is still there

### Lab 4: Image Optimization
1. Build your app image — note the size
2. Switch to Alpine base — compare size
3. Add multi-stage build — compare size
4. Add `.dockerignore` — compare build time
5. Goal: reduce image size by 70%+

---

## Quiz

1. What's the difference between a Docker image and a container?
2. Why do we `COPY package*.json` before `COPY . .` in a Dockerfile?
3. What does `docker compose down -v` do?
4. How do containers on the same Docker network communicate?
5. Why should you not run containers as root?

---

**Previous: [04 — Git Advanced ←](../04-Git-Advanced/README.md) | Next: [06 — Kubernetes →](../06-Kubernetes/README.md)**
