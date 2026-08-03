# Chapter 2: Controllers & Routing

## What Are Controllers?

Controllers handle incoming HTTP requests and return responses. In Express, you define routes with `router.get()`, `router.post()`, etc. In NestJS, you use **decorators on class methods**.

```typescript
// Express
router.get('/tasks', (req, res) => {
  res.json(tasks);
});

// NestJS
@Controller('tasks')
export class TasksController {
  @Get()
  findAll() {
    return tasks;
  }
}
```

NestJS automatically serializes returned objects/arrays to JSON. No `res.json()` needed.

---

## Creating a Controller

```bash
nest g controller tasks --no-spec
```

This generates `src/tasks/tasks.controller.ts` and registers it in the nearest module.

---

## Route Decorators

```typescript
import {
  Controller, Get, Post, Put, Patch, Delete,
  Param, Query, Body, Headers, Ip,
  HttpCode, Header, Redirect, Req, Res
} from '@nestjs/common';

@Controller('tasks')  // prefix: all routes start with /tasks
export class TasksController {

  // GET /tasks
  @Get()
  findAll() {
    return [{ id: 1, title: 'Learn NestJS' }];
  }

  // GET /tasks/:id
  @Get(':id')
  findOne(@Param('id') id: string) {
    return { id, title: 'Learn NestJS' };
  }

  // POST /tasks
  @Post()
  @HttpCode(201)  // default for POST is already 201, but explicit is fine
  create(@Body() body: { title: string; description: string }) {
    return { id: Date.now(), ...body };
  }

  // PATCH /tasks/:id
  @Patch(':id')
  update(@Param('id') id: string, @Body() body: { title?: string }) {
    return { id, ...body, updated: true };
  }

  // DELETE /tasks/:id
  @Delete(':id')
  @HttpCode(204)  // No Content
  remove(@Param('id') id: string) {
    // returns nothing
  }
}
```

---

## Parameter Decorators — Extracting Request Data

These replace `req.params`, `req.query`, `req.body`, etc.

```typescript
@Controller('tasks')
export class TasksController {

  // @Param() — route parameters
  @Get(':id')
  findOne(@Param('id') id: string) {
    // same as req.params.id
    return `Task #${id}`;
  }

  // @Param() — all params as object
  @Get(':category/:id')
  findByCategoryAndId(@Param() params: { category: string; id: string }) {
    return params; // { category: 'work', id: '5' }
  }

  // @Query() — query string
  @Get()
  findAll(
    @Query('status') status: string,        // ?status=done
    @Query('page') page: number,            // ?page=2
    @Query() allQueries: Record<string, any> // all query params
  ) {
    return { status, page, allQueries };
  }

  // @Body() — request body
  @Post()
  create(@Body() body: CreateTaskDto) {
    return body;
  }

  // @Body('fieldName') — specific field from body
  @Post('quick')
  quickCreate(@Body('title') title: string) {
    return { title };
  }

  // @Headers() — request headers
  @Get('info')
  getInfo(
    @Headers('authorization') auth: string,
    @Headers() allHeaders: Record<string, string>
  ) {
    return { auth };
  }

  // @Ip() — client IP
  @Get('ip')
  getClientIp(@Ip() ip: string) {
    return { ip };
  }
}
```

---

## Accessing Raw Express Objects

When you need the full `req`/`res` (e.g., for streaming or library compatibility):

```typescript
import { Req, Res } from '@nestjs/common';
import { Request, Response } from 'express';

@Get('raw')
getRaw(@Req() req: Request, @Res() res: Response) {
  // WARNING: when you inject @Res(), NestJS no longer handles the response.
  // You MUST call res.json() or res.send() yourself.
  res.status(200).json({ message: 'raw response' });
}

// Use @Res({ passthrough: true }) to let NestJS still handle the response
@Get('hybrid')
getHybrid(@Res({ passthrough: true }) res: Response) {
  res.header('X-Custom', 'value');
  return { message: 'NestJS handles this return value' }; // still works
}
```

**Best practice:** Avoid `@Req()` and `@Res()` — they couple your code to Express and break Fastify compatibility. Use parameter decorators instead.

---

## Response Handling

### Status Codes

```typescript
@Post()
@HttpCode(201)  // Override default status code
create() {
  return { created: true };
}

// Or dynamically via @Res()
```

### Custom Headers

```typescript
@Get()
@Header('Cache-Control', 'max-age=3600')
@Header('X-Custom-Header', 'my-value')
findAll() {
  return [];
}
```

### Redirects

```typescript
@Get('old-endpoint')
@Redirect('https://example.com', 301)
redirectOld() {}

// Dynamic redirect
@Get('docs')
@Redirect('https://docs.nestjs.com', 302)
getDocs(@Query('version') version: string) {
  if (version === '5') {
    return { url: 'https://docs.nestjs.com/v5' }; // overrides the decorator
  }
}
```

---

## Route Wildcards & Patterns

```typescript
// Wildcard — matches /tasks/any/path/here
@Get('ab*cd')
findWildcard() {
  return 'This matches abcd, ab1cd, ab123cd, etc.';
}

// Multiple parameters
@Get(':userId/tasks/:taskId')
findUserTask(
  @Param('userId') userId: string,
  @Param('taskId') taskId: string,
) {
  return { userId, taskId };
}
```

---

## Route Ordering

NestJS matches routes top-to-bottom. Specific routes must come before parameterized routes:

```typescript
@Controller('tasks')
export class TasksController {
  // This MUST come before ':id' or it'll never match
  @Get('archived')
  findArchived() {
    return 'archived tasks';
  }

  // This would catch 'archived' as an id if it were first
  @Get(':id')
  findOne(@Param('id') id: string) {
    return `task ${id}`;
  }
}
```

---

## Nested / Sub-Route Controllers

```typescript
// Handles /users/:userId/tasks/*
@Controller('users/:userId/tasks')
export class UserTasksController {

  @Get()
  findAll(@Param('userId') userId: string) {
    return `All tasks for user ${userId}`;
  }

  @Get(':taskId')
  findOne(
    @Param('userId') userId: string,
    @Param('taskId') taskId: string,
  ) {
    return `Task ${taskId} of user ${userId}`;
  }
}
```

---

## API Versioning

```typescript
// In main.ts
import { VersioningType } from '@nestjs/common';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);

  app.enableVersioning({
    type: VersioningType.URI, // /v1/tasks, /v2/tasks
  });

  await app.listen(3000);
}

// In controller
@Controller({ path: 'tasks', version: '1' })
export class TasksV1Controller {
  @Get()
  findAll() {
    return 'v1 tasks';
  }
}

@Controller({ path: 'tasks', version: '2' })
export class TasksV2Controller {
  @Get()
  findAll() {
    return 'v2 tasks with extra fields';
  }
}
```

---

## Async Controllers

All handlers can be async. NestJS awaits them automatically:

```typescript
@Get()
async findAll(): Promise<Task[]> {
  const tasks = await this.taskService.findAll();
  return tasks; // NestJS serializes to JSON
}

// RxJS Observable also works (for reactive patterns)
@Get()
findAll(): Observable<Task[]> {
  return of([{ id: 1, title: 'task' }]);
}
```

---

## Full Working Example

```typescript
import {
  Controller, Get, Post, Patch, Delete,
  Param, Query, Body, HttpCode, ParseIntPipe,
} from '@nestjs/common';

interface Task {
  id: number;
  title: string;
  description: string;
  status: 'OPEN' | 'IN_PROGRESS' | 'DONE';
}

@Controller('tasks')
export class TasksController {
  private tasks: Task[] = [
    { id: 1, title: 'Learn NestJS', description: 'Study the docs', status: 'IN_PROGRESS' },
    { id: 2, title: 'Build API', description: 'Create REST API', status: 'OPEN' },
  ];

  // GET /tasks?status=OPEN
  @Get()
  findAll(@Query('status') status?: string): Task[] {
    if (status) {
      return this.tasks.filter(t => t.status === status);
    }
    return this.tasks;
  }

  // GET /tasks/1
  @Get(':id')
  findOne(@Param('id', ParseIntPipe) id: number): Task {
    const task = this.tasks.find(t => t.id === id);
    if (!task) {
      throw new NotFoundException(`Task #${id} not found`);
    }
    return task;
  }

  // POST /tasks
  @Post()
  create(@Body() body: { title: string; description: string }): Task {
    const task: Task = {
      id: Date.now(),
      title: body.title,
      description: body.description,
      status: 'OPEN',
    };
    this.tasks.push(task);
    return task;
  }

  // PATCH /tasks/1
  @Patch(':id')
  update(
    @Param('id', ParseIntPipe) id: number,
    @Body() body: { title?: string; status?: Task['status'] },
  ): Task {
    const task = this.tasks.find(t => t.id === id);
    if (!task) throw new NotFoundException();
    Object.assign(task, body);
    return task;
  }

  // DELETE /tasks/1
  @Delete(':id')
  @HttpCode(204)
  remove(@Param('id', ParseIntPipe) id: number): void {
    this.tasks = this.tasks.filter(t => t.id !== id);
  }
}
```

---

## Exercise

1. Build a `ProjectsController` with CRUD endpoints
2. Add nested routes: `GET /projects/:projectId/tasks`
3. Use `@Query()` to implement filtering by status and search by title
4. Add a `@Redirect()` endpoint
5. Practice route ordering — create both `/tasks/stats` and `/tasks/:id` and verify the correct one matches
