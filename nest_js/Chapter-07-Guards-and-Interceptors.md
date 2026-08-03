# Chapter 7: Guards & Interceptors

## Guards

Guards determine whether a request should be handled by the route handler. They run **after** middleware but **before** interceptors and pipes.

Primary use case: **authorization** — Is this user allowed to access this resource?

### Basic Guard

```typescript
import { Injectable, CanActivate, ExecutionContext } from '@nestjs/common';

@Injectable()
export class AuthGuard implements CanActivate {
  canActivate(context: ExecutionContext): boolean {
    const request = context.switchToHttp().getRequest();
    const token = request.headers.authorization;

    if (!token) {
      return false; // NestJS throws ForbiddenException automatically
    }

    // Validate token, attach user to request
    try {
      const user = this.validateToken(token);
      request.user = user;
      return true;
    } catch {
      return false;
    }
  }

  private validateToken(token: string) {
    // JWT verification logic
    return { id: 1, email: 'user@example.com' };
  }
}
```

### Async Guard

```typescript
@Injectable()
export class AuthGuard implements CanActivate {
  constructor(private readonly authService: AuthService) {}

  async canActivate(context: ExecutionContext): Promise<boolean> {
    const request = context.switchToHttp().getRequest();
    const token = request.headers.authorization?.replace('Bearer ', '');

    if (!token) {
      throw new UnauthorizedException('No token provided');
    }

    try {
      const user = await this.authService.validateToken(token);
      request.user = user;
      return true;
    } catch {
      throw new UnauthorizedException('Invalid token');
    }
  }
}
```

---

## ExecutionContext

`ExecutionContext` extends `ArgumentsHost` and gives you metadata about the current route:

```typescript
@Injectable()
export class DebugGuard implements CanActivate {
  canActivate(context: ExecutionContext): boolean {
    // Get the controller class
    const controller = context.getClass();
    console.log('Controller:', controller.name); // 'TasksController'

    // Get the handler method
    const handler = context.getHandler();
    console.log('Handler:', handler.name); // 'create'

    // Get HTTP-specific objects
    const request = context.switchToHttp().getRequest();
    const response = context.switchToHttp().getResponse();

    // Get handler metadata (set with @SetMetadata)
    // Used with Reflector — see below

    return true;
  }
}
```

---

## Role-Based Access Control (RBAC)

### Step 1: Create a Custom Decorator

```typescript
// decorators/roles.decorator.ts
import { SetMetadata } from '@nestjs/common';

export const ROLES_KEY = 'roles';
export const Roles = (...roles: string[]) => SetMetadata(ROLES_KEY, roles);
```

### Step 2: Create the Guard

```typescript
// guards/roles.guard.ts
import { Injectable, CanActivate, ExecutionContext } from '@nestjs/common';
import { Reflector } from '@nestjs/core';
import { ROLES_KEY } from '../decorators/roles.decorator';

@Injectable()
export class RolesGuard implements CanActivate {
  constructor(private reflector: Reflector) {}

  canActivate(context: ExecutionContext): boolean {
    // Get required roles from the handler's metadata
    const requiredRoles = this.reflector.getAllAndOverride<string[]>(ROLES_KEY, [
      context.getHandler(),
      context.getClass(),
    ]);

    // No roles required = public route
    if (!requiredRoles) {
      return true;
    }

    const { user } = context.switchToHttp().getRequest();

    if (!user) {
      throw new UnauthorizedException();
    }

    return requiredRoles.some(role => user.roles?.includes(role));
  }
}
```

### Step 3: Use It

```typescript
@Controller('tasks')
@UseGuards(AuthGuard, RolesGuard) // AuthGuard first (sets user), then RolesGuard
export class TasksController {

  @Get()
  @Roles('user', 'admin') // Both can read
  findAll() {
    return this.tasksService.findAll();
  }

  @Delete(':id')
  @Roles('admin') // Only admin can delete
  remove(@Param('id') id: string) {
    return this.tasksService.remove(id);
  }
}
```

---

## Public Routes Decorator

Mark routes that don't need authentication:

```typescript
// decorators/public.decorator.ts
import { SetMetadata } from '@nestjs/common';

export const IS_PUBLIC_KEY = 'isPublic';
export const Public = () => SetMetadata(IS_PUBLIC_KEY, true);

// guards/auth.guard.ts
@Injectable()
export class AuthGuard implements CanActivate {
  constructor(private reflector: Reflector) {}

  canActivate(context: ExecutionContext): boolean {
    const isPublic = this.reflector.getAllAndOverride<boolean>(IS_PUBLIC_KEY, [
      context.getHandler(),
      context.getClass(),
    ]);

    if (isPublic) return true;

    // ... normal auth logic
  }
}

// Usage
@Controller('tasks')
@UseGuards(AuthGuard)
export class TasksController {
  @Get()
  @Public() // Skip auth for this route
  findAll() {}

  @Post()
  // Auth required (no @Public())
  create() {}
}
```

---

## Guard Binding Levels

```typescript
// 1. Method level
@Get()
@UseGuards(AuthGuard)
findAll() {}

// 2. Controller level
@Controller('tasks')
@UseGuards(AuthGuard)
export class TasksController {}

// 3. Global level
app.useGlobalGuards(new RolesGuard());

// 4. Global via module (with DI — recommended)
@Module({
  providers: [
    {
      provide: APP_GUARD,
      useClass: AuthGuard,
    },
    {
      provide: APP_GUARD,
      useClass: RolesGuard,
    },
  ],
})
export class AppModule {}
```

---

## Interceptors

Interceptors wrap the route handler execution. They can:
- Execute logic **before** the handler
- Execute logic **after** the handler
- **Transform** the result
- **Handle** errors
- **Override** the handler entirely (e.g., caching)

They use RxJS `Observable`s, which gives you powerful operators.

### Basic Interceptor — Logging

```typescript
import {
  Injectable, NestInterceptor, ExecutionContext, CallHandler,
} from '@nestjs/common';
import { Observable, tap } from 'rxjs';

@Injectable()
export class LoggingInterceptor implements NestInterceptor {
  intercept(context: ExecutionContext, next: CallHandler): Observable<any> {
    const request = context.switchToHttp().getRequest();
    const method = request.method;
    const url = request.url;
    const now = Date.now();

    console.log(`→ ${method} ${url}`);

    return next.handle().pipe(
      tap(() => {
        console.log(`← ${method} ${url} - ${Date.now() - now}ms`);
      }),
    );
  }
}
```

### Response Transformation

Wrap all responses in a consistent format:

```typescript
// interceptors/transform.interceptor.ts
import { map } from 'rxjs';

export interface ApiResponse<T> {
  data: T;
  statusCode: number;
  timestamp: string;
}

@Injectable()
export class TransformInterceptor<T> implements NestInterceptor<T, ApiResponse<T>> {
  intercept(context: ExecutionContext, next: CallHandler): Observable<ApiResponse<T>> {
    return next.handle().pipe(
      map(data => ({
        data,
        statusCode: context.switchToHttp().getResponse().statusCode,
        timestamp: new Date().toISOString(),
      })),
    );
  }
}

// Response goes from:
// { id: 1, title: 'Task' }
// To:
// { data: { id: 1, title: 'Task' }, statusCode: 200, timestamp: '2024-...' }
```

### Timeout Interceptor

```typescript
import { timeout, catchError } from 'rxjs';
import { TimeoutError, throwError } from 'rxjs';

@Injectable()
export class TimeoutInterceptor implements NestInterceptor {
  intercept(context: ExecutionContext, next: CallHandler): Observable<any> {
    return next.handle().pipe(
      timeout(5000), // 5 seconds
      catchError(err => {
        if (err instanceof TimeoutError) {
          throw new RequestTimeoutException('Request timed out');
        }
        return throwError(() => err);
      }),
    );
  }
}
```

### Cache Interceptor

```typescript
@Injectable()
export class CacheInterceptor implements NestInterceptor {
  private cache = new Map<string, { data: any; expiry: number }>();

  intercept(context: ExecutionContext, next: CallHandler): Observable<any> {
    const request = context.switchToHttp().getRequest();

    // Only cache GET requests
    if (request.method !== 'GET') {
      return next.handle();
    }

    const key = request.url;
    const cached = this.cache.get(key);

    if (cached && cached.expiry > Date.now()) {
      return of(cached.data); // Return cached data
    }

    return next.handle().pipe(
      tap(data => {
        this.cache.set(key, {
          data,
          expiry: Date.now() + 60000, // 1 minute TTL
        });
      }),
    );
  }
}
```

### Error Mapping Interceptor

```typescript
@Injectable()
export class ErrorMappingInterceptor implements NestInterceptor {
  intercept(context: ExecutionContext, next: CallHandler): Observable<any> {
    return next.handle().pipe(
      catchError(err => {
        // Map database errors to HTTP errors
        if (err.code === '23505') { // Postgres unique violation
          throw new ConflictException('Resource already exists');
        }
        if (err.code === '23503') { // Foreign key violation
          throw new BadRequestException('Referenced resource not found');
        }
        throw err; // Re-throw other errors
      }),
    );
  }
}
```

### Exclude Null Fields Interceptor

```typescript
@Injectable()
export class ExcludeNullInterceptor implements NestInterceptor {
  intercept(context: ExecutionContext, next: CallHandler): Observable<any> {
    return next.handle().pipe(
      map(data => this.removeNulls(data)),
    );
  }

  private removeNulls(obj: any): any {
    if (Array.isArray(obj)) {
      return obj.map(item => this.removeNulls(item));
    }
    if (obj !== null && typeof obj === 'object') {
      return Object.fromEntries(
        Object.entries(obj)
          .filter(([_, value]) => value !== null)
          .map(([key, value]) => [key, this.removeNulls(value)]),
      );
    }
    return obj;
  }
}
```

---

## Interceptor Binding Levels

Same as guards:

```typescript
// 1. Method level
@Get()
@UseInterceptors(LoggingInterceptor)
findAll() {}

// 2. Controller level
@Controller('tasks')
@UseInterceptors(LoggingInterceptor)
export class TasksController {}

// 3. Global (main.ts)
app.useGlobalInterceptors(new LoggingInterceptor());

// 4. Global via module (with DI)
@Module({
  providers: [
    {
      provide: APP_INTERCEPTOR,
      useClass: LoggingInterceptor,
    },
    {
      provide: APP_INTERCEPTOR,
      useClass: TransformInterceptor,
    },
  ],
})
export class AppModule {}
```

---

## Custom Decorators (Combining Guards + Metadata)

Create a single decorator that combines multiple concerns:

```typescript
// decorators/auth.decorator.ts
import { applyDecorators, UseGuards, SetMetadata } from '@nestjs/common';

export function Auth(...roles: string[]) {
  return applyDecorators(
    SetMetadata('roles', roles),
    UseGuards(AuthGuard, RolesGuard),
  );
}

// Usage — clean and concise
@Controller('tasks')
export class TasksController {
  @Get()
  @Auth('user', 'admin')
  findAll() {}

  @Delete(':id')
  @Auth('admin')
  remove() {}
}
```

### Current User Decorator

Extract the authenticated user from the request:

```typescript
// decorators/current-user.decorator.ts
import { createParamDecorator, ExecutionContext } from '@nestjs/common';

export const CurrentUser = createParamDecorator(
  (data: string | undefined, ctx: ExecutionContext) => {
    const request = ctx.switchToHttp().getRequest();
    const user = request.user;

    // If a specific property is requested
    return data ? user?.[data] : user;
  },
);

// Usage
@Get('profile')
getProfile(@CurrentUser() user: User) {
  return user;
}

@Get('my-email')
getEmail(@CurrentUser('email') email: string) {
  return { email };
}
```

---

## Putting It All Together

```typescript
// A fully decorated controller
@Controller('tasks')
@UseGuards(AuthGuard, RolesGuard)
@UseInterceptors(LoggingInterceptor, TransformInterceptor)
export class TasksController {
  constructor(private readonly tasksService: TasksService) {}

  @Get()
  @Roles('user', 'admin')
  @UseInterceptors(CacheInterceptor) // Cache only GET
  findAll(@CurrentUser('id') userId: number) {
    return this.tasksService.findAll(userId);
  }

  @Post()
  @Roles('user', 'admin')
  create(
    @Body() dto: CreateTaskDto,
    @CurrentUser() user: User,
  ) {
    return this.tasksService.create(dto, user);
  }

  @Delete(':id')
  @Roles('admin')
  @HttpCode(204)
  remove(@Param('id', ParseIntPipe) id: number) {
    return this.tasksService.remove(id);
  }
}
```

---

## Exercise

1. Create an `AuthGuard` that validates a JWT token from the Authorization header
2. Create a `RolesGuard` with a `@Roles()` decorator for RBAC
3. Create a `@Public()` decorator to skip authentication on specific routes
4. Build a `LoggingInterceptor` that logs request method, URL, and duration
5. Build a `TransformInterceptor` that wraps all responses in `{ data, statusCode, timestamp }`
6. Build a `TimeoutInterceptor` that returns 408 after 5 seconds
7. Create a `@CurrentUser()` parameter decorator
8. Create a combined `@Auth('admin')` decorator that applies guard + metadata
