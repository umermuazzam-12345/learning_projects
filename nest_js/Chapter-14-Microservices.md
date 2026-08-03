# Chapter 14: Microservices

## Overview

NestJS has first-class microservice support. You can split your monolith into independent services that communicate via TCP, Redis, RabbitMQ, Kafka, gRPC, or NATS.

---

## Setup

```bash
npm i @nestjs/microservices
```

---

## Transport Options

| Transport | Use Case | npm Package |
|-----------|----------|-------------|
| TCP | Simple service-to-service | Built-in |
| Redis | Pub/sub, lightweight | `ioredis` |
| RabbitMQ | Robust message queuing | `amqplib`, `amqp-connection-manager` |
| Kafka | High-throughput event streaming | `kafkajs` |
| gRPC | High-performance, typed contracts | `@grpc/grpc-js`, `@grpc/proto-loader` |
| NATS | Lightweight messaging | `nats` |

---

## TCP Microservice (Simplest Starting Point)

### Service 1: Tasks Microservice

```typescript
// apps/tasks-service/src/main.ts
import { NestFactory } from '@nestjs/core';
import { Transport, MicroserviceOptions } from '@nestjs/microservices';
import { TasksModule } from './tasks.module';

async function bootstrap() {
  const app = await NestFactory.createMicroservice<MicroserviceOptions>(TasksModule, {
    transport: Transport.TCP,
    options: {
      host: '127.0.0.1',
      port: 3001,
    },
  });
  await app.listen();
  console.log('Tasks microservice is running on port 3001');
}
bootstrap();
```

### Message Patterns

There are two communication styles:

1. **Request-Response** (`@MessagePattern`) — send a message, get a response
2. **Event-Based** (`@EventPattern`) — fire and forget

```typescript
// tasks.controller.ts (microservice controller)
import { Controller } from '@nestjs/common';
import { MessagePattern, EventPattern, Payload } from '@nestjs/microservices';

@Controller()
export class TasksController {
  constructor(private readonly tasksService: TasksService) {}

  // Request-Response: client sends message, expects response
  @MessagePattern({ cmd: 'get_tasks' })
  getTasks(@Payload() data: { userId: number; status?: string }) {
    return this.tasksService.findAll(data.userId, data.status);
  }

  @MessagePattern({ cmd: 'get_task' })
  getTask(@Payload() data: { id: number }) {
    return this.tasksService.findOne(data.id);
  }

  @MessagePattern({ cmd: 'create_task' })
  createTask(@Payload() data: { title: string; description: string; userId: number }) {
    return this.tasksService.create(data);
  }

  // Event-Based: fire and forget (no response expected)
  @EventPattern('task_completed')
  handleTaskCompleted(@Payload() data: { taskId: number; userId: number }) {
    console.log(`Task ${data.taskId} completed by user ${data.userId}`);
    // Update analytics, send notification, etc.
  }
}
```

---

## Service 2: API Gateway (HTTP → Microservice)

The gateway receives HTTP requests and forwards them to microservices:

```typescript
// apps/api-gateway/src/main.ts
async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  app.useGlobalPipes(new ValidationPipe({ whitelist: true, transform: true }));
  await app.listen(3000);
}

// apps/api-gateway/src/app.module.ts
import { ClientsModule, Transport } from '@nestjs/microservices';

@Module({
  imports: [
    // Register microservice clients
    ClientsModule.register([
      {
        name: 'TASKS_SERVICE',
        transport: Transport.TCP,
        options: {
          host: '127.0.0.1',
          port: 3001,
        },
      },
      {
        name: 'USERS_SERVICE',
        transport: Transport.TCP,
        options: {
          host: '127.0.0.1',
          port: 3002,
        },
      },
    ]),
  ],
  controllers: [TasksController, UsersController],
})
export class AppModule {}
```

### Gateway Controller

```typescript
// apps/api-gateway/src/tasks.controller.ts
import { ClientProxy } from '@nestjs/microservices';
import { firstValueFrom } from 'rxjs';

@Controller('tasks')
export class TasksController {
  constructor(
    @Inject('TASKS_SERVICE') private readonly tasksClient: ClientProxy,
  ) {}

  @Get()
  async findAll(@CurrentUser('id') userId: number, @Query('status') status?: string) {
    // send() returns an Observable — convert to Promise with firstValueFrom
    return firstValueFrom(
      this.tasksClient.send({ cmd: 'get_tasks' }, { userId, status }),
    );
  }

  @Get(':id')
  async findOne(@Param('id', ParseIntPipe) id: number) {
    return firstValueFrom(
      this.tasksClient.send({ cmd: 'get_task' }, { id }),
    );
  }

  @Post()
  async create(@Body() dto: CreateTaskDto, @CurrentUser('id') userId: number) {
    return firstValueFrom(
      this.tasksClient.send({ cmd: 'create_task' }, { ...dto, userId }),
    );
  }

  @Patch(':id/complete')
  async complete(@Param('id', ParseIntPipe) id: number, @CurrentUser('id') userId: number) {
    const task = await firstValueFrom(
      this.tasksClient.send({ cmd: 'complete_task' }, { id }),
    );

    // Emit event (fire and forget)
    this.tasksClient.emit('task_completed', { taskId: id, userId });

    return task;
  }
}
```

---

## Redis Transport

Better for pub/sub and when services need to discover each other:

```bash
npm i ioredis
```

```typescript
// Microservice
const app = await NestFactory.createMicroservice(TasksModule, {
  transport: Transport.REDIS,
  options: {
    host: 'localhost',
    port: 6379,
  },
});

// Client registration
ClientsModule.register([{
  name: 'TASKS_SERVICE',
  transport: Transport.REDIS,
  options: {
    host: 'localhost',
    port: 6379,
  },
}]),
```

---

## RabbitMQ Transport

For reliable message queuing with dead letter queues, retries, etc.:

```bash
npm i amqplib amqp-connection-manager
```

```typescript
// Microservice
const app = await NestFactory.createMicroservice(TasksModule, {
  transport: Transport.RMQ,
  options: {
    urls: ['amqp://localhost:5672'],
    queue: 'tasks_queue',
    queueOptions: {
      durable: true, // Queue survives broker restart
    },
  },
});

// Client
ClientsModule.register([{
  name: 'TASKS_SERVICE',
  transport: Transport.RMQ,
  options: {
    urls: ['amqp://localhost:5672'],
    queue: 'tasks_queue',
    queueOptions: { durable: true },
  },
}]),
```

---

## Hybrid Application (HTTP + Microservice)

Run both HTTP and microservice in the same app:

```typescript
async function bootstrap() {
  const app = await NestFactory.create(AppModule);

  // Also listen as a microservice
  app.connectMicroservice<MicroserviceOptions>({
    transport: Transport.TCP,
    options: { port: 3001 },
  });

  await app.startAllMicroservices();
  await app.listen(3000);

  console.log('HTTP on 3000, Microservice on 3001');
}
```

Now the same app handles both HTTP routes (`@Get`, `@Post`) and microservice messages (`@MessagePattern`, `@EventPattern`).

---

## Error Handling in Microservices

```typescript
import { RpcException } from '@nestjs/microservices';

@Injectable()
export class TasksService {
  async findOne(id: number) {
    const task = await this.taskRepo.findOne({ where: { id } });
    if (!task) {
      // RpcException is the microservice equivalent of HttpException
      throw new RpcException({
        statusCode: 404,
        message: `Task #${id} not found`,
      });
    }
    return task;
  }
}

// In the gateway — catch and convert to HTTP exception
@Get(':id')
async findOne(@Param('id', ParseIntPipe) id: number) {
  try {
    return await firstValueFrom(
      this.tasksClient.send({ cmd: 'get_task' }, { id }),
    );
  } catch (error) {
    throw new HttpException(
      error.message || 'Internal error',
      error.statusCode || 500,
    );
  }
}

// Or use an interceptor to auto-convert
@Injectable()
export class RpcExceptionInterceptor implements NestInterceptor {
  intercept(context: ExecutionContext, next: CallHandler) {
    return next.handle().pipe(
      catchError(err => {
        if (err instanceof HttpException) throw err;
        throw new HttpException(
          err.message || 'Microservice error',
          err.statusCode || HttpStatus.INTERNAL_SERVER_ERROR,
        );
      }),
    );
  }
}
```

---

## Monorepo Structure (NestJS Workspaces)

```bash
# Create a monorepo
nest new project-name
nest g app tasks-service
nest g app users-service
nest g app api-gateway
nest g lib shared        # Shared library (DTOs, interfaces)
```

```
project-name/
├── apps/
│   ├── api-gateway/     # HTTP entry point
│   ├── tasks-service/   # Tasks microservice
│   └── users-service/   # Users microservice
├── libs/
│   └── shared/          # Shared DTOs, interfaces, constants
│       └── src/
│           ├── dto/
│           ├── interfaces/
│           └── constants/
├── nest-cli.json        # Monorepo config
└── package.json
```

```json
// nest-cli.json
{
  "projects": {
    "api-gateway": { "type": "application", "root": "apps/api-gateway" },
    "tasks-service": { "type": "application", "root": "apps/tasks-service" },
    "shared": { "type": "library", "root": "libs/shared" }
  }
}
```

```bash
# Run specific app
nest start api-gateway
nest start tasks-service --watch
```

---

## Exercise

1. Create two services: `tasks-service` (TCP on port 3001) and `api-gateway` (HTTP on port 3000)
2. Implement request-response patterns: `get_tasks`, `get_task`, `create_task`
3. Implement event patterns: `task_completed`, `task_assigned`
4. Handle errors with `RpcException` and convert to HTTP exceptions in the gateway
5. Try a hybrid app that handles both HTTP and TCP messages
6. **(Stretch)** Set up RabbitMQ transport with durable queues
