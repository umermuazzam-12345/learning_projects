# Chapter 11: Testing

## Testing in NestJS

NestJS has first-class testing support built on Jest. The `@nestjs/testing` package lets you create isolated module environments where you can mock dependencies — this is where DI really pays off.

---

## Setup

NestJS projects come pre-configured with Jest. Key files:

```
package.json          # Jest config
test/jest-e2e.json    # E2E test config
*.spec.ts             # Unit tests (co-located with source)
test/*.e2e-spec.ts    # E2E tests
```

```bash
# Run unit tests
npm run test

# Run with watch mode
npm run test:watch

# Run with coverage
npm run test:cov

# Run e2e tests
npm run test:e2e
```

---

## Unit Testing Services

The key: use `Test.createTestingModule()` to create a module with mocked dependencies.

```typescript
// tasks.service.spec.ts
import { Test, TestingModule } from '@nestjs/testing';
import { getRepositoryToken } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { TasksService } from './tasks.service';
import { Task, TaskStatus } from './entities/task.entity';
import { NotFoundException } from '@nestjs/common';

// Type helper for mocking repositories
type MockRepository<T = any> = Partial<Record<keyof Repository<T>, jest.Mock>>;

const createMockRepository = <T = any>(): MockRepository<T> => ({
  find: jest.fn(),
  findOne: jest.fn(),
  create: jest.fn(),
  save: jest.fn(),
  update: jest.fn(),
  delete: jest.fn(),
  createQueryBuilder: jest.fn(),
});

describe('TasksService', () => {
  let service: TasksService;
  let taskRepo: MockRepository<Task>;

  beforeEach(async () => {
    const module: TestingModule = await Test.createTestingModule({
      providers: [
        TasksService,
        {
          provide: getRepositoryToken(Task),
          useValue: createMockRepository(),
        },
      ],
    }).compile();

    service = module.get<TasksService>(TasksService);
    taskRepo = module.get<MockRepository<Task>>(getRepositoryToken(Task));
  });

  it('should be defined', () => {
    expect(service).toBeDefined();
  });

  describe('findOne', () => {
    it('should return a task', async () => {
      const expectedTask = { id: 1, title: 'Test', status: TaskStatus.OPEN };
      taskRepo.findOne.mockResolvedValue(expectedTask);

      const result = await service.findOne(1);
      expect(result).toEqual(expectedTask);
      expect(taskRepo.findOne).toHaveBeenCalledWith({
        where: { id: 1 },
        relations: ['user'],
      });
    });

    it('should throw NotFoundException if task not found', async () => {
      taskRepo.findOne.mockResolvedValue(null);

      await expect(service.findOne(999)).rejects.toThrow(NotFoundException);
    });
  });

  describe('create', () => {
    it('should create and return a task', async () => {
      const dto = { title: 'New Task', description: 'Test' };
      const userId = 1;
      const createdTask = { id: 1, ...dto, status: TaskStatus.OPEN, userId };

      taskRepo.create.mockReturnValue(createdTask);
      taskRepo.save.mockResolvedValue(createdTask);

      const result = await service.create(dto, userId);
      expect(result).toEqual(createdTask);
      expect(taskRepo.create).toHaveBeenCalledWith({ ...dto, userId });
      expect(taskRepo.save).toHaveBeenCalledWith(createdTask);
    });
  });

  describe('remove', () => {
    it('should delete a task', async () => {
      taskRepo.delete.mockResolvedValue({ affected: 1 });

      await expect(service.remove(1)).resolves.not.toThrow();
      expect(taskRepo.delete).toHaveBeenCalledWith(1);
    });

    it('should throw if task not found', async () => {
      taskRepo.delete.mockResolvedValue({ affected: 0 });

      await expect(service.remove(999)).rejects.toThrow(NotFoundException);
    });
  });
});
```

---

## Unit Testing Controllers

```typescript
// tasks.controller.spec.ts
describe('TasksController', () => {
  let controller: TasksController;
  let service: TasksService;

  const mockTasksService = {
    findAll: jest.fn(),
    findOne: jest.fn(),
    create: jest.fn(),
    update: jest.fn(),
    remove: jest.fn(),
  };

  beforeEach(async () => {
    const module: TestingModule = await Test.createTestingModule({
      controllers: [TasksController],
      providers: [
        { provide: TasksService, useValue: mockTasksService },
      ],
    }).compile();

    controller = module.get<TasksController>(TasksController);
    service = module.get<TasksService>(TasksService);
  });

  afterEach(() => {
    jest.clearAllMocks();
  });

  describe('findAll', () => {
    it('should return an array of tasks', async () => {
      const tasks = [{ id: 1, title: 'Test' }];
      mockTasksService.findAll.mockResolvedValue(tasks);

      const result = await controller.findAll({});
      expect(result).toEqual(tasks);
      expect(mockTasksService.findAll).toHaveBeenCalled();
    });
  });

  describe('create', () => {
    it('should create a task', async () => {
      const dto = { title: 'New Task', description: 'desc' };
      const expectedTask = { id: 1, ...dto, status: 'OPEN' };
      mockTasksService.create.mockResolvedValue(expectedTask);

      const result = await controller.create(dto, 1);
      expect(result).toEqual(expectedTask);
      expect(mockTasksService.create).toHaveBeenCalledWith(dto, 1);
    });
  });
});
```

---

## Testing Guards

```typescript
// guards/roles.guard.spec.ts
describe('RolesGuard', () => {
  let guard: RolesGuard;
  let reflector: Reflector;

  beforeEach(async () => {
    const module = await Test.createTestingModule({
      providers: [RolesGuard, Reflector],
    }).compile();

    guard = module.get<RolesGuard>(RolesGuard);
    reflector = module.get<Reflector>(Reflector);
  });

  it('should return true if no roles are required', () => {
    jest.spyOn(reflector, 'getAllAndOverride').mockReturnValue(undefined);
    const context = createMockExecutionContext();

    expect(guard.canActivate(context)).toBe(true);
  });

  it('should return true if user has required role', () => {
    jest.spyOn(reflector, 'getAllAndOverride').mockReturnValue(['admin']);
    const context = createMockExecutionContext({ user: { role: 'admin' } });

    expect(guard.canActivate(context)).toBe(true);
  });

  it('should return false if user lacks required role', () => {
    jest.spyOn(reflector, 'getAllAndOverride').mockReturnValue(['admin']);
    const context = createMockExecutionContext({ user: { role: 'user' } });

    expect(guard.canActivate(context)).toBe(false);
  });
});

// Helper to create mock ExecutionContext
function createMockExecutionContext(request: any = {}): ExecutionContext {
  return {
    switchToHttp: () => ({
      getRequest: () => request,
    }),
    getHandler: () => jest.fn(),
    getClass: () => jest.fn(),
  } as any;
}
```

---

## Testing Pipes

```typescript
describe('ParseTaskStatusPipe', () => {
  let pipe: ParseTaskStatusPipe;

  beforeEach(() => {
    pipe = new ParseTaskStatusPipe();
  });

  it('should pass through valid status', () => {
    expect(pipe.transform('OPEN', {} as any)).toBe('OPEN');
    expect(pipe.transform('in_progress', {} as any)).toBe('IN_PROGRESS');
  });

  it('should throw on invalid status', () => {
    expect(() => pipe.transform('INVALID', {} as any))
      .toThrow(BadRequestException);
  });
});
```

---

## Testing Interceptors

```typescript
describe('TransformInterceptor', () => {
  let interceptor: TransformInterceptor;

  beforeEach(() => {
    interceptor = new TransformInterceptor();
  });

  it('should wrap response in data envelope', (done) => {
    const context = {
      switchToHttp: () => ({
        getResponse: () => ({ statusCode: 200 }),
      }),
    } as ExecutionContext;

    const next: CallHandler = {
      handle: () => of({ id: 1, title: 'Test' }),
    };

    interceptor.intercept(context, next).subscribe(result => {
      expect(result).toEqual({
        data: { id: 1, title: 'Test' },
        statusCode: 200,
        timestamp: expect.any(String),
      });
      done();
    });
  });
});
```

---

## E2E (End-to-End) Testing

E2E tests hit actual HTTP endpoints, testing the full pipeline.

```typescript
// test/tasks.e2e-spec.ts
import { Test, TestingModule } from '@nestjs/testing';
import { INestApplication, ValidationPipe } from '@nestjs/common';
import * as request from 'supertest';
import { AppModule } from '../src/app.module';

describe('TasksController (e2e)', () => {
  let app: INestApplication;
  let accessToken: string;

  beforeAll(async () => {
    const moduleFixture: TestingModule = await Test.createTestingModule({
      imports: [AppModule],
    }).compile();

    app = moduleFixture.createNestApplication();
    app.useGlobalPipes(new ValidationPipe({
      whitelist: true,
      transform: true,
    }));
    await app.init();

    // Register and login to get token
    await request(app.getHttpServer())
      .post('/auth/register')
      .send({
        email: 'test@example.com',
        username: 'testuser',
        password: 'password123',
      });

    const loginResponse = await request(app.getHttpServer())
      .post('/auth/login')
      .send({
        email: 'test@example.com',
        password: 'password123',
      });

    accessToken = loginResponse.body.accessToken;
  });

  afterAll(async () => {
    await app.close();
  });

  describe('POST /tasks', () => {
    it('should create a task', () => {
      return request(app.getHttpServer())
        .post('/tasks')
        .set('Authorization', `Bearer ${accessToken}`)
        .send({ title: 'E2E Test Task', description: 'Testing' })
        .expect(201)
        .expect(res => {
          expect(res.body).toHaveProperty('id');
          expect(res.body.title).toBe('E2E Test Task');
          expect(res.body.status).toBe('OPEN');
        });
    });

    it('should fail with invalid data', () => {
      return request(app.getHttpServer())
        .post('/tasks')
        .set('Authorization', `Bearer ${accessToken}`)
        .send({ title: '' }) // empty title
        .expect(400);
    });

    it('should fail without auth', () => {
      return request(app.getHttpServer())
        .post('/tasks')
        .send({ title: 'No Auth' })
        .expect(401);
    });
  });

  describe('GET /tasks', () => {
    it('should return tasks', () => {
      return request(app.getHttpServer())
        .get('/tasks')
        .set('Authorization', `Bearer ${accessToken}`)
        .expect(200)
        .expect(res => {
          expect(Array.isArray(res.body)).toBe(true);
        });
    });
  });

  describe('GET /tasks/:id', () => {
    it('should return 404 for non-existent task', () => {
      return request(app.getHttpServer())
        .get('/tasks/99999')
        .set('Authorization', `Bearer ${accessToken}`)
        .expect(404);
    });
  });
});
```

### E2E with Test Database

```typescript
// test/test-utils.ts
import { TypeOrmModule } from '@nestjs/typeorm';

export const TestDatabaseModule = TypeOrmModule.forRoot({
  type: 'postgres',
  host: 'localhost',
  port: 5432,
  username: 'postgres',
  password: 'password',
  database: 'taskmanager_test', // Separate test database
  autoLoadEntities: true,
  synchronize: true,  // OK for test DB
  dropSchema: true,   // Clean slate each run
});

// In e2e test:
const moduleFixture = await Test.createTestingModule({
  imports: [
    TestDatabaseModule,
    // ... other modules (but NOT AppModule if it has its own DB config)
    TasksModule,
    AuthModule,
  ],
}).compile();
```

---

## Testing Auth Service

```typescript
describe('AuthService', () => {
  let authService: AuthService;
  let usersService: UsersService;
  let jwtService: JwtService;

  const mockUsersService = {
    findByEmail: jest.fn(),
    create: jest.fn(),
    updateRefreshToken: jest.fn(),
  };

  const mockJwtService = {
    signAsync: jest.fn().mockResolvedValue('mock-token'),
  };

  beforeEach(async () => {
    const module = await Test.createTestingModule({
      providers: [
        AuthService,
        { provide: UsersService, useValue: mockUsersService },
        { provide: JwtService, useValue: mockJwtService },
        { provide: ConfigService, useValue: { get: jest.fn().mockReturnValue('secret') } },
      ],
    }).compile();

    authService = module.get(AuthService);
    usersService = module.get(UsersService);
  });

  describe('validateUser', () => {
    it('should return user without password on valid credentials', async () => {
      const user = {
        id: 1,
        email: 'test@test.com',
        password: await bcrypt.hash('password', 10),
      };
      mockUsersService.findByEmail.mockResolvedValue(user);

      const result = await authService.validateUser('test@test.com', 'password');
      expect(result).not.toHaveProperty('password');
      expect(result.email).toBe('test@test.com');
    });

    it('should throw on invalid credentials', async () => {
      mockUsersService.findByEmail.mockResolvedValue(null);

      await expect(
        authService.validateUser('wrong@test.com', 'password'),
      ).rejects.toThrow(UnauthorizedException);
    });
  });
});
```

---

## Test Coverage Best Practices

1. **Unit test services** — mock repositories, test business logic
2. **Unit test guards and pipes** — they're simple pure functions
3. **E2E test the full API** — register, login, CRUD, error cases
4. **Don't test NestJS internals** — trust the framework
5. **Test edge cases** — not found, duplicate, invalid input
6. **Use factories for test data** — don't repeat object creation

```typescript
// test/factories/task.factory.ts
export const createTestTask = (overrides: Partial<Task> = {}): Task => ({
  id: 1,
  title: 'Test Task',
  description: 'Test Description',
  status: TaskStatus.OPEN,
  userId: 1,
  createdAt: new Date(),
  updatedAt: new Date(),
  ...overrides,
});
```

---

## Exercise

1. Write unit tests for `TasksService` — test findAll, findOne, create, update, remove
2. Write unit tests for `TasksController` with mocked service
3. Write tests for `RolesGuard` and `ParseTaskStatusPipe`
4. Write e2e tests for the auth flow: register → login → protected route
5. Write e2e tests for tasks CRUD with authentication
6. Achieve >80% test coverage
