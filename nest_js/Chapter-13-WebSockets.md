# Chapter 13: Real-time Communication (WebSockets)

## Overview

NestJS uses **Gateways** for WebSocket communication. If you've used Socket.IO with Express, this will feel familiar — same library, structured approach.

---

## Setup

```bash
npm i @nestjs/websockets @nestjs/platform-socket.io socket.io
```

---

## Basic Gateway

```typescript
// events/events.gateway.ts
import {
  WebSocketGateway, WebSocketServer,
  SubscribeMessage, MessageBody,
  OnGatewayInit, OnGatewayConnection, OnGatewayDisconnect,
  ConnectedSocket,
} from '@nestjs/websockets';
import { Server, Socket } from 'socket.io';

@WebSocketGateway({
  cors: { origin: '*' },   // CORS for WebSocket
  namespace: '/events',     // Optional namespace
})
export class EventsGateway
  implements OnGatewayInit, OnGatewayConnection, OnGatewayDisconnect
{
  @WebSocketServer()
  server: Server;

  private logger = new Logger('EventsGateway');

  // Lifecycle: after gateway initializes
  afterInit(server: Server) {
    this.logger.log('WebSocket Gateway initialized');
  }

  // Lifecycle: client connects
  handleConnection(client: Socket) {
    this.logger.log(`Client connected: ${client.id}`);
  }

  // Lifecycle: client disconnects
  handleDisconnect(client: Socket) {
    this.logger.log(`Client disconnected: ${client.id}`);
  }

  // Handle 'message' event from client
  @SubscribeMessage('message')
  handleMessage(
    @ConnectedSocket() client: Socket,
    @MessageBody() payload: { text: string; room?: string },
  ): string {
    this.logger.log(`Message from ${client.id}: ${payload.text}`);

    // Return value is sent back to the client as acknowledgment
    return `Server received: ${payload.text}`;
  }

  // Handle 'joinRoom' event
  @SubscribeMessage('joinRoom')
  handleJoinRoom(
    @ConnectedSocket() client: Socket,
    @MessageBody() room: string,
  ) {
    client.join(room);
    this.logger.log(`${client.id} joined room: ${room}`);
    client.to(room).emit('userJoined', { userId: client.id });
    return { event: 'joinedRoom', data: room };
  }

  // Handle 'leaveRoom' event
  @SubscribeMessage('leaveRoom')
  handleLeaveRoom(
    @ConnectedSocket() client: Socket,
    @MessageBody() room: string,
  ) {
    client.leave(room);
    client.to(room).emit('userLeft', { userId: client.id });
  }
}
```

---

## Broadcasting

```typescript
@Injectable()
export class EventsGateway {
  @WebSocketServer()
  server: Server;

  // Broadcast to ALL connected clients
  broadcastToAll(event: string, data: any) {
    this.server.emit(event, data);
  }

  // Broadcast to a specific room
  broadcastToRoom(room: string, event: string, data: any) {
    this.server.to(room).emit(event, data);
  }

  // Send to a specific client
  sendToClient(clientId: string, event: string, data: any) {
    this.server.to(clientId).emit(event, data);
  }

  // Broadcast to all EXCEPT the sender
  broadcastExceptSender(client: Socket, event: string, data: any) {
    client.broadcast.emit(event, data);
  }
}
```

---

## Using Gateway from Services

Inject the gateway into any service to push real-time updates:

```typescript
// tasks.service.ts
@Injectable()
export class TasksService {
  constructor(
    private readonly eventsGateway: EventsGateway,
    @InjectRepository(Task) private taskRepo: Repository<Task>,
  ) {}

  async create(dto: CreateTaskDto, userId: number): Promise<Task> {
    const task = this.taskRepo.create({ ...dto, userId });
    const saved = await this.taskRepo.save(task);

    // Notify all connected clients about the new task
    this.eventsGateway.broadcastToAll('taskCreated', {
      id: saved.id,
      title: saved.title,
      createdBy: userId,
    });

    return saved;
  }

  async updateStatus(taskId: number, status: TaskStatus): Promise<Task> {
    const task = await this.findOne(taskId);
    task.status = status;
    const updated = await this.taskRepo.save(task);

    // Notify the task's room
    this.eventsGateway.broadcastToRoom(`task-${taskId}`, 'taskUpdated', updated);

    return updated;
  }
}
```

---

## WebSocket Authentication

### Guard for WebSocket

```typescript
// guards/ws-auth.guard.ts
@Injectable()
export class WsAuthGuard implements CanActivate {
  constructor(private readonly jwtService: JwtService) {}

  canActivate(context: ExecutionContext): boolean {
    const client = context.switchToWs().getClient<Socket>();
    const token = client.handshake.auth?.token
      || client.handshake.headers?.authorization?.replace('Bearer ', '');

    if (!token) {
      throw new WsException('Unauthorized');
    }

    try {
      const payload = this.jwtService.verify(token);
      client.data.user = payload; // Attach user to socket
      return true;
    } catch {
      throw new WsException('Invalid token');
    }
  }
}

// Usage
@WebSocketGateway()
@UseGuards(WsAuthGuard)
export class EventsGateway {
  @SubscribeMessage('message')
  handleMessage(@ConnectedSocket() client: Socket, @MessageBody() data: any) {
    const user = client.data.user; // Access authenticated user
    console.log(`Message from user ${user.sub}: ${data}`);
  }
}
```

### Authenticate on Connection

```typescript
@WebSocketGateway()
export class EventsGateway implements OnGatewayConnection {
  constructor(private jwtService: JwtService) {}

  handleConnection(client: Socket) {
    const token = client.handshake.auth?.token;

    try {
      const payload = this.jwtService.verify(token);
      client.data.user = payload;
      console.log(`Authenticated user ${payload.sub} connected`);
    } catch {
      console.log('Unauthorized connection — disconnecting');
      client.disconnect();
    }
  }
}
```

---

## Chat Room Example

```typescript
@WebSocketGateway({ cors: { origin: '*' } })
export class ChatGateway implements OnGatewayConnection, OnGatewayDisconnect {
  @WebSocketServer()
  server: Server;

  private users = new Map<string, { userId: number; username: string }>();

  handleConnection(client: Socket) {
    const token = client.handshake.auth?.token;
    try {
      const user = this.jwtService.verify(token);
      this.users.set(client.id, { userId: user.sub, username: user.username });
      this.server.emit('onlineUsers', Array.from(this.users.values()));
    } catch {
      client.disconnect();
    }
  }

  handleDisconnect(client: Socket) {
    this.users.delete(client.id);
    this.server.emit('onlineUsers', Array.from(this.users.values()));
  }

  @SubscribeMessage('sendMessage')
  handleMessage(
    @ConnectedSocket() client: Socket,
    @MessageBody() data: { room: string; message: string },
  ) {
    const user = this.users.get(client.id);
    const chatMessage = {
      user: user.username,
      message: data.message,
      timestamp: new Date().toISOString(),
    };

    this.server.to(data.room).emit('newMessage', chatMessage);
  }

  @SubscribeMessage('joinRoom')
  handleJoin(
    @ConnectedSocket() client: Socket,
    @MessageBody() room: string,
  ) {
    client.join(room);
    const user = this.users.get(client.id);
    client.to(room).emit('newMessage', {
      user: 'System',
      message: `${user.username} joined the room`,
      timestamp: new Date().toISOString(),
    });
  }

  @SubscribeMessage('typing')
  handleTyping(
    @ConnectedSocket() client: Socket,
    @MessageBody() room: string,
  ) {
    const user = this.users.get(client.id);
    client.to(room).emit('userTyping', { username: user.username });
  }
}
```

---

## Pipes and Validation with WebSockets

```typescript
// Works the same as HTTP
@SubscribeMessage('createTask')
@UsePipes(new ValidationPipe())
handleCreateTask(@MessageBody() dto: CreateTaskDto) {
  return this.tasksService.create(dto);
}
```

---

## Client-Side (for testing)

```html
<script src="https://cdn.socket.io/4.5.4/socket.io.min.js"></script>
<script>
  const socket = io('http://localhost:3000/events', {
    auth: { token: 'your-jwt-token' },
  });

  socket.on('connect', () => {
    console.log('Connected:', socket.id);
  });

  socket.emit('joinRoom', 'project-1');

  socket.emit('message', { text: 'Hello!' }, (response) => {
    console.log('Server acknowledged:', response);
  });

  socket.on('taskCreated', (data) => {
    console.log('New task:', data);
  });

  socket.on('disconnect', () => {
    console.log('Disconnected');
  });
</script>
```

---

## Module Registration

```typescript
@Module({
  imports: [JwtModule, AuthModule],
  providers: [EventsGateway, ChatGateway],
  exports: [EventsGateway], // Export so other modules can inject it
})
export class EventsModule {}
```

---

## Exercise

1. Create an `EventsGateway` with connect/disconnect logging
2. Implement room joining and leaving
3. Add JWT authentication to WebSocket connections
4. Create a chat gateway with rooms, typing indicators, and online users
5. Inject the gateway into `TasksService` and emit real-time events on task creation/update
6. Build a simple HTML client to test the WebSocket communication
