# Chapter 6: Middleware & Exception Filters

## NestJS Request Lifecycle

Before diving in, understand the full request pipeline:

```
Request
  → Middleware
    → Guards
      → Interceptors (before)
        → Pipes
          → Route Handler
        → Interceptors (after)
      → Exception Filters (if error)
  → Response
```

This chapter covers the first and last steps: **Middleware** and **Exception Filters**.

---

## Middleware

Middleware in NestJS works exactly like Express middleware — it has access to `req`, `res`, and `next()`. This is the most familiar concept for you.

### Class-Based Middleware

```typescript
import { Injectable, NestMiddleware } from '@nestjs/common';
import { Request, Response, NextFunction } from 'express';

@Injectable()
export class LoggerMiddleware implements NestMiddleware {
  use(req: Request, res: Response, next: NextFunction) {
    const start = Date.now();

    // Log after response is sent
    res.on('finish', () => {
      const duration = Date.now() - start;
      console.log(
        `${req.method} ${req.originalUrl} ${res.statusCode} - ${duration}ms`,
      );
    });

    next();
  }
}
```

### Functional Middleware

For simple cases (no DI needed):

```typescript
export function corsMiddleware(req: Request, res: Response, next: NextFunction) {
  res.header('Access-Control-Allow-Origin', '*');
  next();
}
```

### Registering Middleware

Middleware is registered in the **module**, not the controller:

```typescript
import { Module, NestModule, MiddlewareConsumer, RequestMethod } from '@nestjs/common';

@Module({
  controllers: [TasksController],
  providers: [TasksService],
})
export class TasksModule implements NestModule {
  configure(consumer: MiddlewareConsumer) {
    // Apply to all /tasks routes
    consumer
      .apply(LoggerMiddleware)
      .forRoutes('tasks');

    // Apply to specific methods
    consumer
      .apply(AuthMiddleware)
      .forRoutes(
        { path: 'tasks', method: RequestMethod.POST },
        { path: 'tasks', method: RequestMethod.PATCH },
        { path: 'tasks', method: RequestMethod.DELETE },
      );

    // Apply to a controller class
    consumer
      .apply(LoggerMiddleware)
      .forRoutes(TasksController);

    // Exclude specific routes
    consumer
      .apply(AuthMiddleware)
      .exclude(
        { path: 'tasks', method: RequestMethod.GET },
        { path: 'health', method: RequestMethod.GET },
      )
      .forRoutes('*');

    // Chain multiple middleware
    consumer
      .apply(CorsMiddleware, LoggerMiddleware, AuthMiddleware)
      .forRoutes('*');
  }
}
```

### Global Middleware

```typescript
// main.ts — Express-style global middleware
async function bootstrap() {
  const app = await NestFactory.create(AppModule);

  // Use any Express middleware
  app.use(helmet());
  app.use(compression());
  app.use(morgan('dev'));

  // Custom global middleware
  app.use((req, res, next) => {
    req['requestTime'] = Date.now();
    next();
  });

  await app.listen(3000);
}
```

### Middleware with Dependency Injection

Class-based middleware can inject services:

```typescript
@Injectable()
export class AuthMiddleware implements NestMiddleware {
  constructor(private readonly authService: AuthService) {}

  async use(req: Request, res: Response, next: NextFunction) {
    const token = req.headers.authorization?.replace('Bearer ', '');

    if (token) {
      try {
        const user = await this.authService.validateToken(token);
        req['user'] = user;
      } catch (err) {
        // Token invalid — don't block, just don't set user
      }
    }

    next();
  }
}
```

---

## Practical Middleware Examples

### Request ID Middleware

```typescript
import { v4 as uuid } from 'uuid';

@Injectable()
export class RequestIdMiddleware implements NestMiddleware {
  use(req: Request, res: Response, next: NextFunction) {
    const requestId = req.headers['x-request-id'] as string || uuid();
    req['requestId'] = requestId;
    res.setHeader('X-Request-Id', requestId);
    next();
  }
}
```

### Rate Limiting Middleware (Basic)

```typescript
@Injectable()
export class RateLimitMiddleware implements NestMiddleware {
  private requests = new Map<string, { count: number; resetAt: number }>();

  use(req: Request, res: Response, next: NextFunction) {
    const ip = req.ip;
    const now = Date.now();
    const windowMs = 60 * 1000; // 1 minute
    const maxRequests = 100;

    const record = this.requests.get(ip);

    if (!record || now > record.resetAt) {
      this.requests.set(ip, { count: 1, resetAt: now + windowMs });
      return next();
    }

    if (record.count >= maxRequests) {
      res.status(429).json({ message: 'Too many requests' });
      return;
    }

    record.count++;
    next();
  }
}
```

---

## Exception Filters

Exception filters handle errors thrown anywhere in the request pipeline. They're the NestJS equivalent of Express error middleware:

```javascript
// Express error handler
app.use((err, req, res, next) => {
  res.status(err.status || 500).json({ message: err.message });
});
```

### Built-in HTTP Exceptions

NestJS provides exception classes that automatically set status codes:

```typescript
import {
  BadRequestException,        // 400
  UnauthorizedException,       // 401
  ForbiddenException,          // 403
  NotFoundException,           // 404
  MethodNotAllowedException,   // 405
  NotAcceptableException,      // 406
  RequestTimeoutException,     // 408
  ConflictException,           // 409
  GoneException,               // 410
  PayloadTooLargeException,    // 413
  UnsupportedMediaTypeException, // 415
  UnprocessableEntityException,  // 422
  InternalServerErrorException,  // 500
  NotImplementedException,     // 501
  BadGatewayException,         // 502
  ServiceUnavailableException, // 503
  HttpException,               // Custom status
} from '@nestjs/common';

// Usage in service/controller
@Injectable()
export class TasksService {
  findOne(id: number) {
    const task = this.tasks.find(t => t.id === id);
    if (!task) {
      throw new NotFoundException(`Task #${id} not found`);
    }
    return task;
  }

  create(dto: CreateTaskDto) {
    const exists = this.tasks.find(t => t.title === dto.title);
    if (exists) {
      throw new ConflictException(`Task "${dto.title}" already exists`);
    }
    // ...
  }
}

// Custom status code
throw new HttpException('Custom message', HttpStatus.I_AM_A_TEAPOT); // 418

// Custom response body
throw new HttpException(
  {
    status: HttpStatus.FORBIDDEN,
    error: 'Access denied',
    details: 'You need admin privileges',
  },
  HttpStatus.FORBIDDEN,
);
```

### Default Error Response Format

```json
{
  "statusCode": 404,
  "message": "Task #99 not found",
  "error": "Not Found"
}
```

---

## Custom Exception Filters

### Catch All HTTP Exceptions

```typescript
import {
  ExceptionFilter, Catch, ArgumentsHost, HttpException,
} from '@nestjs/common';
import { Request, Response } from 'express';

@Catch(HttpException)
export class HttpExceptionFilter implements ExceptionFilter {
  catch(exception: HttpException, host: ArgumentsHost) {
    const ctx = host.switchToHttp();
    const response = ctx.getResponse<Response>();
    const request = ctx.getRequest<Request>();
    const status = exception.getStatus();
    const exceptionResponse = exception.getResponse();

    response.status(status).json({
      statusCode: status,
      timestamp: new Date().toISOString(),
      path: request.url,
      method: request.method,
      message: typeof exceptionResponse === 'string'
        ? exceptionResponse
        : (exceptionResponse as any).message,
    });
  }
}
```

### Catch Everything (Including Non-HTTP Errors)

```typescript
@Catch()  // No argument = catches everything
export class AllExceptionsFilter implements ExceptionFilter {
  constructor(private readonly httpAdapterHost: HttpAdapterHost) {}

  catch(exception: unknown, host: ArgumentsHost) {
    const { httpAdapter } = this.httpAdapterHost;
    const ctx = host.switchToHttp();

    let status = HttpStatus.INTERNAL_SERVER_ERROR;
    let message = 'Internal server error';

    if (exception instanceof HttpException) {
      status = exception.getStatus();
      const response = exception.getResponse();
      message = typeof response === 'string' ? response : (response as any).message;
    } else if (exception instanceof Error) {
      message = exception.message;
      // Log the full error for debugging (don't expose stack to client)
      console.error('Unhandled exception:', exception.stack);
    }

    const responseBody = {
      statusCode: status,
      timestamp: new Date().toISOString(),
      path: httpAdapter.getRequestUrl(ctx.getRequest()),
      message,
    };

    httpAdapter.reply(ctx.getResponse(), responseBody, status);
  }
}
```

### Catch Specific Error Types

```typescript
// Catch TypeORM database errors
@Catch(QueryFailedError)
export class DatabaseExceptionFilter implements ExceptionFilter {
  catch(exception: QueryFailedError, host: ArgumentsHost) {
    const ctx = host.switchToHttp();
    const response = ctx.getResponse<Response>();

    // Handle unique constraint violation
    if (exception.message.includes('duplicate key')) {
      response.status(409).json({
        statusCode: 409,
        message: 'Resource already exists',
      });
      return;
    }

    response.status(500).json({
      statusCode: 500,
      message: 'Database error',
    });
  }
}
```

---

## Binding Exception Filters

```typescript
// 1. Method level
@Post()
@UseFilters(HttpExceptionFilter)
create(@Body() dto: CreateTaskDto) {}

// 2. Controller level
@Controller('tasks')
@UseFilters(HttpExceptionFilter)
export class TasksController {}

// 3. Global level (main.ts)
app.useGlobalFilters(new AllExceptionsFilter());

// 4. Global via module (allows DI — recommended)
@Module({
  providers: [
    {
      provide: APP_FILTER,
      useClass: AllExceptionsFilter,
    },
  ],
})
export class AppModule {}
```

---

## Custom Exception Classes

```typescript
// Business logic exceptions
export class TaskAlreadyCompletedException extends ConflictException {
  constructor(taskId: number) {
    super(`Task #${taskId} is already completed and cannot be modified`);
  }
}

export class TaskAssignmentException extends BadRequestException {
  constructor(taskId: number, reason: string) {
    super({
      message: `Cannot assign task #${taskId}`,
      reason,
      errorCode: 'TASK_ASSIGNMENT_ERROR',
    });
  }
}

export class InsufficientPermissionsException extends ForbiddenException {
  constructor(action: string, resource: string) {
    super(`You don't have permission to ${action} this ${resource}`);
  }
}

// Usage
@Injectable()
export class TasksService {
  completeTask(id: number) {
    const task = this.findOne(id);
    if (task.status === 'DONE') {
      throw new TaskAlreadyCompletedException(id);
    }
    task.status = 'DONE';
    return task;
  }
}
```

---

## Production Exception Filter

```typescript
@Catch()
export class ProductionExceptionFilter implements ExceptionFilter {
  private readonly logger = new Logger('ExceptionFilter');

  catch(exception: unknown, host: ArgumentsHost) {
    const ctx = host.switchToHttp();
    const request = ctx.getRequest<Request>();
    const response = ctx.getResponse<Response>();

    let status: number;
    let message: string | string[];
    let error: string;

    if (exception instanceof HttpException) {
      status = exception.getStatus();
      const res = exception.getResponse() as any;
      message = res.message || exception.message;
      error = res.error || 'Error';
    } else {
      status = HttpStatus.INTERNAL_SERVER_ERROR;
      message = 'An unexpected error occurred';
      error = 'Internal Server Error';

      // Log full error details (never expose to client)
      this.logger.error(
        `Unhandled exception: ${(exception as Error).message}`,
        (exception as Error).stack,
      );
    }

    response.status(status).json({
      statusCode: status,
      error,
      message,
      timestamp: new Date().toISOString(),
      path: request.url,
      // Only include stack in development
      ...(process.env.NODE_ENV === 'development' && exception instanceof Error
        ? { stack: exception.stack }
        : {}),
    });
  }
}
```

---

## Middleware vs Guards vs Interceptors — When to Use What

| Feature | Middleware | Guard | Interceptor |
|---------|-----------|-------|-------------|
| Access to `ExecutionContext` | No | Yes | Yes |
| Can access route handler metadata | No | Yes | Yes |
| Can transform response | No | No | Yes |
| Has DI support (class-based) | Yes | Yes | Yes |
| Runs before route matching | Yes | No | No |
| **Use for** | Logging, CORS, body parsing | Auth/authz checks | Response transform, caching, timing |

**Rule of thumb:** If you'd use it as Express middleware, it's probably still middleware in NestJS. If it needs to know *which* handler is being called or needs to modify the response, use guards/interceptors.

---

## Exercise

1. Create a `LoggerMiddleware` that logs method, URL, status code, and response time
2. Create a `RequestIdMiddleware` that adds a UUID to every request/response
3. Apply middleware to specific routes using `MiddlewareConsumer`
4. Create a custom `HttpExceptionFilter` that formats all errors consistently
5. Create custom exception classes: `ResourceNotFoundException`, `DuplicateResourceException`
6. Create a catch-all filter that logs unexpected errors and returns safe messages in production
