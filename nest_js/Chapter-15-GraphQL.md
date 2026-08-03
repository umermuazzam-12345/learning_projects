# Chapter 15: GraphQL

## Overview

NestJS supports GraphQL via two approaches:
- **Code-first:** Define schema using TypeScript decorators (recommended for NestJS)
- **Schema-first:** Write `.graphql` files, generate TypeScript types

---

## Setup (Code-First)

```bash
npm i @nestjs/graphql @nestjs/apollo @apollo/server graphql
```

```typescript
// app.module.ts
import { GraphQLModule } from '@nestjs/graphql';
import { ApolloDriver, ApolloDriverConfig } from '@nestjs/apollo';
import { join } from 'path';

@Module({
  imports: [
    GraphQLModule.forRoot<ApolloDriverConfig>({
      driver: ApolloDriver,
      autoSchemaFile: join(process.cwd(), 'src/schema.gql'), // Auto-generate schema
      sortSchema: true,
      playground: true, // GraphQL Playground at /graphql
    }),
    TasksModule,
    UsersModule,
  ],
})
export class AppModule {}
```

---

## Object Types (Models)

```typescript
// tasks/models/task.model.ts
import { ObjectType, Field, Int, ID, registerEnumType } from '@nestjs/graphql';

export enum TaskStatus {
  OPEN = 'OPEN',
  IN_PROGRESS = 'IN_PROGRESS',
  DONE = 'DONE',
}

registerEnumType(TaskStatus, { name: 'TaskStatus' });

@ObjectType()
export class TaskType {
  @Field(() => ID)
  id: number;

  @Field()
  title: string;

  @Field({ nullable: true })
  description?: string;

  @Field(() => TaskStatus)
  status: TaskStatus;

  @Field(() => UserType)
  user: UserType;

  @Field()
  createdAt: Date;
}

// users/models/user.model.ts
@ObjectType()
export class UserType {
  @Field(() => ID)
  id: number;

  @Field()
  email: string;

  @Field()
  username: string;

  @Field(() => [TaskType], { nullable: true })
  tasks?: TaskType[];
}
```

---

## Input Types (DTOs for GraphQL)

```typescript
// tasks/dto/create-task.input.ts
import { InputType, Field } from '@nestjs/graphql';
import { IsNotEmpty, IsString, IsOptional, IsEnum } from 'class-validator';

@InputType()
export class CreateTaskInput {
  @Field()
  @IsString()
  @IsNotEmpty()
  title: string;

  @Field({ nullable: true })
  @IsString()
  @IsOptional()
  description?: string;

  @Field(() => TaskStatus, { nullable: true, defaultValue: TaskStatus.OPEN })
  @IsEnum(TaskStatus)
  @IsOptional()
  status?: TaskStatus;
}

@InputType()
export class UpdateTaskInput {
  @Field({ nullable: true })
  @IsString()
  @IsOptional()
  title?: string;

  @Field({ nullable: true })
  @IsString()
  @IsOptional()
  description?: string;

  @Field(() => TaskStatus, { nullable: true })
  @IsEnum(TaskStatus)
  @IsOptional()
  status?: TaskStatus;
}
```

---

## Resolvers (Like Controllers, but for GraphQL)

```typescript
// tasks/tasks.resolver.ts
import { Resolver, Query, Mutation, Args, Int, ResolveField, Parent } from '@nestjs/graphql';

@Resolver(() => TaskType)
export class TasksResolver {
  constructor(
    private readonly tasksService: TasksService,
    private readonly usersService: UsersService,
  ) {}

  // Query: get all tasks
  @Query(() => [TaskType], { name: 'tasks' })
  findAll(
    @Args('status', { type: () => TaskStatus, nullable: true }) status?: TaskStatus,
  ) {
    return this.tasksService.findAll(status);
  }

  // Query: get single task
  @Query(() => TaskType, { name: 'task' })
  findOne(@Args('id', { type: () => Int }) id: number) {
    return this.tasksService.findOne(id);
  }

  // Mutation: create task
  @Mutation(() => TaskType)
  createTask(@Args('input') input: CreateTaskInput) {
    return this.tasksService.create(input);
  }

  // Mutation: update task
  @Mutation(() => TaskType)
  updateTask(
    @Args('id', { type: () => Int }) id: number,
    @Args('input') input: UpdateTaskInput,
  ) {
    return this.tasksService.update(id, input);
  }

  // Mutation: delete task
  @Mutation(() => Boolean)
  removeTask(@Args('id', { type: () => Int }) id: number) {
    return this.tasksService.remove(id);
  }

  // Field Resolver: resolve 'user' field on Task
  @ResolveField(() => UserType)
  user(@Parent() task: Task) {
    return this.usersService.findOne(task.userId);
  }
}
```

---

## Example Queries

```graphql
# Query all tasks
query {
  tasks(status: OPEN) {
    id
    title
    status
    user {
      username
      email
    }
  }
}

# Query single task
query {
  task(id: 1) {
    id
    title
    description
    status
    createdAt
  }
}

# Create task
mutation {
  createTask(input: {
    title: "Learn GraphQL"
    description: "Complete Chapter 15"
  }) {
    id
    title
    status
  }
}

# Update task
mutation {
  updateTask(id: 1, input: { status: DONE }) {
    id
    status
  }
}
```

---

## Authentication with GraphQL

```typescript
// GraphQL context — extract user from request
GraphQLModule.forRoot<ApolloDriverConfig>({
  driver: ApolloDriver,
  autoSchemaFile: true,
  context: ({ req }) => ({ req }),  // Pass request to context
}),

// Use existing guards
@Resolver(() => TaskType)
@UseGuards(JwtAuthGuard)
export class TasksResolver {
  @Query(() => [TaskType])
  myTasks(@CurrentUser('id') userId: number) {
    return this.tasksService.findByUser(userId);
  }

  @Mutation(() => TaskType)
  @Roles(UserRole.ADMIN)
  @UseGuards(RolesGuard)
  removeTask(@Args('id', { type: () => Int }) id: number) {
    return this.tasksService.remove(id);
  }
}
```

---

## Subscriptions (Real-time GraphQL)

```bash
npm i graphql-subscriptions
```

```typescript
import { PubSub } from 'graphql-subscriptions';

const pubSub = new PubSub();

@Resolver(() => TaskType)
export class TasksResolver {
  @Mutation(() => TaskType)
  async createTask(@Args('input') input: CreateTaskInput) {
    const task = await this.tasksService.create(input);

    // Publish event
    pubSub.publish('taskCreated', { taskCreated: task });

    return task;
  }

  // Clients subscribe to real-time updates
  @Subscription(() => TaskType)
  taskCreated() {
    return pubSub.asyncIterableIterator('taskCreated');
  }

  @Subscription(() => TaskType, {
    // Filter: only receive updates for tasks you own
    filter: (payload, variables) => {
      return payload.taskUpdated.userId === variables.userId;
    },
  })
  taskUpdated(@Args('userId', { type: () => Int }) userId: number) {
    return pubSub.asyncIterableIterator('taskUpdated');
  }
}

// Enable subscriptions in module config
GraphQLModule.forRoot<ApolloDriverConfig>({
  driver: ApolloDriver,
  autoSchemaFile: true,
  subscriptions: {
    'graphql-ws': true,
  },
}),
```

---

## Pagination

```typescript
@ObjectType()
export class PaginatedTasks {
  @Field(() => [TaskType])
  items: TaskType[];

  @Field(() => Int)
  total: number;

  @Field()
  hasMore: boolean;
}

@Resolver(() => TaskType)
export class TasksResolver {
  @Query(() => PaginatedTasks)
  async tasks(
    @Args('page', { type: () => Int, defaultValue: 1 }) page: number,
    @Args('limit', { type: () => Int, defaultValue: 10 }) limit: number,
  ): Promise<PaginatedTasks> {
    const [items, total] = await this.tasksService.findAndCount(page, limit);
    return {
      items,
      total,
      hasMore: page * limit < total,
    };
  }
}
```

---

## Module Setup

```typescript
@Module({
  imports: [TypeOrmModule.forFeature([Task])],
  providers: [TasksResolver, TasksService],
})
export class TasksModule {}
```

---

## REST + GraphQL Together

You can have both in the same app — just register both controllers and resolvers:

```typescript
@Module({
  imports: [TypeOrmModule.forFeature([Task])],
  controllers: [TasksController],  // REST
  providers: [TasksResolver, TasksService],  // GraphQL + shared service
})
export class TasksModule {}
```

---

## Exercise

1. Set up GraphQL with code-first approach and Apollo
2. Create object types for Task and User
3. Create a `TasksResolver` with queries (findAll, findOne) and mutations (create, update, delete)
4. Add field resolvers for relations (task.user)
5. Add authentication to resolvers using existing JWT guards
6. Implement subscriptions for real-time task updates
7. Test queries in GraphQL Playground at `/graphql`
