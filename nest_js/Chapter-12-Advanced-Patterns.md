# Chapter 12: Advanced Patterns

## Custom Decorators

You've seen `@Roles()` and `@CurrentUser()`. Here's the full picture.

### Method Decorator

```typescript
// Log execution time of any handler
export function LogExecutionTime() {
  return applyDecorators(
    UseInterceptors(new ExecutionTimeInterceptor()),
  );
}

@Injectable()
class ExecutionTimeInterceptor implements NestInterceptor {
  intercept(context: ExecutionContext, next: CallHandler) {
    const start = Date.now();
    return next.handle().pipe(
      tap(() => {
        const handler = context.getHandler().name;
        console.log(`${handler} took ${Date.now() - start}ms`);
      }),
    );
  }
}

// Usage
@Get()
@LogExecutionTime()
findAll() {}
```

### Composed Decorator

Combine multiple decorators into one:

```typescript
// One decorator for everything
export function ApiEndpoint(summary: string, ...roles: UserRole[]) {
  return applyDecorators(
    SetMetadata('roles', roles),
    UseGuards(JwtAuthGuard, RolesGuard),
    ApiOperation({ summary }),
    ApiResponse({ status: 403, description: 'Forbidden' }),
  );
}

// Usage — clean controller
@Controller('tasks')
export class TasksController {
  @Get()
  @ApiEndpoint('Get all tasks', UserRole.USER, UserRole.ADMIN)
  findAll() {}

  @Delete(':id')
  @ApiEndpoint('Delete a task', UserRole.ADMIN)
  remove() {}
}
```

### Parameter Decorator with Pipe

```typescript
// Decorator that always parses the param as int
export const IntParam = (param: string) =>
  Param(param, new ParseIntPipe({ errorHttpStatusCode: HttpStatus.BAD_REQUEST }));

// Usage
@Get(':id')
findOne(@IntParam('id') id: number) {}
```

---

## CQRS Pattern (Command Query Responsibility Segregation)

Separates reads (queries) from writes (commands). Great for complex business logic.

```bash
npm i @nestjs/cqrs
```

### Structure

```
src/tasks/
├── commands/
│   ├── create-task.command.ts
│   └── handlers/
│       └── create-task.handler.ts
├── queries/
│   ├── get-tasks.query.ts
│   └── handlers/
│       └── get-tasks.handler.ts
├── events/
│   ├── task-created.event.ts
│   └── handlers/
│       └── task-created.handler.ts
├── tasks.controller.ts
└── tasks.module.ts
```

### Commands (Write Operations)

```typescript
// commands/create-task.command.ts
export class CreateTaskCommand {
  constructor(
    public readonly title: string,
    public readonly description: string,
    public readonly userId: number,
  ) {}
}

// commands/handlers/create-task.handler.ts
import { CommandHandler, ICommandHandler, EventBus } from '@nestjs/cqrs';

@CommandHandler(CreateTaskCommand)
export class CreateTaskHandler implements ICommandHandler<CreateTaskCommand> {
  constructor(
    @InjectRepository(Task) private taskRepo: Repository<Task>,
    private eventBus: EventBus,
  ) {}

  async execute(command: CreateTaskCommand): Promise<Task> {
    const { title, description, userId } = command;

    const task = this.taskRepo.create({ title, description, userId });
    const savedTask = await this.taskRepo.save(task);

    // Publish event after successful command
    this.eventBus.publish(new TaskCreatedEvent(savedTask.id, title, userId));

    return savedTask;
  }
}
```

### Queries (Read Operations)

```typescript
// queries/get-tasks.query.ts
export class GetTasksQuery {
  constructor(
    public readonly userId: number,
    public readonly status?: TaskStatus,
  ) {}
}

// queries/handlers/get-tasks.handler.ts
import { QueryHandler, IQueryHandler } from '@nestjs/cqrs';

@QueryHandler(GetTasksQuery)
export class GetTasksHandler implements IQueryHandler<GetTasksQuery> {
  constructor(
    @InjectRepository(Task) private taskRepo: Repository<Task>,
  ) {}

  async execute(query: GetTasksQuery): Promise<Task[]> {
    const { userId, status } = query;
    const where: any = { userId };
    if (status) where.status = status;
    return this.taskRepo.find({ where });
  }
}
```

### Events

```typescript
// events/task-created.event.ts
export class TaskCreatedEvent {
  constructor(
    public readonly taskId: number,
    public readonly title: string,
    public readonly userId: number,
  ) {}
}

// events/handlers/task-created.handler.ts
import { EventsHandler, IEventHandler } from '@nestjs/cqrs';

@EventsHandler(TaskCreatedEvent)
export class TaskCreatedHandler implements IEventHandler<TaskCreatedEvent> {
  constructor(private readonly notificationService: NotificationService) {}

  handle(event: TaskCreatedEvent) {
    console.log(`Task created: ${event.title} by user ${event.userId}`);
    // Send notification, update analytics, etc.
    this.notificationService.notify(
      event.userId,
      `Your task "${event.title}" has been created`,
    );
  }
}
```

### Controller with CQRS

```typescript
import { CommandBus, QueryBus } from '@nestjs/cqrs';

@Controller('tasks')
export class TasksController {
  constructor(
    private readonly commandBus: CommandBus,
    private readonly queryBus: QueryBus,
  ) {}

  @Get()
  findAll(@CurrentUser('id') userId: number, @Query('status') status?: TaskStatus) {
    return this.queryBus.execute(new GetTasksQuery(userId, status));
  }

  @Post()
  create(@Body() dto: CreateTaskDto, @CurrentUser('id') userId: number) {
    return this.commandBus.execute(
      new CreateTaskCommand(dto.title, dto.description, userId),
    );
  }
}
```

### Module Registration

```typescript
import { CqrsModule } from '@nestjs/cqrs';

const CommandHandlers = [CreateTaskHandler, UpdateTaskHandler, DeleteTaskHandler];
const QueryHandlers = [GetTasksHandler, GetTaskByIdHandler];
const EventHandlers = [TaskCreatedHandler, TaskCompletedHandler];

@Module({
  imports: [CqrsModule, TypeOrmModule.forFeature([Task])],
  controllers: [TasksController],
  providers: [...CommandHandlers, ...QueryHandlers, ...EventHandlers],
})
export class TasksModule {}
```

---

## Event-Driven Architecture with EventEmitter2

Simpler than CQRS for basic event publishing:

```bash
npm i @nestjs/event-emitter
```

```typescript
// app.module.ts
import { EventEmitterModule } from '@nestjs/event-emitter';

@Module({
  imports: [EventEmitterModule.forRoot()],
})
export class AppModule {}

// Define event
export class TaskCompletedEvent {
  constructor(
    public readonly taskId: number,
    public readonly userId: number,
    public readonly completedAt: Date,
  ) {}
}

// Emit events from service
@Injectable()
export class TasksService {
  constructor(private eventEmitter: EventEmitter2) {}

  async completeTask(id: number) {
    const task = await this.findOne(id);
    task.status = TaskStatus.DONE;
    await this.taskRepo.save(task);

    this.eventEmitter.emit(
      'task.completed',
      new TaskCompletedEvent(task.id, task.userId, new Date()),
    );

    return task;
  }
}

// Listen for events
@Injectable()
export class NotificationListener {
  @OnEvent('task.completed')
  handleTaskCompleted(event: TaskCompletedEvent) {
    console.log(`Task ${event.taskId} completed — sending notification`);
  }
}

@Injectable()
export class AnalyticsListener {
  @OnEvent('task.completed')
  handleTaskCompleted(event: TaskCompletedEvent) {
    console.log(`Task ${event.taskId} completed — updating analytics`);
  }
}

// Wildcard listeners
@Injectable()
export class AuditListener {
  @OnEvent('task.*')
  handleAllTaskEvents(event: any) {
    console.log('Task event:', event);
  }
}
```

---

## Lifecycle Hooks

Control what happens at different stages of the application lifecycle:

```typescript
import {
  OnModuleInit, OnModuleDestroy,
  OnApplicationBootstrap, OnApplicationShutdown,
  BeforeApplicationShutdown,
} from '@nestjs/common';

@Injectable()
export class DatabaseService implements OnModuleInit, OnModuleDestroy {
  private connection: Connection;

  // Called after all modules are initialized
  async onModuleInit() {
    this.connection = await createConnection();
    console.log('Database connected');
  }

  // Called during shutdown
  async onModuleDestroy() {
    await this.connection.close();
    console.log('Database disconnected');
  }
}

@Injectable()
export class CacheWarmupService implements OnApplicationBootstrap {
  // Called after all modules are initialized and app is ready
  async onApplicationBootstrap() {
    await this.warmupCache();
    console.log('Cache warmed up');
  }
}

@Injectable()
export class GracefulShutdownService implements BeforeApplicationShutdown {
  // Called before connections are closed
  async beforeApplicationShutdown(signal?: string) {
    console.log(`Shutting down due to: ${signal}`);
    // Finish processing current requests
    await this.drainQueues();
  }
}
```

### Enable Shutdown Hooks

```typescript
// main.ts
async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  app.enableShutdownHooks(); // Enable SIGTERM, SIGINT handling
  await app.listen(3000);
}
```

---

## Lazy-Loading Modules

Defer initialization of modules until they're needed:

```typescript
import { LazyModuleLoader } from '@nestjs/core';

@Injectable()
export class ReportsService {
  constructor(private lazyModuleLoader: LazyModuleLoader) {}

  async generateReport() {
    // Only loads ReportsModule when first called
    const { ReportsModule } = await import('./reports/reports.module');
    const moduleRef = await this.lazyModuleLoader.load(() => ReportsModule);
    const pdfService = moduleRef.get(PdfGeneratorService);
    return pdfService.generate();
  }
}
```

---

## Request-Scoped Providers

When you need per-request state (like multi-tenancy):

```typescript
@Injectable({ scope: Scope.REQUEST })
export class TenantService {
  private tenantId: string;

  constructor(@Inject(REQUEST) private request: Request) {
    this.tenantId = this.request.headers['x-tenant-id'] as string;
  }

  getTenantId(): string {
    return this.tenantId;
  }

  getTenantConnection(): Connection {
    return getConnectionForTenant(this.tenantId);
  }
}
```

---

## Serialization with class-transformer

Control what gets sent in API responses:

```typescript
// main.ts
app.useGlobalInterceptors(new ClassSerializerInterceptor(app.get(Reflector)));

// entities/user.entity.ts
import { Exclude, Expose, Transform } from 'class-transformer';

@Entity()
export class User {
  @PrimaryGeneratedColumn()
  id: number;

  @Column()
  email: string;

  @Column()
  @Exclude()  // Never sent to client
  password: string;

  @Column()
  @Exclude()
  refreshToken: string;

  @Column()
  firstName: string;

  @Column()
  lastName: string;

  @Expose()  // Computed property
  get fullName(): string {
    return `${this.firstName} ${this.lastName}`;
  }

  @Transform(({ value }) => value.toISOString())
  @CreateDateColumn()
  createdAt: Date;
}

// Response automatically excludes password and refreshToken:
// { id: 1, email: "...", firstName: "...", lastName: "...", fullName: "...", createdAt: "..." }
```

### Response DTOs (Different views for different endpoints)

```typescript
// Only expose specific fields
class UserProfileResponse {
  @Expose()
  id: number;

  @Expose()
  email: string;

  @Expose()
  username: string;

  @Exclude()
  password: string;

  constructor(partial: Partial<UserProfileResponse>) {
    Object.assign(this, partial);
  }
}

// In controller
@Get('profile')
@SerializeOptions({ type: UserProfileResponse })
getProfile(@CurrentUser() user: User) {
  return user;
}
```

---

## Exercise

1. Create a combined `@Auth('admin')` decorator that applies guards and metadata
2. Implement CQRS for your tasks module: CreateTaskCommand, GetTasksQuery, TaskCreatedEvent
3. Set up EventEmitter2 and create listeners for task events (notify, audit log)
4. Add lifecycle hooks to your database and cache services
5. Implement response serialization with `@Exclude()` and `@Expose()`
6. Create a `@CurrentUser()` decorator that optionally extracts a specific property
