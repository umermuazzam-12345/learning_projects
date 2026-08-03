# Chapter 16: Queues, Scheduling & Background Jobs

## Why Background Jobs?

Some operations shouldn't block the HTTP response:
- Sending emails
- Processing images/videos
- Generating reports
- Syncing data with external APIs
- Scheduled cleanup tasks

---

## Part 1: Queues with Bull/BullMQ

### Setup

```bash
npm i @nestjs/bullmq bullmq ioredis
```

### Configuration

```typescript
// app.module.ts
import { BullModule } from '@nestjs/bullmq';

@Module({
  imports: [
    BullModule.forRoot({
      connection: {
        host: 'localhost',
        port: 6379,
      },
    }),
    TasksModule,
    EmailModule,
  ],
})
export class AppModule {}
```

### Register a Queue

```typescript
// email/email.module.ts
import { BullModule } from '@nestjs/bullmq';

@Module({
  imports: [
    BullModule.registerQueue({
      name: 'email', // Queue name
    }),
  ],
  providers: [EmailService, EmailProcessor],
  exports: [EmailService],
})
export class EmailModule {}
```

### Adding Jobs to the Queue

```typescript
// email/email.service.ts
import { InjectQueue } from '@nestjs/bullmq';
import { Queue } from 'bullmq';

@Injectable()
export class EmailService {
  constructor(@InjectQueue('email') private emailQueue: Queue) {}

  // Add a job to the queue
  async sendWelcomeEmail(to: string, username: string) {
    await this.emailQueue.add('welcome', {
      to,
      subject: `Welcome, ${username}!`,
      template: 'welcome',
      context: { username },
    });
  }

  // Job with options
  async sendPasswordReset(to: string, resetToken: string) {
    await this.emailQueue.add(
      'password-reset',
      { to, resetToken },
      {
        priority: 1,           // Higher priority (lower number = higher priority)
        attempts: 3,           // Retry 3 times on failure
        backoff: {
          type: 'exponential',
          delay: 5000,         // 5s, 10s, 20s
        },
        removeOnComplete: true,
        removeOnFail: false,   // Keep failed jobs for inspection
      },
    );
  }

  // Delayed job — send after 24 hours
  async sendFollowUpEmail(to: string) {
    await this.emailQueue.add(
      'follow-up',
      { to },
      { delay: 24 * 60 * 60 * 1000 }, // 24 hours
    );
  }

  // Bulk add
  async sendBulkNotifications(users: { email: string; message: string }[]) {
    const jobs = users.map(user => ({
      name: 'notification',
      data: user,
      opts: { attempts: 2 },
    }));

    await this.emailQueue.addBulk(jobs);
  }
}
```

### Processing Jobs

```typescript
// email/email.processor.ts
import { Processor, WorkerHost, OnWorkerEvent } from '@nestjs/bullmq';
import { Job } from 'bullmq';
import { Logger } from '@nestjs/common';

@Processor('email')  // Must match queue name
export class EmailProcessor extends WorkerHost {
  private readonly logger = new Logger(EmailProcessor.name);

  async process(job: Job<any, any, string>): Promise<any> {
    this.logger.log(`Processing job ${job.id} of type ${job.name}`);

    switch (job.name) {
      case 'welcome':
        return this.sendWelcomeEmail(job.data);
      case 'password-reset':
        return this.sendPasswordReset(job.data);
      case 'notification':
        return this.sendNotification(job.data);
      default:
        this.logger.warn(`Unknown job type: ${job.name}`);
    }
  }

  private async sendWelcomeEmail(data: { to: string; subject: string }) {
    // Actual email sending logic (nodemailer, SendGrid, etc.)
    this.logger.log(`Sending welcome email to ${data.to}`);
    // await this.mailer.send(data);
    return { sent: true };
  }

  private async sendPasswordReset(data: { to: string; resetToken: string }) {
    this.logger.log(`Sending password reset to ${data.to}`);
    return { sent: true };
  }

  private async sendNotification(data: { email: string; message: string }) {
    this.logger.log(`Sending notification to ${data.email}`);
    return { sent: true };
  }

  // Event listeners
  @OnWorkerEvent('completed')
  onCompleted(job: Job) {
    this.logger.log(`Job ${job.id} completed`);
  }

  @OnWorkerEvent('failed')
  onFailed(job: Job, error: Error) {
    this.logger.error(`Job ${job.id} failed: ${error.message}`);
  }
}
```

### Using Queues from Other Services

```typescript
// auth/auth.service.ts
@Injectable()
export class AuthService {
  constructor(
    private readonly emailService: EmailService,
    // ...
  ) {}

  async register(dto: RegisterDto) {
    const user = await this.usersService.create(dto);

    // Send welcome email in the background — doesn't block the response
    await this.emailService.sendWelcomeEmail(user.email, user.username);

    return { user, tokens };
  }
}
```

---

## Part 2: Task Scheduling

### Setup

```bash
npm i @nestjs/schedule
```

### Configuration

```typescript
import { ScheduleModule } from '@nestjs/schedule';

@Module({
  imports: [ScheduleModule.forRoot()],
})
export class AppModule {}
```

### Cron Jobs

```typescript
import { Injectable, Logger } from '@nestjs/common';
import { Cron, CronExpression, Interval, Timeout } from '@nestjs/schedule';

@Injectable()
export class ScheduledTasksService {
  private readonly logger = new Logger(ScheduledTasksService.name);

  // Run every day at midnight
  @Cron(CronExpression.EVERY_DAY_AT_MIDNIGHT)
  async handleDailyCleanup() {
    this.logger.log('Running daily cleanup...');
    // Delete old logs, expired tokens, etc.
    await this.cleanupExpiredTokens();
    await this.archiveOldTasks();
  }

  // Run every Monday at 9 AM
  @Cron('0 9 * * 1')
  async sendWeeklyReport() {
    this.logger.log('Sending weekly task summary...');
    // Generate and send report
  }

  // Custom cron expression
  @Cron('0 */6 * * *')  // Every 6 hours
  async syncExternalData() {
    this.logger.log('Syncing with external API...');
  }

  // Run every 30 seconds
  @Interval(30000)
  handleHealthCheck() {
    this.logger.debug('Health check ping...');
  }

  // Run once, 10 seconds after app starts
  @Timeout(10000)
  handleStartup() {
    this.logger.log('Running one-time startup task...');
  }

  private async cleanupExpiredTokens() {
    // Delete refresh tokens older than 30 days
  }

  private async archiveOldTasks() {
    // Archive tasks completed more than 90 days ago
  }
}
```

### Common Cron Expressions

```typescript
import { CronExpression } from '@nestjs/schedule';

CronExpression.EVERY_SECOND          // * * * * * *
CronExpression.EVERY_MINUTE          // */1 * * * *
CronExpression.EVERY_5_MINUTES       // 0 */5 * * * *
CronExpression.EVERY_HOUR           // 0 0 * * * *
CronExpression.EVERY_DAY_AT_MIDNIGHT // 0 0 0 * * *
CronExpression.EVERY_WEEK           // 0 0 0 * * 0
CronExpression.EVERY_1ST_DAY_OF_MONTH_AT_MIDNIGHT // 0 0 0 1 * *

// Custom: "At 09:00 on every Monday"
'0 9 * * 1'
```

### Dynamic Cron Jobs

```typescript
import { SchedulerRegistry } from '@nestjs/schedule';
import { CronJob } from 'cron';

@Injectable()
export class DynamicScheduleService {
  constructor(private schedulerRegistry: SchedulerRegistry) {}

  // Add a cron job dynamically
  addCronJob(name: string, cronTime: string, callback: () => void) {
    const job = new CronJob(cronTime, callback);
    this.schedulerRegistry.addCronJob(name, job);
    job.start();
  }

  // Delete a cron job
  deleteCronJob(name: string) {
    this.schedulerRegistry.deleteCronJob(name);
  }

  // List all cron jobs
  getCronJobs() {
    const jobs = this.schedulerRegistry.getCronJobs();
    const jobList = [];
    jobs.forEach((value, key) => {
      jobList.push({
        name: key,
        running: value.running,
        nextDate: value.nextDate().toISO(),
      });
    });
    return jobList;
  }
}
```

---

## Part 3: Combining Queues + Scheduling

A common pattern — scheduled job that queues work:

```typescript
@Injectable()
export class ReportSchedulerService {
  constructor(
    @InjectQueue('reports') private reportsQueue: Queue,
    private readonly usersService: UsersService,
  ) {}

  // Every Friday at 5 PM — queue report generation for all users
  @Cron('0 17 * * 5')
  async scheduleWeeklyReports() {
    const users = await this.usersService.findAll();

    const jobs = users.map(user => ({
      name: 'weekly-report',
      data: {
        userId: user.id,
        email: user.email,
        startDate: getLastMonday(),
        endDate: new Date(),
      },
    }));

    await this.reportsQueue.addBulk(jobs);
    console.log(`Queued ${jobs.length} weekly reports`);
  }
}

// Processor handles each report individually
@Processor('reports')
export class ReportsProcessor extends WorkerHost {
  async process(job: Job) {
    const { userId, email, startDate, endDate } = job.data;

    // Generate report
    const report = await this.generateReport(userId, startDate, endDate);

    // Send via email
    await this.mailer.send({
      to: email,
      subject: 'Your Weekly Report',
      html: report,
    });
  }
}
```

---

## Monitoring Queues

### Bull Board (Web UI)

```bash
npm i @bull-board/api @bull-board/express @bull-board/nestjs
```

```typescript
import { BullBoardModule } from '@bull-board/nestjs';
import { ExpressAdapter } from '@bull-board/express';
import { BullMQAdapter } from '@bull-board/api/bullMQAdapter';

@Module({
  imports: [
    BullBoardModule.forRoot({
      route: '/queues',   // Dashboard at /queues
      adapter: ExpressAdapter,
    }),
    BullBoardModule.forFeature({
      name: 'email',
      adapter: BullMQAdapter,
    }),
    BullBoardModule.forFeature({
      name: 'reports',
      adapter: BullMQAdapter,
    }),
  ],
})
export class AppModule {}
```

Visit `http://localhost:3000/queues` for a dashboard showing all jobs, their status, errors, and retry options.

---

## Exercise

1. Set up a Redis-backed `email` queue with BullMQ
2. Create jobs for: welcome email, password reset, and notifications
3. Implement the processor with retry logic and error handling
4. Set up scheduled tasks: daily cleanup and weekly reports
5. Create a dynamic scheduling endpoint: `POST /admin/schedules` to add/remove cron jobs
6. Set up Bull Board to monitor your queues via web UI
7. Combine: create a scheduled job that queues work items for processing
