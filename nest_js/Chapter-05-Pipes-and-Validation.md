# Chapter 5: Pipes & Validation

## What Are Pipes?

Pipes run **before** a route handler. They do two things:
1. **Transformation** — convert input data (e.g., string to number)
2. **Validation** — check input and throw if invalid

In Express, you manually validate `req.body` or use middleware like `express-validator`. NestJS pipes formalize this.

---

## Built-in Pipes

NestJS ships with these pipes in `@nestjs/common`:

| Pipe | Purpose |
|------|---------|
| `ValidationPipe` | Validates DTOs using `class-validator` |
| `ParseIntPipe` | Converts string to integer, throws on failure |
| `ParseFloatPipe` | Converts string to float |
| `ParseBoolPipe` | Converts string to boolean |
| `ParseArrayPipe` | Converts string to array |
| `ParseUUIDPipe` | Validates UUID format |
| `ParseEnumPipe` | Validates against an enum |
| `DefaultValuePipe` | Sets default if value is undefined |

### Usage

```typescript
@Controller('tasks')
export class TasksController {

  // ParseIntPipe: /tasks/5 → id = 5 (number), /tasks/abc → 400 error
  @Get(':id')
  findOne(@Param('id', ParseIntPipe) id: number) {
    return this.tasksService.findOne(id);
  }

  // ParseUUIDPipe: validates UUID format
  @Get(':uuid')
  findByUuid(@Param('uuid', ParseUUIDPipe) uuid: string) {
    return this.tasksService.findByUuid(uuid);
  }

  // ParseBoolPipe: ?active=true → active = true
  @Get()
  findAll(@Query('active', ParseBoolPipe) active: boolean) {
    return this.tasksService.findAll(active);
  }

  // DefaultValuePipe: ?page → page = 1 (if not provided)
  @Get()
  findAllPaginated(
    @Query('page', new DefaultValuePipe(1), ParseIntPipe) page: number,
    @Query('limit', new DefaultValuePipe(10), ParseIntPipe) limit: number,
  ) {
    return this.tasksService.paginate(page, limit);
  }

  // ParseEnumPipe
  @Get('status/:status')
  findByStatus(
    @Param('status', new ParseEnumPipe(TaskStatus)) status: TaskStatus,
  ) {
    return this.tasksService.findByStatus(status);
  }
}
```

### Customizing Error Messages

```typescript
@Get(':id')
findOne(
  @Param('id', new ParseIntPipe({
    errorHttpStatusCode: HttpStatus.NOT_ACCEPTABLE,
    exceptionFactory: (error) => {
      throw new BadRequestException(`"${error}" is not a valid ID`);
    },
  }))
  id: number,
) {
  return this.tasksService.findOne(id);
}
```

---

## DTOs (Data Transfer Objects)

DTOs define the shape of data for each operation. They're plain TypeScript classes — not interfaces, because NestJS needs runtime metadata.

```typescript
// dto/create-task.dto.ts
export class CreateTaskDto {
  title: string;
  description: string;
  priority?: number;
}

// dto/update-task.dto.ts
export class UpdateTaskDto {
  title?: string;
  description?: string;
  status?: string;
}

// Usage in controller
@Post()
create(@Body() createTaskDto: CreateTaskDto) {
  return this.tasksService.create(createTaskDto);
}

@Patch(':id')
update(@Param('id') id: string, @Body() updateTaskDto: UpdateTaskDto) {
  return this.tasksService.update(id, updateTaskDto);
}
```

But DTOs alone don't validate anything. You need `class-validator`.

---

## Validation with class-validator

### Setup

```bash
npm i class-validator class-transformer
```

### Enable ValidationPipe Globally

```typescript
// main.ts
import { ValidationPipe } from '@nestjs/common';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);

  app.useGlobalPipes(new ValidationPipe({
    whitelist: true,            // Strip properties not in DTO
    forbidNonWhitelisted: true, // Throw error on extra properties
    transform: true,            // Auto-transform payloads to DTO instances
    transformOptions: {
      enableImplicitConversion: true, // Convert types (string → number)
    },
  }));

  await app.listen(3000);
}
```

### Validated DTOs

```typescript
import {
  IsNotEmpty, IsString, IsOptional, IsEnum,
  IsInt, Min, Max, MinLength, MaxLength,
  IsEmail, IsUrl, IsArray, ArrayMinSize,
  IsDate, IsBoolean, Matches, ValidateNested,
} from 'class-validator';
import { Type } from 'class-transformer';

export enum TaskStatus {
  OPEN = 'OPEN',
  IN_PROGRESS = 'IN_PROGRESS',
  DONE = 'DONE',
}

export enum TaskPriority {
  LOW = 'LOW',
  MEDIUM = 'MEDIUM',
  HIGH = 'HIGH',
}

// create-task.dto.ts
export class CreateTaskDto {
  @IsString()
  @IsNotEmpty()
  @MinLength(3)
  @MaxLength(100)
  title: string;

  @IsString()
  @IsOptional()
  @MaxLength(500)
  description?: string;

  @IsEnum(TaskPriority)
  @IsOptional()
  priority?: TaskPriority = TaskPriority.MEDIUM;

  @IsInt()
  @Min(1)
  @Max(100)
  @IsOptional()
  storyPoints?: number;

  @IsArray()
  @IsString({ each: true })  // each: true validates each item in array
  @IsOptional()
  tags?: string[];

  @IsDate()
  @Type(() => Date)  // Transform string to Date
  @IsOptional()
  dueDate?: Date;
}
```

Now if you send:
```json
POST /tasks
{
  "title": "ab",
  "priority": "INVALID",
  "storyPoints": 200
}
```

You get:
```json
{
  "statusCode": 400,
  "message": [
    "title must be longer than or equal to 3 characters",
    "priority must be one of the following values: LOW, MEDIUM, HIGH",
    "storyPoints must not be greater than 100"
  ],
  "error": "Bad Request"
}
```

---

## Update DTOs with PartialType

Instead of duplicating all properties as optional:

```typescript
import { PartialType } from '@nestjs/mapped-types';

// All properties from CreateTaskDto, but optional
export class UpdateTaskDto extends PartialType(CreateTaskDto) {}
```

Other mapped types:
```typescript
import { PickType, OmitType, IntersectionType } from '@nestjs/mapped-types';

// Only specific fields
export class UpdateTaskStatusDto extends PickType(CreateTaskDto, ['priority'] as const) {
  @IsEnum(TaskStatus)
  status: TaskStatus;
}

// All fields except some
export class TaskResponseDto extends OmitType(CreateTaskDto, ['storyPoints'] as const) {}

// Combine two DTOs
export class FullTaskDto extends IntersectionType(CreateTaskDto, AdditionalFieldsDto) {}
```

---

## Nested Object Validation

```typescript
class AddressDto {
  @IsString()
  @IsNotEmpty()
  street: string;

  @IsString()
  @IsNotEmpty()
  city: string;

  @IsString()
  @Matches(/^\d{5}$/, { message: 'zipCode must be 5 digits' })
  zipCode: string;
}

class CreateUserDto {
  @IsString()
  @IsNotEmpty()
  name: string;

  @IsEmail()
  email: string;

  // Nested validation requires @ValidateNested + @Type
  @ValidateNested()
  @Type(() => AddressDto)
  address: AddressDto;

  // Array of nested objects
  @ValidateNested({ each: true })
  @Type(() => AddressDto)
  @IsOptional()
  additionalAddresses?: AddressDto[];
}
```

---

## Custom Validators

```typescript
import {
  ValidatorConstraint, ValidatorConstraintInterface,
  ValidationArguments, registerDecorator,
} from 'class-validator';

// Custom validator: check if string doesn't contain profanity
@ValidatorConstraint({ async: false })
export class NoProfanityConstraint implements ValidatorConstraintInterface {
  private badWords = ['badword1', 'badword2'];

  validate(text: string, args: ValidationArguments) {
    return !this.badWords.some(word => text.toLowerCase().includes(word));
  }

  defaultMessage(args: ValidationArguments) {
    return `${args.property} contains inappropriate language`;
  }
}

// Decorator wrapper
export function NoProfanity() {
  return function (object: Object, propertyName: string) {
    registerDecorator({
      target: object.constructor,
      propertyName,
      validator: NoProfanityConstraint,
    });
  };
}

// Usage
export class CreateCommentDto {
  @IsString()
  @NoProfanity()
  content: string;
}
```

### Async Custom Validator (e.g., check DB uniqueness)

```typescript
@ValidatorConstraint({ async: true })
@Injectable()
export class IsEmailUniqueConstraint implements ValidatorConstraintInterface {
  constructor(private readonly usersService: UsersService) {}

  async validate(email: string) {
    const user = await this.usersService.findByEmail(email);
    return !user; // true = valid (email doesn't exist)
  }

  defaultMessage() {
    return 'Email $value already exists';
  }
}

// Register with NestJS DI
// In module:
@Module({
  providers: [IsEmailUniqueConstraint],
})

// Enable in main.ts:
app.useGlobalPipes(new ValidationPipe({
  // This is needed for DI in custom validators
}));
useContainer(app.select(AppModule), { fallbackOnErrors: true });
```

---

## Custom Pipes

### Transformation Pipe

```typescript
import { PipeTransform, Injectable, ArgumentMetadata } from '@nestjs/common';

// Trim and lowercase strings
@Injectable()
export class TrimPipe implements PipeTransform {
  transform(value: any, metadata: ArgumentMetadata) {
    if (typeof value === 'string') {
      return value.trim().toLowerCase();
    }
    if (typeof value === 'object' && value !== null) {
      // Recursively trim all string properties
      const trimmed = {};
      for (const [key, val] of Object.entries(value)) {
        trimmed[key] = typeof val === 'string' ? val.trim() : val;
      }
      return trimmed;
    }
    return value;
  }
}

// Usage
@Post()
create(@Body(new TrimPipe()) dto: CreateTaskDto) {
  return this.tasksService.create(dto);
}
```

### Validation Pipe

```typescript
@Injectable()
export class ParseTaskStatusPipe implements PipeTransform<string, TaskStatus> {
  readonly allowedStatuses = ['OPEN', 'IN_PROGRESS', 'DONE'];

  transform(value: string, metadata: ArgumentMetadata): TaskStatus {
    const status = value.toUpperCase();
    if (!this.allowedStatuses.includes(status)) {
      throw new BadRequestException(
        `"${value}" is not a valid status. Allowed: ${this.allowedStatuses.join(', ')}`,
      );
    }
    return status as TaskStatus;
  }
}

// Usage
@Patch(':id/status')
updateStatus(
  @Param('id', ParseIntPipe) id: number,
  @Body('status', ParseTaskStatusPipe) status: TaskStatus,
) {
  return this.tasksService.updateStatus(id, status);
}
```

---

## Pipe Binding Levels

```typescript
// 1. Parameter level — most granular
@Get(':id')
findOne(@Param('id', ParseIntPipe) id: number) {}

// 2. Method level
@Post()
@UsePipes(ValidationPipe)
create(@Body() dto: CreateTaskDto) {}

// 3. Controller level
@Controller('tasks')
@UsePipes(new ValidationPipe({ whitelist: true }))
export class TasksController {}

// 4. Global level (in main.ts) — recommended for ValidationPipe
app.useGlobalPipes(new ValidationPipe({ whitelist: true }));

// 5. Global via module (allows DI in the pipe)
@Module({
  providers: [
    {
      provide: APP_PIPE,
      useClass: ValidationPipe,
    },
  ],
})
export class AppModule {}
```

---

## Pipe Chaining

Multiple pipes execute left-to-right:

```typescript
@Get()
findAll(
  @Query('page', new DefaultValuePipe(1), ParseIntPipe) page: number,
  // 1. DefaultValuePipe: if undefined, set to 1
  // 2. ParseIntPipe: convert string '1' to number 1
) {}
```

---

## Complete Validated CRUD Example

```typescript
// dto/create-task.dto.ts
import { IsNotEmpty, IsString, IsEnum, IsOptional, MaxLength } from 'class-validator';

export class CreateTaskDto {
  @IsString()
  @IsNotEmpty()
  @MaxLength(200)
  title: string;

  @IsString()
  @IsOptional()
  description?: string;

  @IsEnum(TaskPriority)
  @IsOptional()
  priority?: TaskPriority;
}

// dto/update-task.dto.ts
import { PartialType } from '@nestjs/mapped-types';

export class UpdateTaskDto extends PartialType(CreateTaskDto) {}

// dto/task-filter.dto.ts
export class TaskFilterDto {
  @IsEnum(TaskStatus)
  @IsOptional()
  status?: TaskStatus;

  @IsString()
  @IsOptional()
  search?: string;

  @IsInt()
  @Min(1)
  @IsOptional()
  @Type(() => Number)
  page?: number = 1;

  @IsInt()
  @Min(1)
  @Max(100)
  @IsOptional()
  @Type(() => Number)
  limit?: number = 10;
}

// tasks.controller.ts
@Controller('tasks')
export class TasksController {
  constructor(private readonly tasksService: TasksService) {}

  @Get()
  findAll(@Query() filterDto: TaskFilterDto) {
    return this.tasksService.findAll(filterDto);
  }

  @Get(':id')
  findOne(@Param('id', ParseIntPipe) id: number) {
    return this.tasksService.findOne(id);
  }

  @Post()
  create(@Body() createTaskDto: CreateTaskDto) {
    return this.tasksService.create(createTaskDto);
  }

  @Patch(':id')
  update(
    @Param('id', ParseIntPipe) id: number,
    @Body() updateTaskDto: UpdateTaskDto,
  ) {
    return this.tasksService.update(id, updateTaskDto);
  }

  @Delete(':id')
  @HttpCode(204)
  remove(@Param('id', ParseIntPipe) id: number) {
    return this.tasksService.remove(id);
  }
}
```

---

## Exercise

1. Enable `ValidationPipe` globally with `whitelist` and `transform`
2. Create `CreateTaskDto` and `UpdateTaskDto` (using `PartialType`) with full validation
3. Create a `TaskFilterDto` for query parameters with defaults
4. Build a custom `TrimPipe` that trims all string fields in the body
5. Build a custom `ParseTaskStatusPipe` that validates against allowed statuses
6. Test validation errors — send malformed data and verify the error responses
