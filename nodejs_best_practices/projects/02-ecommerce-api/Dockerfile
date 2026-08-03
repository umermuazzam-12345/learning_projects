# TODO (Exercise 5): This is a basic Dockerfile.
# Improve it by:
# 1. Using multi-stage build (see guide section 11)
# 2. Adding a non-root user
# 3. Adding a HEALTHCHECK instruction
# 4. Using .dockerignore

FROM node:20-alpine
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --only=production
COPY . .
EXPOSE 5000
CMD ["node", "src/server.js"]
