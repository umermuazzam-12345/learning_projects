# Chapter 17: API Documentation & Versioning

## Part 1: Swagger / OpenAPI

Swagger auto-generates interactive API docs from your decorators and DTOs.

### Setup

```bash
npm i @nestjs/swagger
```

### Configuration

```typescript
// main.ts
import { SwaggerModule, DocumentBuilder } from '@nestjs/swagger';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);

  const config = new DocumentBuilder()
    .setTitle('Task Manager API')
    .setDescription('API documentation for the Task Manager application')
    .setVersion('1.0')
    .addBearerAuth(
      {
        type: 'http',
        scheme: 'bearer',
        bearerFormat: 'JWT',
        name: 'JWT',
        description: 'Enter JWT token',
        in: 'header',
      },
      'JWT-auth', // Security scheme name
    )
    .addTag('tasks', 'Task management endpoints')
    .addTag('auth', 'Authentication endpoints')
    .addTag('users', 'User management endpoints')
    .build();

  const document = SwaggerModule.createDocument(app, config);
  SwaggerModule.setup('api/docs', app, document, {
    swaggerOptions: {
      persistAuthorization: true, // Keep token between page refreshes
    },
  });

  await app.listen(3000);
}
```

Visit `http://localhost:3000/api/docs` for the interactive docs.

---

## Decorating Controllers

```typescript
import {
  ApiTags, ApiOperation, ApiResponse, ApiBearerAuth,
  ApiParam, ApiQuery, ApiBody, ApiHeader,
} from '@nestjs/swagger';

@ApiTags('tasks')
@ApiBearerAuth('JWT-auth')
@Controller('tasks')
export class TasksController {

  @Get()
  @ApiOperation({ summary: 'Get all tasks', description: 'Retrieve a paginated list of tasks with optional filtering' })
  @ApiQuery({ name: 'status', required: false, enum: TaskStatus, description: 'Filter by task status' })
  @ApiQuery({ name: 'search', required: false, type: String, description: 'Search in title and description' })
  @ApiQuery({ name: 'page', required: false, type: Number, description: 'Page number (default: 1)' })
  @ApiQuery({ name: 'limit', required: false, type: Number, description: 'Items per page (default: 10)' })
  @ApiResponse({ status: 200, description: 'Tasks retrieved successfully', type: [TaskResponseDto] })
  @ApiResponse({ status: 401, description: 'Unauthorized' })
  findAll(@Query() filterDto: TaskFilterDto) {
    return this.tasksService.findAll(filterDto);
  }

  @Get(':id')
  @ApiOperation({ summary: 'Get a task by ID' })
  @ApiParam({ name: 'id', type: Number, description: 'Task ID' })
  @ApiResponse({ status: 200, description: 'Task found', type: TaskResponseDto })
  @ApiResponse({ status: 404, description: 'Task not found' })
  findOne(@Param('id', ParseIntPipe) id: number) {
    return this.tasksService.findOne(id);
  }

  @Post()
  @ApiOperation({ summary: 'Create a new task' })
  @ApiBody({ type: CreateTaskDto })
  @ApiResponse({ status: 201, description: 'Task created', type: TaskResponseDto })
  @ApiResponse({ status: 400, description: 'Validation error' })
  create(@Body() dto: CreateTaskDto, @CurrentUser('id') userId: number) {
    return this.tasksService.create(dto, userId);
  }

  @Delete(':id')
  @ApiOperation({ summary: 'Delete a task' })
  @ApiResponse({ status: 204, description: 'Task deleted' })
  @ApiResponse({ status: 404, description: 'Task not found' })
  @HttpCode(204)
  remove(@Param('id', ParseIntPipe) id: number) {
    return this.tasksService.remove(id);
  }
}
```

---

## Decorating DTOs

```typescript
import { ApiProperty, ApiPropertyOptional } from '@nestjs/swagger';

export class CreateTaskDto {
  @ApiProperty({
    description: 'Task title',
    example: 'Implement user authentication',
    minLength: 3,
    maxLength: 200,
  })
  @IsString()
  @IsNotEmpty()
  @MinLength(3)
  @MaxLength(200)
  title: string;

  @ApiPropertyOptional({
    description: 'Task description',
    example: 'Implement JWT-based authentication with refresh tokens',
  })
  @IsString()
  @IsOptional()
  description?: string;

  @ApiPropertyOptional({
    description: 'Task priority',
    enum: TaskPriority,
    default: TaskPriority.MEDIUM,
  })
  @IsEnum(TaskPriority)
  @IsOptional()
  priority?: TaskPriority;

  @ApiPropertyOptional({
    description: 'Tag IDs to associate with the task',
    type: [Number],
    example: [1, 2, 3],
  })
  @IsArray()
  @IsOptional()
  tagIds?: number[];
}

// Response DTO
export class TaskResponseDto {
  @ApiProperty({ example: 1 })
  id: number;

  @ApiProperty({ example: 'Learn NestJS' })
  title: string;

  @ApiProperty({ example: 'OPEN', enum: TaskStatus })
  status: TaskStatus;

  @ApiProperty({ example: '2024-01-15T10:30:00Z' })
  createdAt: Date;

  @ApiPropertyOptional()
  description?: string;
}
```

### Auto-generate from class-validator (CLI Plugin)

Instead of manually adding `@ApiProperty`, enable the Swagger CLI plugin:

```json
// nest-cli.json
{
  "compilerOptions": {
    "plugins": [
      {
        "name": "@nestjs/swagger",
        "options": {
          "classValidatorShim": true,  // Auto-infer from class-validator decorators
          "introspectComments": true   // Use JSDoc comments as descriptions
        }
      }
    ]
  }
}
```

Now DTOs with `class-validator` decorators automatically generate Swagger docs:

```typescript
export class CreateTaskDto {
  /** The title of the task */
  @IsString()
  @IsNotEmpty()
  @MinLength(3)
  title: string;

  /** Optional task description */
  @IsString()
  @IsOptional()
  description?: string;
}
// Swagger picks up types, required/optional, validation rules, and JSDoc comments
```

---

## Authentication in Swagger

```typescript
// Controller level
@ApiBearerAuth('JWT-auth')  // Shows lock icon
@Controller('tasks')
export class TasksController {}

// Skip auth display for public routes
@Public()
@ApiOperation({ summary: 'Login' })
// Don't add @ApiBearerAuth() here
@Post('login')
login() {}
```

---

## Grouping with Tags

```typescript
// Groups endpoints in Swagger UI
@ApiTags('auth')
@Controller('auth')
export class AuthController {}

@ApiTags('tasks')
@Controller('tasks')
export class TasksController {}

@ApiTags('admin')
@Controller('admin')
export class AdminController {}
```

---

## Part 2: API Versioning

### Setup

```typescript
// main.ts
import { VersioningType } from '@nestjs/common';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);

  app.enableVersioning({
    type: VersioningType.URI,         // /v1/tasks, /v2/tasks
    // type: VersioningType.HEADER,   // X-API-Version: 1
    // type: VersioningType.MEDIA_TYPE, // Accept: application/json;v=1
    defaultVersion: '1',
  });

  await app.listen(3000);
}
```

### URI Versioning (Most Common)

```typescript
// v1 — Original API
@Controller({ path: 'tasks', version: '1' })
export class TasksV1Controller {
  @Get()
  findAll() {
    return this.tasksService.findAllV1(); // Returns basic fields
  }
}

// v2 — Enhanced API
@Controller({ path: 'tasks', version: '2' })
export class TasksV2Controller {
  @Get()
  findAll() {
    return this.tasksService.findAllV2(); // Returns more fields, pagination metadata
  }
}

// Routes:
// GET /v1/tasks → TasksV1Controller
// GET /v2/tasks → TasksV2Controller
```

### Method-Level Versioning

```typescript
@Controller('tasks')
export class TasksController {
  @Version('1')
  @Get()
  findAllV1() {
    return 'v1 response';
  }

  @Version('2')
  @Get()
  findAllV2() {
    return 'v2 response with extra data';
  }

  // Available in all versions
  @Version(['1', '2'])
  @Get(':id')
  findOne(@Param('id') id: string) {
    return `task ${id}`;
  }
}
```

### Version-Neutral Routes

```typescript
// Available regardless of version
@Controller({ path: 'health', version: VERSION_NEUTRAL })
export class HealthController {
  @Get()
  check() {
    return { status: 'ok' };
  }
}
```

---

## Swagger with Versioning

```typescript
// Create separate Swagger docs per version
async function bootstrap() {
  const app = await NestFactory.create(AppModule);

  // V1 docs
  const v1Config = new DocumentBuilder()
    .setTitle('Task Manager API v1')
    .setVersion('1.0')
    .build();
  const v1Document = SwaggerModule.createDocument(app, v1Config, {
    include: [TasksV1Module, AuthModule], // Only v1 modules
  });
  SwaggerModule.setup('api/v1/docs', app, v1Document);

  // V2 docs
  const v2Config = new DocumentBuilder()
    .setTitle('Task Manager API v2')
    .setVersion('2.0')
    .build();
  const v2Document = SwaggerModule.createDocument(app, v2Config, {
    include: [TasksV2Module, AuthModule],
  });
  SwaggerModule.setup('api/v2/docs', app, v2Document);

  await app.listen(3000);
}
```

---

## Exercise

1. Set up Swagger with `DocumentBuilder` including JWT auth
2. Add `@ApiOperation`, `@ApiResponse`, `@ApiProperty` to all endpoints and DTOs
3. Enable the Swagger CLI plugin for auto-generation from class-validator
4. Set up URI-based versioning with v1 and v2 of the tasks endpoint
5. Create separate Swagger docs for each API version
6. Test the interactive Swagger UI — authenticate with JWT and execute requests
