# Chapter 3: Providers & Dependency Injection

## The Big Shift from Express

In Express, you `require`/`import` modules directly:

```javascript
// Express way
const userService = require('./services/userService');
router.get('/users', (req, res) => {
  const users = userService.getAll();
  res.json(users);
});
```

In NestJS, the framework **creates and manages** instances for you:

```typescript
// NestJS way
@Controller('users')
export class UsersController {
  // NestJS sees the type, finds the matching provider, injects it
  constructor(private readonly usersService: UsersService) {}

  @Get()
  findAll() {
    return this.usersService.findAll();
  }
}
```

You never call `new UsersService()`. NestJS does it once (singleton by default) and injects it wherever needed. This is **Inversion of Control (IoC)**.

---

## What is a Provider?

A provider is any class annotated with `@Injectable()`. It can be:
- A service (business logic)
- A repository (data access)
- A factory
- A helper/utility

```typescript
import { Injectable } from '@nestjs/common';

@Injectable()
export class TasksService {
  private tasks = [];

  findAll() {
    return this.tasks;
  }

  create(title: string) {
    const task = { id: Date.now(), title, status: 'OPEN' };
    this.tasks.push(task);
    return task;
  }

  findOne(id: number) {
    return this.tasks.find(t => t.id === id);
  }

  remove(id: number) {
    this.tasks = this.tasks.filter(t => t.id !== id);
  }
}
```

---

## Registering Providers in a Module

Providers must be registered to be injectable:

```typescript
@Module({
  controllers: [TasksController],
  providers: [TasksService],  // Register here
})
export class TasksModule {}
```

Behind the scenes, `providers: [TasksService]` is shorthand for:

```typescript
providers: [
  {
    provide: TasksService,   // The injection token
    useClass: TasksService,  // The class to instantiate
  }
]
```

---

## Constructor Injection

The primary way to inject dependencies:

```typescript
@Controller('tasks')
export class TasksController {
  constructor(
    private readonly tasksService: TasksService,
    private readonly logger: LoggerService,
  ) {}

  @Get()
  findAll() {
    this.logger.log('Finding all tasks');
    return this.tasksService.findAll();
  }
}
```

TypeScript's type metadata tells NestJS which provider to inject. The `private readonly` shorthand declares and assigns the property in one line (TypeScript feature, not NestJS-specific).

---

## Property Injection

Less common, but available:

```typescript
@Controller('tasks')
export class TasksController {
  @Inject(TasksService)
  private readonly tasksService: TasksService;
}
```

**Prefer constructor injection** — it makes dependencies explicit and easier to test.

---

## Service-to-Service Injection

Services can inject other services:

```typescript
@Injectable()
export class NotificationService {
  notify(message: string) {
    console.log(`Notification: ${message}`);
  }
}

@Injectable()
export class TasksService {
  constructor(private readonly notificationService: NotificationService) {}

  create(title: string) {
    const task = { id: Date.now(), title };
    this.notificationService.notify(`Task created: ${title}`);
    return task;
  }
}

// Both must be in the same module's providers (or imported/exported)
@Module({
  providers: [TasksService, NotificationService],
  controllers: [TasksController],
})
export class TasksModule {}
```

---

## Custom Providers

### useValue — Inject a static value or mock

```typescript
// Inject a config object
const CONFIG = {
  apiKey: 'abc123',
  maxRetries: 3,
};

@Module({
  providers: [
    {
      provide: 'APP_CONFIG',
      useValue: CONFIG,
    },
  ],
})
export class AppModule {}

// Usage — inject with @Inject() since it's not a class
@Injectable()
export class SomeService {
  constructor(@Inject('APP_CONFIG') private config: typeof CONFIG) {
    console.log(this.config.apiKey); // 'abc123'
  }
}
```

### useClass — Swap implementations

```typescript
// Interface (abstract class in NestJS since interfaces are erased at runtime)
abstract class PaymentProcessor {
  abstract charge(amount: number): Promise<boolean>;
}

// Implementations
@Injectable()
class StripePaymentProcessor extends PaymentProcessor {
  async charge(amount: number) {
    // Stripe logic
    return true;
  }
}

@Injectable()
class MockPaymentProcessor extends PaymentProcessor {
  async charge(amount: number) {
    console.log(`Mock charge: $${amount}`);
    return true;
  }
}

// Swap based on environment
@Module({
  providers: [
    {
      provide: PaymentProcessor,
      useClass: process.env.NODE_ENV === 'test'
        ? MockPaymentProcessor
        : StripePaymentProcessor,
    },
  ],
})
export class PaymentModule {}
```

### useFactory — Dynamic provider creation

```typescript
@Module({
  providers: [
    // Simple factory
    {
      provide: 'DATABASE_CONNECTION',
      useFactory: () => {
        return createConnection({
          host: 'localhost',
          port: 5432,
        });
      },
    },

    // Factory with injected dependencies
    {
      provide: 'ASYNC_CONFIG',
      useFactory: async (configService: ConfigService) => {
        const dbHost = configService.get('DB_HOST');
        return createConnection({ host: dbHost });
      },
      inject: [ConfigService],  // These get passed as factory arguments
    },
  ],
})
export class DatabaseModule {}
```

### useExisting — Alias a provider

```typescript
@Module({
  providers: [
    TasksService,
    {
      provide: 'AliasedTasksService',
      useExisting: TasksService,  // Points to the same singleton instance
    },
  ],
})
export class TasksModule {}
```

---

## Injection Tokens

For class providers, the class itself is the token. For non-class providers, use strings or Symbols:

```typescript
// String token (works but can collide)
{ provide: 'API_KEY', useValue: 'abc123' }
@Inject('API_KEY') private apiKey: string

// Symbol token (collision-proof — preferred)
export const API_KEY = Symbol('API_KEY');
{ provide: API_KEY, useValue: 'abc123' }
@Inject(API_KEY) private apiKey: string

// Or use InjectionToken (best for type safety)
// Custom token constant file:
export const DATABASE_CONFIG = 'DATABASE_CONFIG';
```

---

## Provider Scopes

By default, providers are **singletons** — one instance shared across the entire app. You can change this:

```typescript
import { Injectable, Scope } from '@nestjs/common';

// DEFAULT — Singleton (shared across entire app)
@Injectable() // same as @Injectable({ scope: Scope.DEFAULT })
export class TasksService {}

// REQUEST — New instance per request (like Express req-scoped state)
@Injectable({ scope: Scope.REQUEST })
export class RequestScopedService {
  constructor(@Inject(REQUEST) private request: Request) {
    // Access the raw request object
  }
}

// TRANSIENT — New instance every time it's injected
@Injectable({ scope: Scope.TRANSIENT })
export class TransientService {
  // Each consumer gets its own instance
}
```

**Scope impacts performance.** REQUEST and TRANSIENT scopes create new instances, which adds overhead. Stick with DEFAULT (singleton) unless you have a specific reason.

**Scope bubbles up:** If `ServiceA` (singleton) depends on `ServiceB` (request-scoped), then `ServiceA` effectively becomes request-scoped too. NestJS handles this but be aware of the performance impact.

---

## Optional Dependencies

When a dependency might not be available:

```typescript
@Injectable()
export class HttpService {
  constructor(
    @Optional() @Inject('HTTP_OPTIONS') private options?: HttpOptions,
  ) {
    // options will be undefined if HTTP_OPTIONS provider doesn't exist
  }
}
```

---

## Circular Dependencies

When two services depend on each other:

```typescript
// Forward reference to break the cycle
@Injectable()
export class ServiceA {
  constructor(
    @Inject(forwardRef(() => ServiceB))
    private serviceB: ServiceB,
  ) {}
}

@Injectable()
export class ServiceB {
  constructor(
    @Inject(forwardRef(() => ServiceA))
    private serviceA: ServiceA,
  ) {}
}
```

**Best practice:** Circular dependencies are usually a design smell. Refactor by extracting shared logic into a third service.

---

## Real-World Example: Layered Architecture

```typescript
// tasks.repository.ts — Data access layer
@Injectable()
export class TasksRepository {
  private tasks: Task[] = [];

  findAll(): Task[] {
    return this.tasks;
  }

  findById(id: number): Task | undefined {
    return this.tasks.find(t => t.id === id);
  }

  create(data: { title: string; description: string }): Task {
    const task: Task = {
      id: Date.now(),
      ...data,
      status: 'OPEN',
      createdAt: new Date(),
    };
    this.tasks.push(task);
    return task;
  }

  update(id: number, data: Partial<Task>): Task {
    const task = this.findById(id);
    Object.assign(task, data);
    return task;
  }

  delete(id: number): void {
    this.tasks = this.tasks.filter(t => t.id !== id);
  }
}

// tasks.service.ts — Business logic layer
@Injectable()
export class TasksService {
  constructor(
    private readonly tasksRepo: TasksRepository,
    private readonly notificationService: NotificationService,
  ) {}

  findAll(status?: string): Task[] {
    const tasks = this.tasksRepo.findAll();
    return status ? tasks.filter(t => t.status === status) : tasks;
  }

  findOne(id: number): Task {
    const task = this.tasksRepo.findById(id);
    if (!task) {
      throw new NotFoundException(`Task #${id} not found`);
    }
    return task;
  }

  create(data: CreateTaskDto): Task {
    const task = this.tasksRepo.create(data);
    this.notificationService.notify(`New task: ${task.title}`);
    return task;
  }
}

// tasks.controller.ts — HTTP layer (thin, delegates to service)
@Controller('tasks')
export class TasksController {
  constructor(private readonly tasksService: TasksService) {}

  @Get()
  findAll(@Query('status') status?: string) {
    return this.tasksService.findAll(status);
  }

  @Get(':id')
  findOne(@Param('id', ParseIntPipe) id: number) {
    return this.tasksService.findOne(id);
  }

  @Post()
  create(@Body() dto: CreateTaskDto) {
    return this.tasksService.create(dto);
  }
}

// tasks.module.ts
@Module({
  controllers: [TasksController],
  providers: [TasksService, TasksRepository, NotificationService],
  exports: [TasksService],  // Let other modules use TasksService
})
export class TasksModule {}
```

---

## Testing with DI

DI makes testing trivial — just swap real implementations with mocks:

```typescript
describe('TasksService', () => {
  let service: TasksService;
  let repository: TasksRepository;

  beforeEach(async () => {
    const module = await Test.createTestingModule({
      providers: [
        TasksService,
        {
          provide: TasksRepository,
          useValue: {
            findAll: jest.fn().mockReturnValue([]),
            findById: jest.fn(),
            create: jest.fn(),
          },
        },
        {
          provide: NotificationService,
          useValue: { notify: jest.fn() },
        },
      ],
    }).compile();

    service = module.get(TasksService);
    repository = module.get(TasksRepository);
  });

  it('should return all tasks', () => {
    expect(service.findAll()).toEqual([]);
    expect(repository.findAll).toHaveBeenCalled();
  });
});
```

---

## Exercise

1. Create `TasksService` and `TasksRepository` with full CRUD operations
2. Inject the repository into the service, and the service into the controller
3. Create a `useFactory` provider that reads from an environment variable
4. Create two implementations of a `Logger` abstract class and swap them using `useClass`
5. Write a unit test for your service with mocked repository
