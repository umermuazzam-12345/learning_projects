# Chapter 4: Modules

## Why Modules Matter

In Express, you organize with folders and files — there's no formal concept of a "module." NestJS **enforces** modular architecture. Every provider and controller belongs to exactly one module, and modules control visibility.

Think of modules as self-contained feature packages. A `UsersModule` has everything user-related — controller, service, repository — and explicitly declares what it shares with the rest of the app.

---

## Module Basics

```typescript
import { Module } from '@nestjs/common';
import { TasksController } from './tasks.controller';
import { TasksService } from './tasks.service';

@Module({
  imports: [],           // Other modules whose exported providers this module needs
  controllers: [TasksController],  // Controllers that handle routes
  providers: [TasksService],       // Services available within this module
  exports: [TasksService],         // Providers available to modules that import this one
})
export class TasksModule {}
```

### The Four Properties

| Property | Purpose |
|----------|---------|
| `imports` | Modules this module depends on |
| `controllers` | Route handlers scoped to this module |
| `providers` | Injectable services scoped to this module |
| `exports` | Providers this module makes available to other modules |

**Key rule:** A provider is **private** by default. It's only available within its own module unless you `export` it.

---

## Feature Modules

Each feature/domain gets its own module:

```
src/
├── app.module.ts          # Root module — imports everything
├── tasks/
│   ├── tasks.module.ts
│   ├── tasks.controller.ts
│   ├── tasks.service.ts
│   └── dto/
│       ├── create-task.dto.ts
│       └── update-task.dto.ts
├── users/
│   ├── users.module.ts
│   ├── users.controller.ts
│   └── users.service.ts
├── auth/
│   ├── auth.module.ts
│   ├── auth.controller.ts
│   ├── auth.service.ts
│   └── strategies/
│       └── jwt.strategy.ts
└── shared/
    ├── shared.module.ts
    └── services/
        └── logger.service.ts
```

```bash
# Generate feature modules
nest g module tasks
nest g module users
nest g module auth
```

---

## Importing & Exporting Between Modules

### Scenario: TasksService needs UsersService

```typescript
// users.module.ts
@Module({
  controllers: [UsersController],
  providers: [UsersService],
  exports: [UsersService],  // Make it available outside
})
export class UsersModule {}

// tasks.module.ts
@Module({
  imports: [UsersModule],  // Import the module (not the service directly)
  controllers: [TasksController],
  providers: [TasksService],
})
export class TasksModule {}

// tasks.service.ts — now UsersService is injectable here
@Injectable()
export class TasksService {
  constructor(
    private readonly usersService: UsersService,  // Injected from UsersModule
  ) {}

  async assignTask(taskId: number, userId: number) {
    const user = await this.usersService.findOne(userId);
    // ...
  }
}
```

**Important:** You import **modules**, not individual providers. The module controls what's exported.

---

## Shared Modules

For cross-cutting services (logging, config, helpers):

```typescript
// shared/shared.module.ts
@Module({
  providers: [LoggerService, HelperService],
  exports: [LoggerService, HelperService],  // Export everything that's shared
})
export class SharedModule {}

// Any module that needs logging
@Module({
  imports: [SharedModule],
  // ...
})
export class TasksModule {}

@Module({
  imports: [SharedModule],
  // ...
})
export class UsersModule {}
```

---

## Global Modules

If a module is needed **everywhere**, mark it `@Global()` so you don't have to import it in every module:

```typescript
@Global()
@Module({
  providers: [
    {
      provide: LoggerService,
      useClass: LoggerService,
    },
  ],
  exports: [LoggerService],
})
export class LoggerModule {}

// Register it once in AppModule
@Module({
  imports: [LoggerModule, TasksModule, UsersModule],
})
export class AppModule {}

// Now LoggerService is injectable EVERYWHERE without importing LoggerModule
@Injectable()
export class TasksService {
  constructor(private readonly logger: LoggerService) {}
  // Works without TasksModule importing LoggerModule
}
```

**Use sparingly.** Global modules reduce explicitness. Good candidates: config, logging, database connections.

---

## Dynamic Modules

Modules that accept configuration at import time:

```typescript
// database.module.ts
@Module({})
export class DatabaseModule {
  static forRoot(options: DatabaseOptions): DynamicModule {
    return {
      module: DatabaseModule,
      global: true,  // optional
      providers: [
        {
          provide: 'DATABASE_OPTIONS',
          useValue: options,
        },
        {
          provide: 'DATABASE_CONNECTION',
          useFactory: async (opts: DatabaseOptions) => {
            return await createConnection(opts);
          },
          inject: ['DATABASE_OPTIONS'],
        },
      ],
      exports: ['DATABASE_CONNECTION'],
    };
  }
}

// Usage in AppModule
@Module({
  imports: [
    DatabaseModule.forRoot({
      host: 'localhost',
      port: 5432,
      database: 'mydb',
    }),
  ],
})
export class AppModule {}
```

### forRoot vs forFeature Pattern

This is a common convention (used by TypeORM, Mongoose, etc.):

```typescript
@Module({})
export class DatabaseModule {
  // Called ONCE in AppModule — sets up the connection
  static forRoot(options: DatabaseOptions): DynamicModule {
    return {
      module: DatabaseModule,
      global: true,
      providers: [
        {
          provide: 'DATABASE_CONNECTION',
          useFactory: () => createConnection(options),
        },
      ],
      exports: ['DATABASE_CONNECTION'],
    };
  }

  // Called in EACH feature module — registers entities/models
  static forFeature(entities: any[]): DynamicModule {
    const providers = entities.map(entity => ({
      provide: `${entity.name}_REPOSITORY`,
      useFactory: (connection: Connection) => connection.getRepository(entity),
      inject: ['DATABASE_CONNECTION'],
    }));

    return {
      module: DatabaseModule,
      providers,
      exports: providers.map(p => p.provide),
    };
  }
}

// AppModule — one-time setup
@Module({
  imports: [DatabaseModule.forRoot({ host: 'localhost', port: 5432 })],
})
export class AppModule {}

// Feature module — register specific entities
@Module({
  imports: [DatabaseModule.forFeature([TaskEntity, UserEntity])],
})
export class TasksModule {}
```

---

## Async Dynamic Modules

When your module config needs async initialization (e.g., reading from a remote config service):

```typescript
@Module({})
export class MailModule {
  static forRootAsync(options: {
    useFactory: (...args: any[]) => Promise<MailOptions>;
    inject?: any[];
    imports?: any[];
  }): DynamicModule {
    return {
      module: MailModule,
      imports: options.imports || [],
      providers: [
        {
          provide: 'MAIL_OPTIONS',
          useFactory: options.useFactory,
          inject: options.inject || [],
        },
        MailService,
      ],
      exports: [MailService],
    };
  }
}

// Usage
@Module({
  imports: [
    ConfigModule.forRoot(),
    MailModule.forRootAsync({
      imports: [ConfigModule],
      useFactory: async (configService: ConfigService) => ({
        host: configService.get('MAIL_HOST'),
        port: configService.get('MAIL_PORT'),
      }),
      inject: [ConfigService],
    }),
  ],
})
export class AppModule {}
```

---

## Module Re-exporting

A module can re-export modules it imports:

```typescript
@Module({
  imports: [DatabaseModule, CacheModule],
  exports: [DatabaseModule, CacheModule],  // Re-export for consumers
})
export class CoreModule {}

// Now importing CoreModule gives access to both Database and Cache
@Module({
  imports: [CoreModule],  // Gets DatabaseModule + CacheModule exports
})
export class TasksModule {}
```

---

## Circular Module Dependencies

When two modules depend on each other:

```typescript
// tasks.module.ts
@Module({
  imports: [forwardRef(() => UsersModule)],
  providers: [TasksService],
  exports: [TasksService],
})
export class TasksModule {}

// users.module.ts
@Module({
  imports: [forwardRef(() => TasksModule)],
  providers: [UsersService],
  exports: [UsersService],
})
export class UsersModule {}
```

**Better solution:** Extract shared logic into a third module both can import.

---

## Lazy-Loaded Modules (Advanced)

For large apps where you want to defer module initialization:

```typescript
@Injectable()
export class AppService {
  constructor(private readonly lazyModuleLoader: LazyModuleLoader) {}

  async loadReportModule() {
    const { ReportsModule } = await import('./reports/reports.module');
    const moduleRef = await this.lazyModuleLoader.load(() => ReportsModule);
    const reportsService = moduleRef.get(ReportsService);
    return reportsService.generate();
  }
}
```

---

## Module Best Practices

1. **One module per domain/feature** — `TasksModule`, `UsersModule`, `AuthModule`
2. **Keep AppModule thin** — only imports, no controllers/providers (except global setup)
3. **Export sparingly** — only what other modules actually need
4. **Use `@Global()` for infrastructure** — logger, config, database
5. **Prefer `forRoot`/`forFeature` pattern** for configurable modules

### Ideal AppModule

```typescript
@Module({
  imports: [
    // Infrastructure
    ConfigModule.forRoot(),
    DatabaseModule.forRoot(),
    LoggerModule,

    // Features
    AuthModule,
    UsersModule,
    TasksModule,
    ProjectsModule,
  ],
})
export class AppModule {}
```

---

## Exercise

1. Restructure your app into `TasksModule`, `UsersModule`, and `SharedModule`
2. Export `UsersService` from `UsersModule` and inject it into `TasksService`
3. Create a `@Global()` `LoggerModule` and use it across all modules without importing
4. Build a dynamic `ConfigModule` with `forRoot()` that accepts config options
5. Practice `forRoot` / `forFeature` pattern with a mock database module
