# Chapter 9: Authentication & Authorization

## Overview

This is the most critical chapter for production apps. We'll build a complete JWT-based auth system with:
- Registration & login
- Access tokens & refresh tokens
- Password hashing with bcrypt
- Passport.js integration
- Role-based access control (RBAC)

---

## Setup

```bash
npm i @nestjs/passport passport @nestjs/jwt passport-jwt passport-local bcrypt
npm i -D @types/passport-jwt @types/passport-local @types/bcrypt
```

---

## Project Structure

```
src/auth/
├── auth.module.ts
├── auth.controller.ts
├── auth.service.ts
├── strategies/
│   ├── local.strategy.ts      # Validates email/password
│   └── jwt.strategy.ts        # Validates JWT token
├── guards/
│   ├── local-auth.guard.ts
│   ├── jwt-auth.guard.ts
│   └── roles.guard.ts
├── decorators/
│   ├── current-user.decorator.ts
│   ├── public.decorator.ts
│   └── roles.decorator.ts
└── dto/
    ├── register.dto.ts
    └── login.dto.ts
```

---

## Step 1: User Entity

```typescript
// users/entities/user.entity.ts
import { Entity, PrimaryGeneratedColumn, Column, CreateDateColumn } from 'typeorm';
import { Exclude } from 'class-transformer';

export enum UserRole {
  USER = 'user',
  ADMIN = 'admin',
}

@Entity('users')
export class User {
  @PrimaryGeneratedColumn()
  id: number;

  @Column({ unique: true })
  email: string;

  @Column()
  username: string;

  @Column()
  @Exclude() // Exclude from serialization (responses)
  password: string;

  @Column({ type: 'enum', enum: UserRole, default: UserRole.USER })
  role: UserRole;

  @Column({ nullable: true })
  @Exclude()
  refreshToken: string;

  @CreateDateColumn()
  createdAt: Date;
}
```

---

## Step 2: Users Service

```typescript
// users/users.service.ts
@Injectable()
export class UsersService {
  constructor(
    @InjectRepository(User)
    private readonly userRepo: Repository<User>,
  ) {}

  async findByEmail(email: string): Promise<User | null> {
    return this.userRepo.findOne({ where: { email } });
  }

  async findById(id: number): Promise<User | null> {
    return this.userRepo.findOne({ where: { id } });
  }

  async create(data: { email: string; username: string; password: string }): Promise<User> {
    const user = this.userRepo.create(data);
    return this.userRepo.save(user);
  }

  async updateRefreshToken(userId: number, refreshToken: string | null): Promise<void> {
    await this.userRepo.update(userId, { refreshToken });
  }
}
```

---

## Step 3: DTOs

```typescript
// auth/dto/register.dto.ts
import { IsEmail, IsString, MinLength, MaxLength } from 'class-validator';

export class RegisterDto {
  @IsEmail()
  email: string;

  @IsString()
  @MinLength(3)
  @MaxLength(50)
  username: string;

  @IsString()
  @MinLength(8)
  @MaxLength(100)
  password: string;
}

// auth/dto/login.dto.ts
export class LoginDto {
  @IsEmail()
  email: string;

  @IsString()
  password: string;
}
```

---

## Step 4: Auth Service

```typescript
// auth/auth.service.ts
import { Injectable, UnauthorizedException, ConflictException } from '@nestjs/common';
import { JwtService } from '@nestjs/jwt';
import * as bcrypt from 'bcrypt';
import { UsersService } from '../users/users.service';
import { ConfigService } from '@nestjs/config';

@Injectable()
export class AuthService {
  constructor(
    private readonly usersService: UsersService,
    private readonly jwtService: JwtService,
    private readonly configService: ConfigService,
  ) {}

  // Called by LocalStrategy
  async validateUser(email: string, password: string): Promise<any> {
    const user = await this.usersService.findByEmail(email);
    if (!user) {
      throw new UnauthorizedException('Invalid credentials');
    }

    const isPasswordValid = await bcrypt.compare(password, user.password);
    if (!isPasswordValid) {
      throw new UnauthorizedException('Invalid credentials');
    }

    const { password: _, ...result } = user;
    return result;
  }

  // Register
  async register(dto: RegisterDto) {
    // Check if user exists
    const existing = await this.usersService.findByEmail(dto.email);
    if (existing) {
      throw new ConflictException('Email already registered');
    }

    // Hash password
    const salt = await bcrypt.genSalt(10);
    const hashedPassword = await bcrypt.hash(dto.password, salt);

    // Create user
    const user = await this.usersService.create({
      ...dto,
      password: hashedPassword,
    });

    // Generate tokens
    const tokens = await this.generateTokens(user.id, user.email, user.role);
    await this.updateRefreshToken(user.id, tokens.refreshToken);

    return {
      user: { id: user.id, email: user.email, username: user.username },
      ...tokens,
    };
  }

  // Login
  async login(user: any) {
    const tokens = await this.generateTokens(user.id, user.email, user.role);
    await this.updateRefreshToken(user.id, tokens.refreshToken);

    return {
      user: { id: user.id, email: user.email, username: user.username },
      ...tokens,
    };
  }

  // Refresh tokens
  async refreshTokens(userId: number, refreshToken: string) {
    const user = await this.usersService.findById(userId);
    if (!user || !user.refreshToken) {
      throw new UnauthorizedException('Access denied');
    }

    const isTokenValid = await bcrypt.compare(refreshToken, user.refreshToken);
    if (!isTokenValid) {
      throw new UnauthorizedException('Invalid refresh token');
    }

    const tokens = await this.generateTokens(user.id, user.email, user.role);
    await this.updateRefreshToken(user.id, tokens.refreshToken);
    return tokens;
  }

  // Logout
  async logout(userId: number) {
    await this.usersService.updateRefreshToken(userId, null);
  }

  // Generate access + refresh tokens
  private async generateTokens(userId: number, email: string, role: string) {
    const payload = { sub: userId, email, role };

    const [accessToken, refreshToken] = await Promise.all([
      this.jwtService.signAsync(payload, {
        secret: this.configService.get('JWT_ACCESS_SECRET'),
        expiresIn: '15m',
      }),
      this.jwtService.signAsync(payload, {
        secret: this.configService.get('JWT_REFRESH_SECRET'),
        expiresIn: '7d',
      }),
    ]);

    return { accessToken, refreshToken };
  }

  // Hash and store refresh token
  private async updateRefreshToken(userId: number, refreshToken: string) {
    const hashed = await bcrypt.hash(refreshToken, 10);
    await this.usersService.updateRefreshToken(userId, hashed);
  }
}
```

---

## Step 5: Passport Strategies

### Local Strategy (Email + Password)

```typescript
// auth/strategies/local.strategy.ts
import { Strategy } from 'passport-local';
import { PassportStrategy } from '@nestjs/passport';
import { Injectable } from '@nestjs/common';
import { AuthService } from '../auth.service';

@Injectable()
export class LocalStrategy extends PassportStrategy(Strategy) {
  constructor(private authService: AuthService) {
    super({
      usernameField: 'email', // Use 'email' instead of default 'username'
    });
  }

  // Passport calls this — return value is attached to req.user
  async validate(email: string, password: string): Promise<any> {
    return this.authService.validateUser(email, password);
  }
}
```

### JWT Access Token Strategy

```typescript
// auth/strategies/jwt.strategy.ts
import { ExtractJwt, Strategy } from 'passport-jwt';
import { PassportStrategy } from '@nestjs/passport';
import { Injectable } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';

@Injectable()
export class JwtStrategy extends PassportStrategy(Strategy, 'jwt') {
  constructor(configService: ConfigService) {
    super({
      jwtFromRequest: ExtractJwt.fromAuthHeaderAsBearerToken(),
      ignoreExpiration: false,
      secretOrKey: configService.get('JWT_ACCESS_SECRET'),
    });
  }

  // Called after JWT is verified — return value becomes req.user
  async validate(payload: any) {
    return {
      id: payload.sub,
      email: payload.email,
      role: payload.role,
    };
  }
}
```

### JWT Refresh Token Strategy

```typescript
// auth/strategies/jwt-refresh.strategy.ts
import { ExtractJwt, Strategy } from 'passport-jwt';
import { PassportStrategy } from '@nestjs/passport';
import { Injectable } from '@nestjs/common';
import { Request } from 'express';
import { ConfigService } from '@nestjs/config';

@Injectable()
export class JwtRefreshStrategy extends PassportStrategy(Strategy, 'jwt-refresh') {
  constructor(configService: ConfigService) {
    super({
      jwtFromRequest: ExtractJwt.fromAuthHeaderAsBearerToken(),
      secretOrKey: configService.get('JWT_REFRESH_SECRET'),
      passReqToCallback: true, // Pass request to validate()
    });
  }

  validate(req: Request, payload: any) {
    const refreshToken = req.get('Authorization').replace('Bearer ', '').trim();
    return {
      id: payload.sub,
      email: payload.email,
      role: payload.role,
      refreshToken,
    };
  }
}
```

---

## Step 6: Guards

```typescript
// auth/guards/local-auth.guard.ts
import { AuthGuard } from '@nestjs/passport';

@Injectable()
export class LocalAuthGuard extends AuthGuard('local') {}

// auth/guards/jwt-auth.guard.ts
@Injectable()
export class JwtAuthGuard extends AuthGuard('jwt') {
  constructor(private reflector: Reflector) {
    super();
  }

  canActivate(context: ExecutionContext) {
    // Check for @Public() decorator
    const isPublic = this.reflector.getAllAndOverride<boolean>('isPublic', [
      context.getHandler(),
      context.getClass(),
    ]);

    if (isPublic) return true;

    return super.canActivate(context);
  }
}

// auth/guards/jwt-refresh.guard.ts
@Injectable()
export class JwtRefreshGuard extends AuthGuard('jwt-refresh') {}

// auth/guards/roles.guard.ts
@Injectable()
export class RolesGuard implements CanActivate {
  constructor(private reflector: Reflector) {}

  canActivate(context: ExecutionContext): boolean {
    const requiredRoles = this.reflector.getAllAndOverride<UserRole[]>('roles', [
      context.getHandler(),
      context.getClass(),
    ]);

    if (!requiredRoles) return true;

    const { user } = context.switchToHttp().getRequest();
    return requiredRoles.includes(user.role);
  }
}
```

---

## Step 7: Custom Decorators

```typescript
// auth/decorators/public.decorator.ts
import { SetMetadata } from '@nestjs/common';
export const Public = () => SetMetadata('isPublic', true);

// auth/decorators/roles.decorator.ts
import { SetMetadata } from '@nestjs/common';
import { UserRole } from '../../users/entities/user.entity';
export const Roles = (...roles: UserRole[]) => SetMetadata('roles', roles);

// auth/decorators/current-user.decorator.ts
import { createParamDecorator, ExecutionContext } from '@nestjs/common';

export const CurrentUser = createParamDecorator(
  (data: string | undefined, ctx: ExecutionContext) => {
    const request = ctx.switchToHttp().getRequest();
    const user = request.user;
    return data ? user?.[data] : user;
  },
);
```

---

## Step 8: Auth Controller

```typescript
// auth/auth.controller.ts
@Controller('auth')
export class AuthController {
  constructor(private readonly authService: AuthService) {}

  @Public()
  @Post('register')
  register(@Body() dto: RegisterDto) {
    return this.authService.register(dto);
  }

  @Public()
  @UseGuards(LocalAuthGuard)
  @Post('login')
  login(@Req() req) {
    return this.authService.login(req.user);
  }

  @UseGuards(JwtRefreshGuard)
  @Post('refresh')
  refreshTokens(@CurrentUser() user) {
    return this.authService.refreshTokens(user.id, user.refreshToken);
  }

  @Post('logout')
  logout(@CurrentUser('id') userId: number) {
    return this.authService.logout(userId);
  }

  @Get('profile')
  getProfile(@CurrentUser() user) {
    return user;
  }
}
```

---

## Step 9: Auth Module

```typescript
// auth/auth.module.ts
@Module({
  imports: [
    UsersModule,
    PassportModule,
    JwtModule.register({}), // Config is per-sign call
    ConfigModule,
  ],
  controllers: [AuthController],
  providers: [
    AuthService,
    LocalStrategy,
    JwtStrategy,
    JwtRefreshStrategy,
  ],
  exports: [AuthService],
})
export class AuthModule {}
```

---

## Step 10: Apply Guards Globally

```typescript
// app.module.ts
@Module({
  imports: [
    ConfigModule.forRoot({ isGlobal: true }),
    TypeOrmModule.forRoot({ ... }),
    AuthModule,
    UsersModule,
    TasksModule,
  ],
  providers: [
    // Apply JWT guard globally — use @Public() to opt out
    {
      provide: APP_GUARD,
      useClass: JwtAuthGuard,
    },
    // Apply roles guard globally — use @Roles() to restrict
    {
      provide: APP_GUARD,
      useClass: RolesGuard,
    },
  ],
})
export class AppModule {}
```

---

## Using Auth in Other Controllers

```typescript
@Controller('tasks')
export class TasksController {
  constructor(private readonly tasksService: TasksService) {}

  @Get()
  // Auth is automatic (global JwtAuthGuard)
  findAll(@CurrentUser('id') userId: number) {
    return this.tasksService.findAllForUser(userId);
  }

  @Post()
  create(
    @Body() dto: CreateTaskDto,
    @CurrentUser('id') userId: number,
  ) {
    return this.tasksService.create(dto, userId);
  }

  @Delete(':id')
  @Roles(UserRole.ADMIN) // Only admins
  remove(@Param('id', ParseIntPipe) id: number) {
    return this.tasksService.remove(id);
  }
}
```

---

## API Flow

```
Register:
POST /auth/register { email, username, password }
→ Returns { user, accessToken, refreshToken }

Login:
POST /auth/login { email, password }
→ LocalAuthGuard → LocalStrategy → validates credentials
→ Returns { user, accessToken, refreshToken }

Access protected route:
GET /tasks
Headers: Authorization: Bearer <accessToken>
→ JwtAuthGuard → JwtStrategy → validates token → req.user set

Refresh tokens:
POST /auth/refresh
Headers: Authorization: Bearer <refreshToken>
→ JwtRefreshGuard → JwtRefreshStrategy → validates refresh token
→ Returns { accessToken, refreshToken }

Logout:
POST /auth/logout
→ Clears refresh token from database
```

---

## Environment Variables

```env
# .env
JWT_ACCESS_SECRET=your-access-secret-at-least-32-chars-long
JWT_REFRESH_SECRET=your-refresh-secret-different-from-access
```

---

## Security Best Practices

1. **Never store plain-text passwords** — always bcrypt hash
2. **Use short-lived access tokens** (15 min) + refresh tokens (7 days)
3. **Hash refresh tokens** in the database — if DB is breached, tokens are useless
4. **Rotate refresh tokens** — issue new pair on each refresh
5. **Invalidate refresh tokens on logout** — clear from DB
6. **Use different secrets** for access and refresh tokens
7. **Validate all input** with DTOs and class-validator
8. **Exclude sensitive fields** from responses (`@Exclude()` or `select: false`)
9. **Rate limit login attempts** (Chapter 18)

---

## Exercise

1. Implement the complete auth system above step by step
2. Test the full flow: register → login → access protected route → refresh → logout
3. Add a `@Roles('admin')` protected endpoint
4. Try accessing a protected route without a token (verify 401)
5. Try accessing an admin route as a regular user (verify 403)
6. Implement "forgot password" flow with a reset token
7. Add Google OAuth2 strategy (stretch goal)
