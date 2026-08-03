# Chapter 10: Configuration & Environment Management

## Why Not Just Use process.env?

You *can* use `process.env` directly, but NestJS `@nestjs/config` gives you:
- Type safety
- Validation (fail fast on missing vars)
- Default values
- Namespaced config (database.host, mail.port)
- Dependency injection (testable)

---

## Setup

```bash
npm i @nestjs/config
```

---

## Basic Configuration

### .env file

```env
# .env
NODE_ENV=development
PORT=3000

# Database
DB_HOST=localhost
DB_PORT=5432
DB_USERNAME=postgres
DB_PASSWORD=secret
DB_NAME=taskmanager

# JWT
JWT_ACCESS_SECRET=my-access-secret-key-change-in-production
JWT_REFRESH_SECRET=my-refresh-secret-key-change-in-production
JWT_ACCESS_EXPIRY=15m
JWT_REFRESH_EXPIRY=7d

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
```

### Register ConfigModule

```typescript
// app.module.ts
import { ConfigModule } from '@nestjs/config';

@Module({
  imports: [
    ConfigModule.forRoot({
      isGlobal: true,         // Available everywhere without importing
      envFilePath: '.env',    // Default — can pass array for multiple files
      // envFilePath: ['.env.local', '.env'],  // .env.local overrides .env
    }),
    // ...
  ],
})
export class AppModule {}
```

### Using ConfigService

```typescript
import { ConfigService } from '@nestjs/config';

@Injectable()
export class AppService {
  constructor(private configService: ConfigService) {}

  getDatabaseHost(): string {
    return this.configService.get<string>('DB_HOST');
  }

  getPort(): number {
    return this.configService.get<number>('PORT', 3000); // Default: 3000
  }
}
```

### Using in main.ts

```typescript
async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  const configService = app.get(ConfigService);

  const port = configService.get<number>('PORT', 3000);
  await app.listen(port);

  console.log(`App running on port ${port}`);
}
```

---

## Configuration Namespaces

For organized, typed config:

```typescript
// config/database.config.ts
import { registerAs } from '@nestjs/config';

export default registerAs('database', () => ({
  host: process.env.DB_HOST || 'localhost',
  port: parseInt(process.env.DB_PORT, 10) || 5432,
  username: process.env.DB_USERNAME || 'postgres',
  password: process.env.DB_PASSWORD || '',
  name: process.env.DB_NAME || 'taskmanager',
}));

// config/jwt.config.ts
export default registerAs('jwt', () => ({
  accessSecret: process.env.JWT_ACCESS_SECRET,
  refreshSecret: process.env.JWT_REFRESH_SECRET,
  accessExpiry: process.env.JWT_ACCESS_EXPIRY || '15m',
  refreshExpiry: process.env.JWT_REFRESH_EXPIRY || '7d',
}));

// config/app.config.ts
export default registerAs('app', () => ({
  nodeEnv: process.env.NODE_ENV || 'development',
  port: parseInt(process.env.PORT, 10) || 3000,
  apiPrefix: process.env.API_PREFIX || 'api/v1',
}));
```

### Register Namespaced Configs

```typescript
import databaseConfig from './config/database.config';
import jwtConfig from './config/jwt.config';
import appConfig from './config/app.config';

@Module({
  imports: [
    ConfigModule.forRoot({
      isGlobal: true,
      load: [databaseConfig, jwtConfig, appConfig],
    }),
  ],
})
export class AppModule {}
```

### Access Namespaced Config

```typescript
@Injectable()
export class AuthService {
  constructor(private configService: ConfigService) {}

  getJwtConfig() {
    // Dot notation for namespaced values
    const secret = this.configService.get<string>('jwt.accessSecret');
    const expiry = this.configService.get<string>('jwt.accessExpiry');
    return { secret, expiry };
  }
}

// Or inject the entire namespace
@Injectable()
export class DatabaseService {
  constructor(
    @Inject(databaseConfig.KEY)
    private dbConfig: ConfigType<typeof databaseConfig>,
  ) {
    console.log(this.dbConfig.host);     // Type-safe!
    console.log(this.dbConfig.port);     // TypeScript knows these exist
  }
}
```

---

## Validation with Joi

Fail fast if required variables are missing:

```bash
npm i joi
```

```typescript
import * as Joi from 'joi';

@Module({
  imports: [
    ConfigModule.forRoot({
      isGlobal: true,
      validationSchema: Joi.object({
        NODE_ENV: Joi.string()
          .valid('development', 'production', 'test')
          .default('development'),
        PORT: Joi.number().default(3000),

        DB_HOST: Joi.string().required(),
        DB_PORT: Joi.number().default(5432),
        DB_USERNAME: Joi.string().required(),
        DB_PASSWORD: Joi.string().required(),
        DB_NAME: Joi.string().required(),

        JWT_ACCESS_SECRET: Joi.string().required().min(32),
        JWT_REFRESH_SECRET: Joi.string().required().min(32),
      }),
      validationOptions: {
        abortEarly: true, // Stop on first error
        allowUnknown: true, // Don't fail on unknown env vars
      },
    }),
  ],
})
export class AppModule {}
```

If `DB_HOST` is missing, the app won't start:
```
Error: Config validation error: "DB_HOST" is required
```

---

## Validation with class-validator (Alternative)

```typescript
// config/env.validation.ts
import { plainToInstance } from 'class-transformer';
import { IsEnum, IsNumber, IsString, MinLength, validateSync } from 'class-validator';

enum Environment {
  Development = 'development',
  Production = 'production',
  Test = 'test',
}

export class EnvironmentVariables {
  @IsEnum(Environment)
  NODE_ENV: Environment;

  @IsNumber()
  PORT: number;

  @IsString()
  DB_HOST: string;

  @IsNumber()
  DB_PORT: number;

  @IsString()
  @MinLength(32)
  JWT_ACCESS_SECRET: string;
}

export function validate(config: Record<string, unknown>) {
  const validatedConfig = plainToInstance(EnvironmentVariables, config, {
    enableImplicitConversion: true,
  });

  const errors = validateSync(validatedConfig, {
    skipMissingProperties: false,
  });

  if (errors.length > 0) {
    throw new Error(errors.toString());
  }

  return validatedConfig;
}

// app.module.ts
@Module({
  imports: [
    ConfigModule.forRoot({
      validate,
    }),
  ],
})
export class AppModule {}
```

---

## Using Config with TypeORM

```typescript
// app.module.ts
@Module({
  imports: [
    ConfigModule.forRoot({ isGlobal: true }),
    TypeOrmModule.forRootAsync({
      inject: [ConfigService],
      useFactory: (configService: ConfigService) => ({
        type: 'postgres',
        host: configService.get('DB_HOST'),
        port: configService.get<number>('DB_PORT'),
        username: configService.get('DB_USERNAME'),
        password: configService.get('DB_PASSWORD'),
        database: configService.get('DB_NAME'),
        autoLoadEntities: true,
        synchronize: configService.get('NODE_ENV') === 'development',
        logging: configService.get('NODE_ENV') === 'development',
      }),
    }),
  ],
})
export class AppModule {}
```

---

## Multiple Environment Files

```typescript
ConfigModule.forRoot({
  envFilePath: [
    `.env.${process.env.NODE_ENV || 'development'}.local`, // .env.development.local
    `.env.${process.env.NODE_ENV || 'development'}`,       // .env.development
    '.env.local',                                           // .env.local
    '.env',                                                 // .env (base)
  ],
})
```

Files listed first take priority.

---

## Typed ConfigService (Strict Mode)

```typescript
// For full type safety across the app
interface EnvironmentConfig {
  PORT: number;
  DB_HOST: string;
  DB_PORT: number;
  JWT_ACCESS_SECRET: string;
}

// Usage with generic
@Injectable()
export class SomeService {
  constructor(private config: ConfigService<EnvironmentConfig, true>) {}

  method() {
    // TypeScript knows the type!
    const port = this.config.get('PORT', { infer: true }); // type: number
    const host = this.config.get('DB_HOST', { infer: true }); // type: string
  }
}
```

---

## Complete Configuration Example

```typescript
// config/index.ts — export all configs
export { default as appConfig } from './app.config';
export { default as databaseConfig } from './database.config';
export { default as jwtConfig } from './jwt.config';

// app.module.ts
import { appConfig, databaseConfig, jwtConfig } from './config';

@Module({
  imports: [
    ConfigModule.forRoot({
      isGlobal: true,
      load: [appConfig, databaseConfig, jwtConfig],
      validationSchema: Joi.object({
        NODE_ENV: Joi.string().valid('development', 'production', 'test').required(),
        PORT: Joi.number().default(3000),
        DB_HOST: Joi.string().required(),
        DB_PORT: Joi.number().default(5432),
        DB_USERNAME: Joi.string().required(),
        DB_PASSWORD: Joi.string().required(),
        DB_NAME: Joi.string().required(),
        JWT_ACCESS_SECRET: Joi.string().required().min(32),
        JWT_REFRESH_SECRET: Joi.string().required().min(32),
      }),
    }),
    TypeOrmModule.forRootAsync({
      inject: [ConfigService],
      useFactory: (config: ConfigService) => ({
        type: 'postgres',
        host: config.get('database.host'),
        port: config.get('database.port'),
        username: config.get('database.username'),
        password: config.get('database.password'),
        database: config.get('database.name'),
        autoLoadEntities: true,
        synchronize: config.get('app.nodeEnv') === 'development',
      }),
    }),
  ],
})
export class AppModule {}
```

---

## .gitignore

```gitignore
# Never commit these
.env
.env.local
.env.*.local

# Commit this as a template
# .env.example
```

### .env.example

```env
# Copy this to .env and fill in values
NODE_ENV=development
PORT=3000
DB_HOST=localhost
DB_PORT=5432
DB_USERNAME=
DB_PASSWORD=
DB_NAME=
JWT_ACCESS_SECRET=
JWT_REFRESH_SECRET=
```

---

## Exercise

1. Set up `@nestjs/config` with `.env` and make it global
2. Create namespaced configs for `database`, `jwt`, and `app`
3. Add Joi validation — verify the app fails to start with missing required vars
4. Use `ConfigService` with `TypeOrmModule.forRootAsync()`
5. Create `.env.example` with all required variables documented
6. Access config in `main.ts` to set the port dynamically
