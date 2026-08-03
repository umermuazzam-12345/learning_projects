# Chapter 1: Introduction & Setup

## What is NestJS?

NestJS is a progressive Node.js framework built with TypeScript. It uses Express (or Fastify) under the hood but adds an **opinionated architecture** inspired by Angular — modules, decorators, dependency injection, and a clear separation of concerns.

### Why NestJS over plain Express?

You already know Express is minimal and unopinionated. That's great for small projects, but as apps grow, every team invents their own folder structure, DI approach, and patterns. NestJS solves this:

| Express | NestJS |
|---------|--------|
| No enforced structure | Module-based architecture |
| Manual DI or none | Built-in IoC container |
| Middleware only | Guards, Interceptors, Pipes, Filters |
| No built-in validation | `class-validator` integration |
| No built-in docs | Swagger auto-generation |
| Manual testing setup | `@nestjs/testing` module |

### Under the Hood

NestJS doesn't replace Express — it wraps it. Every NestJS app is still an Express app (or Fastify). You can access the underlying Express instance anytime:

```typescript
const app = await NestFactory.create(AppModule);
const expressApp = app.getHttpAdapter().getInstance(); // raw Express app
```

---

## Installation & Project Setup

### Prerequisites

You already have Node.js installed. Just install the CLI:

```bash
npm i -g @nestjs/cli
```

### Create a New Project

```bash
nest new task-manager
```

Choose your package manager (npm/yarn/pnpm). The CLI scaffolds everything.

### Project Structure

```
task-manager/
├── src/
│   ├── app.controller.ts      # Handles incoming requests (like Express routes)
│   ├── app.controller.spec.ts  # Unit test for controller
│   ├── app.module.ts           # Root module — wires everything together
│   ├── app.service.ts          # Business logic (you'd put this in utils/helpers in Express)
│   └── main.ts                 # Entry point — bootstraps the app
├── test/
│   └── app.e2e-spec.ts        # End-to-end test
├── nest-cli.json               # CLI configuration
├── tsconfig.json               # TypeScript config
└── package.json
```

---

## Entry Point: main.ts

```typescript
// src/main.ts
import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  await app.listen(3000);
}
bootstrap();
```

**Express equivalent:**
```javascript
const express = require('express');
const app = express();
app.listen(3000);
```

The difference: NestJS boots from a **module** (`AppModule`), not by manually registering routes.

---

## The Root Module: app.module.ts

```typescript
// src/app.module.ts
import { Module } from '@nestjs/common';
import { AppController } from './app.controller';
import { AppService } from './app.service';

@Module({
  imports: [],        // Other modules this module depends on
  controllers: [AppController],  // Route handlers
  providers: [AppService],       // Services (injectable classes)
})
export class AppModule {}
```

The `@Module()` decorator is the glue. It tells NestJS:
- What controllers handle requests
- What providers (services) are available for injection
- What other modules to import

---

## Controller: app.controller.ts

```typescript
// src/app.controller.ts
import { Controller, Get } from '@nestjs/common';
import { AppService } from './app.service';

@Controller()
export class AppController {
  constructor(private readonly appService: AppService) {}

  @Get()
  getHello(): string {
    return this.appService.getHello();
  }
}
```

Notice: the service is injected via the **constructor**. You never do `new AppService()`. NestJS handles instantiation.

---

## Service: app.service.ts

```typescript
// src/app.service.ts
import { Injectable } from '@nestjs/common';

@Injectable()
export class AppService {
  getHello(): string {
    return 'Hello World!';
  }
}
```

`@Injectable()` marks this class as something NestJS can manage and inject.

---

## Running the App

```bash
# Development (watch mode)
npm run start:dev

# Production
npm run start:prod

# Debug mode
npm run start:debug
```

Visit `http://localhost:3000` — you'll see "Hello World!".

---

## NestJS CLI Commands You'll Use Daily

```bash
# Generate a module
nest g module users

# Generate a controller
nest g controller users

# Generate a service
nest g service users

# Generate a complete resource (module + controller + service + DTOs)
nest g resource users

# Generate with no test file
nest g service users --no-spec
```

The `nest g resource` command is the most powerful — it scaffolds everything including DTOs and CRUD boilerplate.

---

## TypeScript Decorators — Quick Primer

Since NestJS is decorator-heavy, here's what you need to know:

```typescript
// A decorator is just a function that modifies a class/method/property

// Class decorator
@Controller('users')   // sets route prefix to /users

// Method decorator
@Get(':id')            // maps to GET /users/:id

// Parameter decorator
findOne(@Param('id') id: string)  // extracts req.params.id

// Property decorator (used in DTOs)
@IsNotEmpty()
title: string;
```

If you've used Express middleware or route decorators in Python (Flask), same concept.

---

## Express vs NestJS Pattern Mapping

| Express Pattern | NestJS Equivalent |
|----------------|-------------------|
| `app.use(middleware)` | `consumer.apply(Middleware).forRoutes('*')` |
| `router.get('/path', handler)` | `@Get('path')` on a method |
| `req.body` | `@Body()` decorator |
| `req.params.id` | `@Param('id')` decorator |
| `req.query` | `@Query()` decorator |
| `res.status(201).json({})` | `@HttpCode(201)` + return object |
| Error middleware | Exception Filters |
| `passport.authenticate()` | Guards + Passport strategies |

---

## Exercise

1. Create a new NestJS project: `nest new task-manager`
2. Generate a resource: `nest g resource tasks`
3. Run the app and hit every generated endpoint with curl or Postman
4. Read every generated file and understand what each decorator does
5. Try accessing the raw Express `request` and `response` objects using `@Req()` and `@Res()`
