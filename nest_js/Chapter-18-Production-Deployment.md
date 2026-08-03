# Chapter 18: Performance, Security & Production Deployment

## Part 1: Security

### Helmet (HTTP Security Headers)

```bash
npm i helmet
```

```typescript
// main.ts
import helmet from 'helmet';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  app.use(helmet());
  await app.listen(3000);
}
```

### CORS

```typescript
// main.ts
app.enableCors({
  origin: ['https://yourfrontend.com', 'http://localhost:3001'],
  methods: ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'],
  credentials: true,
  maxAge: 86400, // Preflight cache: 24 hours
});
```

### Rate Limiting

```bash
npm i @nestjs/throttler
```

```typescript
// app.module.ts
import { ThrottlerModule, ThrottlerGuard } from '@nestjs/throttler';

@Module({
  imports: [
    ThrottlerModule.forRoot([
      {
        name: 'short',
        ttl: 1000,    // 1 second
        limit: 3,     // 3 requests per second
      },
      {
        name: 'medium',
        ttl: 10000,   // 10 seconds
        limit: 20,    // 20 requests per 10 seconds
      },
      {
        name: 'long',
        ttl: 60000,   // 1 minute
        limit: 100,   // 100 requests per minute
      },
    ]),
  ],
  providers: [
    {
      provide: APP_GUARD,
      useClass: ThrottlerGuard, // Apply globally
    },
  ],
})
export class AppModule {}

// Override per-route
@Controller('auth')
export class AuthController {
  @Post('login')
  @Throttle({ short: { limit: 5, ttl: 60000 } }) // 5 attempts per minute for login
  login() {}

  @Get('profile')
  @SkipThrottle() // No rate limit
  getProfile() {}
}
```

### CSRF Protection

```bash
npm i csurf
```

```typescript
import * as csurf from 'csurf';

// Only for server-rendered apps (not needed for pure APIs with JWT)
app.use(csurf());
```

---

## Part 2: Performance

### Compression

```bash
npm i compression
```

```typescript
import compression from 'compression';

app.use(compression());
```

### Caching

```bash
npm i @nestjs/cache-manager cache-manager cache-manager-ioredis-yet ioredis
```

```typescript
// app.module.ts
import { CacheModule } from '@nestjs/cache-manager';
import { redisStore } from 'cache-manager-ioredis-yet';

@Module({
  imports: [
    CacheModule.registerAsync({
      isGlobal: true,
      useFactory: async () => ({
        store: await redisStore({
          host: 'localhost',
          port: 6379,
          ttl: 60000, // Default TTL: 60 seconds
        }),
      }),
    }),
  ],
})
export class AppModule {}

// Usage in service
import { CACHE_MANAGER } from '@nestjs/cache-manager';
import { Cache } from 'cache-manager';

@Injectable()
export class TasksService {
  constructor(@Inject(CACHE_MANAGER) private cacheManager: Cache) {}

  async findAll(): Promise<Task[]> {
    // Check cache first
    const cached = await this.cacheManager.get<Task[]>('all-tasks');
    if (cached) return cached;

    // Fetch from DB
    const tasks = await this.taskRepo.find();

    // Store in cache
    await this.cacheManager.set('all-tasks', tasks, 30000); // 30 seconds

    return tasks;
  }

  async create(dto: CreateTaskDto): Promise<Task> {
    const task = await this.taskRepo.save(dto);

    // Invalidate cache
    await this.cacheManager.del('all-tasks');

    return task;
  }
}

// Or use auto-caching interceptor
@Controller('tasks')
export class TasksController {
  @Get()
  @UseInterceptors(CacheInterceptor)
  @CacheTTL(30000) // 30 seconds
  @CacheKey('all-tasks')
  findAll() {
    return this.tasksService.findAll();
  }
}
```

---

## Part 3: Logging

### Built-in Logger

```typescript
import { Logger } from '@nestjs/common';

@Injectable()
export class TasksService {
  private readonly logger = new Logger(TasksService.name);

  create(dto: CreateTaskDto) {
    this.logger.log(`Creating task: ${dto.title}`);
    this.logger.debug('Debug info...');
    this.logger.warn('Warning...');
    this.logger.error('Error occurred', error.stack);
  }
}

// Configure log levels in main.ts
const app = await NestFactory.create(AppModule, {
  logger: ['error', 'warn', 'log'], // Disable 'debug' and 'verbose' in production
});
```

### Winston (Production Logger)

```bash
npm i nest-winston winston
```

```typescript
import { WinstonModule } from 'nest-winston';
import * as winston from 'winston';

@Module({
  imports: [
    WinstonModule.forRoot({
      transports: [
        // Console output
        new winston.transports.Console({
          format: winston.format.combine(
            winston.format.timestamp(),
            winston.format.colorize(),
            winston.format.printf(({ timestamp, level, message, context, ...meta }) => {
              return `${timestamp} [${context || 'App'}] ${level}: ${message} ${
                Object.keys(meta).length ? JSON.stringify(meta) : ''
              }`;
            }),
          ),
        }),
        // File output
        new winston.transports.File({
          filename: 'logs/error.log',
          level: 'error',
          format: winston.format.json(),
        }),
        new winston.transports.File({
          filename: 'logs/combined.log',
          format: winston.format.json(),
        }),
      ],
    }),
  ],
})
export class AppModule {}

// Replace NestJS logger
const app = await NestFactory.create(AppModule, {
  logger: WinstonModule.createLogger({ /* config */ }),
});
```

---

## Part 4: Health Checks

```bash
npm i @nestjs/terminus
```

```typescript
// health/health.controller.ts
import { Controller, Get } from '@nestjs/common';
import {
  HealthCheck, HealthCheckService,
  TypeOrmHealthIndicator, HttpHealthIndicator,
  DiskHealthIndicator, MemoryHealthIndicator,
} from '@nestjs/terminus';

@Controller('health')
export class HealthController {
  constructor(
    private health: HealthCheckService,
    private db: TypeOrmHealthIndicator,
    private http: HttpHealthIndicator,
    private disk: DiskHealthIndicator,
    private memory: MemoryHealthIndicator,
  ) {}

  @Get()
  @HealthCheck()
  @Public() // No auth needed
  check() {
    return this.health.check([
      // Database connection
      () => this.db.pingCheck('database'),

      // External API
      () => this.http.pingCheck('external-api', 'https://api.example.com/health'),

      // Disk space (fail if > 90% used)
      () => this.disk.checkStorage('storage', { path: '/', thresholdPercent: 0.9 }),

      // Memory (fail if > 300MB heap)
      () => this.memory.checkHeap('memory_heap', 300 * 1024 * 1024),
    ]);
  }
}

// Response:
// {
//   "status": "ok",
//   "info": {
//     "database": { "status": "up" },
//     "external-api": { "status": "up" },
//     "storage": { "status": "up" },
//     "memory_heap": { "status": "up" }
//   }
// }
```

---

## Part 5: Docker

### Dockerfile

```dockerfile
# Build stage
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Production stage
FROM node:20-alpine
WORKDIR /app

COPY package*.json ./
RUN npm ci --only=production

COPY --from=builder /app/dist ./dist

# Don't run as root
RUN addgroup -g 1001 -S nodejs && \
    adduser -S nestjs -u 1001
USER nestjs

EXPOSE 3000

CMD ["node", "dist/main"]
```

### docker-compose.yml

```yaml
version: '3.8'

services:
  app:
    build: .
    ports:
      - '3000:3000'
    environment:
      - NODE_ENV=production
      - PORT=3000
      - DB_HOST=postgres
      - DB_PORT=5432
      - DB_USERNAME=postgres
      - DB_PASSWORD=password
      - DB_NAME=taskmanager
      - REDIS_HOST=redis
      - REDIS_PORT=6379
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_started

  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
      POSTGRES_DB: taskmanager
    ports:
      - '5432:5432'
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ['CMD-SHELL', 'pg_isready -U postgres']
      interval: 5s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    ports:
      - '6379:6379'

volumes:
  postgres_data:
```

```bash
# Run everything
docker compose up -d

# Rebuild after code changes
docker compose up --build

# View logs
docker compose logs -f app
```

### .dockerignore

```
node_modules
dist
.git
.env
*.md
```

---

## Part 6: CI/CD Pipeline (GitHub Actions)

```yaml
# .github/workflows/ci.yml
name: CI/CD

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest

    services:
      postgres:
        image: postgres:16
        env:
          POSTGRES_USER: postgres
          POSTGRES_PASSWORD: postgres
          POSTGRES_DB: test_db
        ports:
          - 5432:5432
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-node@v4
        with:
          node-version: 20
          cache: npm

      - run: npm ci

      - run: npm run lint

      - run: npm run test -- --coverage

      - run: npm run test:e2e
        env:
          DB_HOST: localhost
          DB_PORT: 5432
          DB_USERNAME: postgres
          DB_PASSWORD: postgres
          DB_NAME: test_db

      - run: npm run build

  deploy:
    needs: test
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v4

      # Deploy to your platform of choice
      # Example: Docker build and push
      - name: Build and push Docker image
        run: |
          docker build -t your-app:latest .
          # Push to container registry
```

---

## Part 7: Production Checklist

### main.ts — Production-Ready

```typescript
import { NestFactory } from '@nestjs/core';
import { ValidationPipe, Logger } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { SwaggerModule, DocumentBuilder } from '@nestjs/swagger';
import helmet from 'helmet';
import compression from 'compression';
import { AppModule } from './app.module';

async function bootstrap() {
  const app = await NestFactory.create(AppModule, {
    logger: process.env.NODE_ENV === 'production'
      ? ['error', 'warn', 'log']
      : ['error', 'warn', 'log', 'debug', 'verbose'],
  });

  const configService = app.get(ConfigService);

  // Security
  app.use(helmet());
  app.enableCors({
    origin: configService.get('CORS_ORIGIN', '*'),
    credentials: true,
  });

  // Performance
  app.use(compression());

  // Validation
  app.useGlobalPipes(
    new ValidationPipe({
      whitelist: true,
      forbidNonWhitelisted: true,
      transform: true,
      transformOptions: { enableImplicitConversion: true },
    }),
  );

  // API prefix
  app.setGlobalPrefix('api');

  // Swagger (dev/staging only)
  if (configService.get('NODE_ENV') !== 'production') {
    const config = new DocumentBuilder()
      .setTitle('Task Manager API')
      .setVersion('1.0')
      .addBearerAuth()
      .build();
    const document = SwaggerModule.createDocument(app, config);
    SwaggerModule.setup('api/docs', app, document);
  }

  // Graceful shutdown
  app.enableShutdownHooks();

  const port = configService.get('PORT', 3000);
  await app.listen(port);

  Logger.log(`Application running on port ${port}`, 'Bootstrap');
}
bootstrap();
```

### Security Checklist

- [ ] Helmet enabled
- [ ] CORS configured (specific origins, not `*`)
- [ ] Rate limiting on all endpoints
- [ ] Stricter rate limiting on auth endpoints
- [ ] Input validation on all endpoints (global ValidationPipe)
- [ ] Passwords hashed with bcrypt (salt rounds >= 10)
- [ ] JWT secrets are strong (32+ characters)
- [ ] Short-lived access tokens (15 min)
- [ ] Refresh tokens hashed in database
- [ ] Sensitive fields excluded from responses (`@Exclude()`)
- [ ] No `synchronize: true` in production database config
- [ ] Environment variables validated at startup
- [ ] No secrets in code or git history
- [ ] SQL injection protected (parameterized queries via ORM)
- [ ] Swagger disabled in production

### Performance Checklist

- [ ] Compression enabled
- [ ] Caching strategy for read-heavy endpoints
- [ ] Database indexes on frequently queried columns
- [ ] Connection pooling configured
- [ ] Pagination on all list endpoints
- [ ] Background jobs for heavy operations (email, reports)

### Deployment Checklist

- [ ] Docker container with non-root user
- [ ] Health check endpoint
- [ ] Structured logging (JSON format)
- [ ] CI/CD pipeline with tests
- [ ] Database migrations (not synchronize)
- [ ] Environment-specific configs
- [ ] Graceful shutdown handling

---

## Exercise

1. Add Helmet, CORS, and compression to your app
2. Set up `@nestjs/throttler` with different limits for auth vs regular endpoints
3. Add Redis-backed caching to your most-read endpoint
4. Set up Winston logger with file and console transports
5. Create a health check endpoint with DB and memory checks
6. Write a production `Dockerfile` and `docker-compose.yml`
7. Create a GitHub Actions CI pipeline that runs lint, test, and build
8. Go through the production checklist and ensure everything is implemented
