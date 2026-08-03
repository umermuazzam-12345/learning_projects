# Chapter 8: Database Integration

## Overview

You know MongoDB/Mongoose. NestJS supports it natively, but most NestJS jobs expect **SQL + TypeORM or Prisma**. This chapter covers all three:

1. **TypeORM** (most common in NestJS ecosystem)
2. **Prisma** (modern, type-safe, growing fast)
3. **Mongoose** (your comfort zone — quick reference)

---

## Option 1: TypeORM with PostgreSQL

### Setup

```bash
npm i @nestjs/typeorm typeorm pg
```

### Configuration

```typescript
// app.module.ts
import { TypeOrmModule } from '@nestjs/typeorm';

@Module({
  imports: [
    TypeOrmModule.forRoot({
      type: 'postgres',
      host: 'localhost',
      port: 5432,
      username: 'postgres',
      password: 'password',
      database: 'taskmanager',
      autoLoadEntities: true,  // Auto-register entities from forFeature()
      synchronize: true,       // Auto-create tables (DEV ONLY — never in production)
    }),
    TasksModule,
    UsersModule,
  ],
})
export class AppModule {}
```

### Defining Entities

Entities are the TypeORM equivalent of Mongoose schemas:

```typescript
// entities/task.entity.ts
import {
  Entity, PrimaryGeneratedColumn, Column, CreateDateColumn,
  UpdateDateColumn, ManyToOne, JoinColumn,
} from 'typeorm';

export enum TaskStatus {
  OPEN = 'OPEN',
  IN_PROGRESS = 'IN_PROGRESS',
  DONE = 'DONE',
}

@Entity('tasks')  // table name
export class Task {
  @PrimaryGeneratedColumn()
  id: number;

  @Column({ length: 200 })
  title: string;

  @Column({ type: 'text', nullable: true })
  description: string;

  @Column({
    type: 'enum',
    enum: TaskStatus,
    default: TaskStatus.OPEN,
  })
  status: TaskStatus;

  @Column({ default: false })
  isArchived: boolean;

  @ManyToOne(() => User, user => user.tasks, { eager: false })
  @JoinColumn({ name: 'userId' })
  user: User;

  @Column()
  userId: number;

  @CreateDateColumn()
  createdAt: Date;

  @UpdateDateColumn()
  updatedAt: Date;
}
```

```typescript
// entities/user.entity.ts
import { Entity, PrimaryGeneratedColumn, Column, OneToMany } from 'typeorm';

@Entity('users')
export class User {
  @PrimaryGeneratedColumn()
  id: number;

  @Column({ unique: true })
  email: string;

  @Column()
  username: string;

  @Column({ select: false }) // Excluded from queries by default
  password: string;

  @OneToMany(() => Task, task => task.user)
  tasks: Task[];

  @CreateDateColumn()
  createdAt: Date;
}
```

### Registering Entities in Feature Module

```typescript
// tasks.module.ts
import { TypeOrmModule } from '@nestjs/typeorm';
import { Task } from './entities/task.entity';

@Module({
  imports: [
    TypeOrmModule.forFeature([Task]),  // Register Task repository
  ],
  controllers: [TasksController],
  providers: [TasksService],
})
export class TasksModule {}
```

### Using the Repository

```typescript
// tasks.service.ts
import { Injectable, NotFoundException } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { Task, TaskStatus } from './entities/task.entity';

@Injectable()
export class TasksService {
  constructor(
    @InjectRepository(Task)
    private readonly taskRepo: Repository<Task>,
  ) {}

  // Find all with filtering
  async findAll(filterDto: TaskFilterDto): Promise<Task[]> {
    const { status, search, page = 1, limit = 10 } = filterDto;

    const query = this.taskRepo.createQueryBuilder('task');

    if (status) {
      query.andWhere('task.status = :status', { status });
    }

    if (search) {
      query.andWhere(
        '(LOWER(task.title) LIKE :search OR LOWER(task.description) LIKE :search)',
        { search: `%${search.toLowerCase()}%` },
      );
    }

    query
      .orderBy('task.createdAt', 'DESC')
      .skip((page - 1) * limit)
      .take(limit);

    return query.getMany();
  }

  // Find one
  async findOne(id: number): Promise<Task> {
    const task = await this.taskRepo.findOne({
      where: { id },
      relations: ['user'], // Load the related user
    });

    if (!task) {
      throw new NotFoundException(`Task #${id} not found`);
    }
    return task;
  }

  // Create
  async create(dto: CreateTaskDto, userId: number): Promise<Task> {
    const task = this.taskRepo.create({
      ...dto,
      userId,
    });
    return this.taskRepo.save(task);
  }

  // Update
  async update(id: number, dto: UpdateTaskDto): Promise<Task> {
    const task = await this.findOne(id); // throws if not found
    Object.assign(task, dto);
    return this.taskRepo.save(task);
  }

  // Delete
  async remove(id: number): Promise<void> {
    const result = await this.taskRepo.delete(id);
    if (result.affected === 0) {
      throw new NotFoundException(`Task #${id} not found`);
    }
  }

  // Soft delete (sets deletedAt instead of removing)
  async softRemove(id: number): Promise<void> {
    await this.taskRepo.softDelete(id);
  }

  // Count tasks by status
  async countByStatus(): Promise<Record<string, number>> {
    const counts = await this.taskRepo
      .createQueryBuilder('task')
      .select('task.status', 'status')
      .addSelect('COUNT(*)', 'count')
      .groupBy('task.status')
      .getRawMany();

    return counts.reduce((acc, { status, count }) => {
      acc[status] = parseInt(count);
      return acc;
    }, {});
  }
}
```

### Relations

```typescript
// Many-to-Many example: Tasks ↔ Tags
@Entity('tags')
export class Tag {
  @PrimaryGeneratedColumn()
  id: number;

  @Column({ unique: true })
  name: string;

  @ManyToMany(() => Task, task => task.tags)
  tasks: Task[];
}

// In Task entity, add:
@ManyToMany(() => Tag, tag => tag.tasks, { eager: true })
@JoinTable()  // Owner side — creates the join table
tags: Tag[];

// Loading relations
const task = await this.taskRepo.findOne({
  where: { id },
  relations: ['user', 'tags'],
});

// Or with QueryBuilder
const tasks = await this.taskRepo
  .createQueryBuilder('task')
  .leftJoinAndSelect('task.user', 'user')
  .leftJoinAndSelect('task.tags', 'tag')
  .where('task.id = :id', { id })
  .getOne();
```

### Migrations

**Never use `synchronize: true` in production.** Use migrations:

```bash
# In package.json, add:
# "typeorm": "ts-node -r tsconfig-paths/register ./node_modules/typeorm/cli.js"

# Generate a migration from entity changes
npx typeorm migration:generate src/migrations/CreateTasksTable -d src/data-source.ts

# Run migrations
npx typeorm migration:run -d src/data-source.ts

# Revert last migration
npx typeorm migration:revert -d src/data-source.ts
```

```typescript
// src/data-source.ts (for CLI)
import { DataSource } from 'typeorm';

export default new DataSource({
  type: 'postgres',
  host: 'localhost',
  port: 5432,
  username: 'postgres',
  password: 'password',
  database: 'taskmanager',
  entities: ['src/**/*.entity.ts'],
  migrations: ['src/migrations/*.ts'],
});
```

### Transactions

```typescript
@Injectable()
export class TasksService {
  constructor(private readonly dataSource: DataSource) {}

  async createWithTags(dto: CreateTaskDto, tagNames: string[]) {
    const queryRunner = this.dataSource.createQueryRunner();
    await queryRunner.connect();
    await queryRunner.startTransaction();

    try {
      const task = queryRunner.manager.create(Task, dto);
      await queryRunner.manager.save(task);

      for (const name of tagNames) {
        let tag = await queryRunner.manager.findOne(Tag, { where: { name } });
        if (!tag) {
          tag = queryRunner.manager.create(Tag, { name });
          await queryRunner.manager.save(tag);
        }
        task.tags = [...(task.tags || []), tag];
      }

      await queryRunner.manager.save(task);
      await queryRunner.commitTransaction();
      return task;
    } catch (err) {
      await queryRunner.rollbackTransaction();
      throw err;
    } finally {
      await queryRunner.release();
    }
  }
}
```

---

## Option 2: Prisma

### Setup

```bash
npm i prisma @prisma/client
npx prisma init
```

### Schema Definition

```prisma
// prisma/schema.prisma
generator client {
  provider = "prisma-client-js"
}

datasource db {
  provider = "postgresql"
  url      = env("DATABASE_URL")
}

enum TaskStatus {
  OPEN
  IN_PROGRESS
  DONE
}

model User {
  id        Int      @id @default(autoincrement())
  email     String   @unique
  username  String
  password  String
  tasks     Task[]
  createdAt DateTime @default(now())
  updatedAt DateTime @updatedAt
}

model Task {
  id          Int        @id @default(autoincrement())
  title       String     @db.VarChar(200)
  description String?
  status      TaskStatus @default(OPEN)
  user        User       @relation(fields: [userId], references: [id])
  userId      Int
  tags        Tag[]
  createdAt   DateTime   @default(now())
  updatedAt   DateTime   @updatedAt
}

model Tag {
  id    Int    @id @default(autoincrement())
  name  String @unique
  tasks Task[]
}
```

### Prisma Service

```typescript
// prisma/prisma.service.ts
import { Injectable, OnModuleInit, OnModuleDestroy } from '@nestjs/common';
import { PrismaClient } from '@prisma/client';

@Injectable()
export class PrismaService extends PrismaClient implements OnModuleInit, OnModuleDestroy {
  async onModuleInit() {
    await this.$connect();
  }

  async onModuleDestroy() {
    await this.$disconnect();
  }
}

// prisma/prisma.module.ts
@Global()
@Module({
  providers: [PrismaService],
  exports: [PrismaService],
})
export class PrismaModule {}
```

### Using Prisma in a Service

```typescript
@Injectable()
export class TasksService {
  constructor(private readonly prisma: PrismaService) {}

  async findAll(filterDto: TaskFilterDto) {
    const { status, search, page = 1, limit = 10 } = filterDto;

    return this.prisma.task.findMany({
      where: {
        ...(status && { status }),
        ...(search && {
          OR: [
            { title: { contains: search, mode: 'insensitive' } },
            { description: { contains: search, mode: 'insensitive' } },
          ],
        }),
      },
      include: { user: true, tags: true },
      orderBy: { createdAt: 'desc' },
      skip: (page - 1) * limit,
      take: limit,
    });
  }

  async findOne(id: number) {
    const task = await this.prisma.task.findUnique({
      where: { id },
      include: { user: true, tags: true },
    });
    if (!task) throw new NotFoundException(`Task #${id} not found`);
    return task;
  }

  async create(dto: CreateTaskDto, userId: number) {
    return this.prisma.task.create({
      data: {
        title: dto.title,
        description: dto.description,
        user: { connect: { id: userId } },
        tags: dto.tagIds
          ? { connect: dto.tagIds.map(id => ({ id })) }
          : undefined,
      },
      include: { tags: true },
    });
  }

  async update(id: number, dto: UpdateTaskDto) {
    return this.prisma.task.update({
      where: { id },
      data: dto,
    });
  }

  async remove(id: number) {
    return this.prisma.task.delete({ where: { id } });
  }
}
```

### Prisma Migrations

```bash
# Create migration
npx prisma migrate dev --name create-tasks-table

# Apply in production
npx prisma migrate deploy

# Reset database
npx prisma migrate reset

# Open Prisma Studio (GUI)
npx prisma studio
```

---

## Option 3: Mongoose (Quick Reference)

Since you already know Mongoose:

```bash
npm i @nestjs/mongoose mongoose
```

```typescript
// app.module.ts
@Module({
  imports: [
    MongooseModule.forRoot('mongodb://localhost/taskmanager'),
    TasksModule,
  ],
})
export class AppModule {}

// schemas/task.schema.ts
import { Prop, Schema, SchemaFactory } from '@nestjs/mongoose';
import { HydratedDocument, Types } from 'mongoose';

export type TaskDocument = HydratedDocument<Task>;

@Schema({ timestamps: true })
export class Task {
  @Prop({ required: true, maxlength: 200 })
  title: string;

  @Prop()
  description: string;

  @Prop({ enum: ['OPEN', 'IN_PROGRESS', 'DONE'], default: 'OPEN' })
  status: string;

  @Prop({ type: Types.ObjectId, ref: 'User' })
  user: Types.ObjectId;

  @Prop([String])
  tags: string[];
}

export const TaskSchema = SchemaFactory.createForClass(Task);

// tasks.module.ts
@Module({
  imports: [
    MongooseModule.forFeature([{ name: Task.name, schema: TaskSchema }]),
  ],
  controllers: [TasksController],
  providers: [TasksService],
})
export class TasksModule {}

// tasks.service.ts
@Injectable()
export class TasksService {
  constructor(@InjectModel(Task.name) private taskModel: Model<Task>) {}

  async findAll(): Promise<Task[]> {
    return this.taskModel.find().populate('user').exec();
  }

  async create(dto: CreateTaskDto, userId: string): Promise<Task> {
    return this.taskModel.create({ ...dto, user: userId });
  }
}
```

---

## TypeORM vs Prisma vs Mongoose — Decision Guide

| Criteria | TypeORM | Prisma | Mongoose |
|----------|---------|--------|----------|
| Database | SQL (Postgres, MySQL, etc.) | SQL + MongoDB | MongoDB |
| Type Safety | Good (with entities) | Excellent (auto-generated) | Moderate |
| Migrations | Built-in | Built-in (better DX) | Not built-in |
| Query Builder | Yes | Fluent API | Mongoose queries |
| Learning Curve | Medium | Low | You already know it |
| NestJS Integration | Official (`@nestjs/typeorm`) | Community + official recipe | Official (`@nestjs/mongoose`) |
| Job Market | High | Growing fast | MERN jobs |

**Recommendation:** Learn TypeORM first (most NestJS jobs), then Prisma (better DX, growing market).

---

## Exercise

1. Set up PostgreSQL and connect with TypeORM
2. Create `Task`, `User`, and `Tag` entities with relations
3. Build full CRUD service using Repository pattern
4. Implement filtering, pagination, and search using QueryBuilder
5. Set up migrations (disable `synchronize`, use `migration:generate`)
6. Implement a transaction that creates a task with tags
7. **(Bonus)** Redo the exercise with Prisma and compare the experience
