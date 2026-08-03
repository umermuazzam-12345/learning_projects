# Chapter 9: System Design for MERN Stack Interviews

---

## Table of Contents

1. [System Design Fundamentals](#1-system-design-fundamentals)
2. [MERN-Specific System Design Problems](#2-mern-specific-system-design-problems)
3. [Full-Stack Coding Questions](#3-full-stack-coding-questions)

---

## 1. System Design Fundamentals

### 1.1 Client-Server Architecture

The foundation of every web application. The **client** (browser/React app) sends requests to the **server** (Node.js/Express), which processes them and returns responses.

```
┌─────────────┐       HTTP/HTTPS        ┌─────────────┐
│             │  ──────────────────────> │             │
│   Client    │                          │   Server    │
│  (React)    │  <────────────────────── │ (Node.js)   │
│             │       JSON Response      │             │
└─────────────┘                          └──────┬──────┘
                                                │
                                         ┌──────▼──────┐
                                         │  Database   │
                                         │  (MongoDB)  │
                                         └─────────────┘
```

**Key Concepts:**

- **Stateless Protocol:** Each HTTP request is independent; the server does not remember previous requests.
- **RESTful Communication:** Resources identified by URLs, manipulated via HTTP methods (GET, POST, PUT, DELETE).
- **WebSockets:** Persistent bidirectional connection for real-time communication (Socket.io).

**Interview Tip:** Always clarify whether the system needs real-time capabilities. This affects the architecture significantly.

---

### 1.2 Load Balancers and Reverse Proxies

#### Load Balancers

Distribute incoming traffic across multiple server instances to ensure no single server is overwhelmed.

```
                        ┌──────────────┐
                   ┌───>│  Server 1    │
                   │    └──────────────┘
┌──────────┐       │    ┌──────────────┐
│  Load    │───────┼───>│  Server 2    │
│ Balancer │       │    └──────────────┘
└──────────┘       │    ┌──────────────┐
                   └───>│  Server 3    │
                        └──────────────┘
```

**Common Algorithms:**

| Algorithm | Description | Best For |
|-----------|-------------|----------|
| Round Robin | Requests distributed sequentially | Equal server capacity |
| Least Connections | Sends to server with fewest active connections | Variable request duration |
| IP Hash | Routes based on client IP | Session persistence |
| Weighted Round Robin | Servers get traffic proportional to weight | Mixed server capacities |

**Tools:** Nginx, HAProxy, AWS ALB/ELB

#### Reverse Proxies

Sit in front of servers and forward client requests. Nginx is the most common choice for MERN apps.

```nginx
# Nginx reverse proxy config for a Node.js app
upstream node_app {
    server 127.0.0.1:3001;
    server 127.0.0.1:3002;
    server 127.0.0.1:3003;
}

server {
    listen 80;
    server_name myapp.com;

    location /api/ {
        proxy_pass http://node_app;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
    }

    location / {
        root /var/www/react-app/build;
        try_files $uri /index.html;
    }
}
```

**Benefits:** SSL termination, compression, static file serving, rate limiting, security layer.

---

### 1.3 Caching

Caching stores copies of frequently accessed data to reduce latency and server load.

#### Caching Layers

```
┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌──────────┐
│ Browser │───>│   CDN   │───>│  Redis  │───>│  App    │───>│ Database │
│  Cache  │    │  Cache  │    │  Cache  │    │ Server  │    │          │
└─────────┘    └─────────┘    └─────────┘    └─────────┘    └──────────┘
   L1             L2             L3             L4              L5
```

#### Browser Cache

```javascript
// Express: Setting cache headers
app.use('/static', express.static('public', {
  maxAge: '1y',           // Cache static assets for 1 year
  etag: true,             // Enable ETags
  lastModified: true
}));

// API responses: short or no cache
app.get('/api/data', (req, res) => {
  res.set('Cache-Control', 'no-cache, max-age=300'); // 5 min
  res.json(data);
});
```

#### CDN (Content Delivery Network)

Distributes static content across geographically distributed edge servers.

- **Use for:** React build files (JS, CSS), images, fonts, videos
- **Popular CDNs:** CloudFront (AWS), Cloudflare, Fastly
- **Cache Invalidation:** Versioned filenames (e.g., `main.a1b2c3.js`) from React build

#### Redis Cache

In-memory key-value store used as an application-level cache.

```javascript
const redis = require('redis');
const client = redis.createClient();

// Cache-aside pattern (most common)
async function getUser(userId) {
  // 1. Check cache first
  const cached = await client.get(`user:${userId}`);
  if (cached) {
    return JSON.parse(cached);
  }

  // 2. Cache miss: query database
  const user = await User.findById(userId);

  // 3. Store in cache with expiry
  await client.setEx(`user:${userId}`, 3600, JSON.stringify(user));

  return user;
}

// Write-through pattern
async function updateUser(userId, data) {
  const user = await User.findByIdAndUpdate(userId, data, { new: true });
  await client.setEx(`user:${userId}`, 3600, JSON.stringify(user));
  return user;
}
```

**Cache Eviction Policies:** LRU (Least Recently Used), LFU (Least Frequently Used), TTL (Time To Live).

**Cache Invalidation Strategies:**

| Strategy | How It Works | Trade-off |
|----------|-------------|-----------|
| Cache-Aside | App checks cache, then DB | Stale data possible |
| Write-Through | Write to cache and DB simultaneously | Write latency |
| Write-Behind | Write to cache, async write to DB | Risk of data loss |
| TTL-Based | Data expires after set time | Stale during TTL window |

---

### 1.4 Database Scaling

#### Vertical Scaling (Scale Up)

Add more CPU, RAM, or storage to a single server.

- **Pros:** Simple, no code changes needed
- **Cons:** Hardware limits, single point of failure, expensive at scale

#### Horizontal Scaling (Scale Out)

Add more server instances.

- **Pros:** Virtually unlimited, fault tolerant
- **Cons:** Complex, requires data partitioning logic

#### Read Replicas

```
                    ┌──────────────────┐
       Writes ────> │  Primary (Master) │
                    └────────┬─────────┘
                             │ Replication
                ┌────────────┼────────────┐
                ▼            ▼            ▼
        ┌──────────┐  ┌──────────┐  ┌──────────┐
 Reads  │ Replica 1│  │ Replica 2│  │ Replica 3│
        └──────────┘  └──────────┘  └──────────┘
```

- All writes go to the primary node
- Reads are distributed across replicas
- MongoDB supports this natively via **Replica Sets**

```javascript
// MongoDB connection with read preference
const mongoose = require('mongoose');

mongoose.connect('mongodb://primary:27017/mydb', {
  replicaSet: 'myReplicaSet',
  readPreference: 'secondaryPreferred' // Read from replicas when possible
});
```

#### Sharding (Horizontal Partitioning)

Distribute data across multiple servers based on a shard key.

```
                    ┌──────────────┐
                    │  mongos      │  (Query Router)
                    │  (Router)    │
                    └──────┬───────┘
              ┌────────────┼────────────┐
              ▼            ▼            ▼
        ┌──────────┐ ┌──────────┐ ┌──────────┐
        │ Shard 1  │ │ Shard 2  │ │ Shard 3  │
        │ Users    │ │ Users    │ │ Users    │
        │ A - H    │ │ I - Q    │ │ R - Z    │
        └──────────┘ └──────────┘ └──────────┘
```

**Choosing a Shard Key:** Must have high cardinality, even distribution, and support your most common query patterns.

---

### 1.5 Message Queues

Decouple components and handle asynchronous workloads.

```
┌──────────┐    ┌───────────────┐    ┌──────────┐
│ Producer │───>│ Message Queue │───>│ Consumer │
│ (API)    │    │ (RabbitMQ)    │    │ (Worker) │
└──────────┘    └───────────────┘    └──────────┘
```

**Use Cases in MERN:**
- Sending emails after user registration
- Processing image uploads/resizing
- Generating reports
- Sending notifications

#### RabbitMQ (Traditional Message Broker)

```javascript
// Producer (Express route)
const amqp = require('amqplib');

async function sendToQueue(queueName, message) {
  const connection = await amqp.connect('amqp://localhost');
  const channel = await connection.createChannel();
  await channel.assertQueue(queueName, { durable: true });
  channel.sendToQueue(queueName, Buffer.from(JSON.stringify(message)), {
    persistent: true
  });
}

// In an Express route
app.post('/api/register', async (req, res) => {
  const user = await User.create(req.body);
  await sendToQueue('email_queue', {
    to: user.email,
    template: 'welcome',
    data: { name: user.name }
  });
  res.status(201).json(user);
});

// Consumer (separate worker process)
async function consumeQueue() {
  const connection = await amqp.connect('amqp://localhost');
  const channel = await connection.createChannel();
  await channel.assertQueue('email_queue', { durable: true });
  channel.prefetch(1);

  channel.consume('email_queue', async (msg) => {
    const data = JSON.parse(msg.content.toString());
    await sendEmail(data);
    channel.ack(msg);
  });
}
```

#### Kafka vs RabbitMQ (Quick Comparison)

| Feature | RabbitMQ | Kafka |
|---------|----------|-------|
| Model | Message broker | Event streaming |
| Delivery | Push to consumers | Consumers pull |
| Ordering | Per queue | Per partition |
| Retention | Deleted after consumed | Retained for configured period |
| Best for | Task queues, RPC | Event sourcing, log aggregation, high throughput |
| Throughput | ~10K msg/sec | ~100K+ msg/sec |

---

### 1.6 Microservices vs Monolith

#### Monolith Architecture

```
┌─────────────────────────────────────────┐
│              MERN Monolith              │
│  ┌─────────┐ ┌─────────┐ ┌──────────┐  │
│  │  Auth   │ │ Products│ │  Orders  │  │
│  │ Module  │ │ Module  │ │  Module  │  │
│  └─────────┘ └─────────┘ └──────────┘  │
│  ┌─────────┐ ┌─────────┐ ┌──────────┐  │
│  │  Users  │ │  Cart   │ │ Payments │  │
│  │ Module  │ │ Module  │ │  Module  │  │
│  └─────────┘ └─────────┘ └──────────┘  │
│          Single Node.js Process         │
│          Single MongoDB Database        │
└─────────────────────────────────────────┘
```

#### Microservices Architecture

```
┌──────────┐  ┌──────────┐  ┌──────────┐
│ Auth     │  │ Product  │  │ Order    │
│ Service  │  │ Service  │  │ Service  │
│ :3001    │  │ :3002    │  │ :3003    │
│ MongoDB  │  │ MongoDB  │  │ MongoDB  │
└────┬─────┘  └────┬─────┘  └────┬─────┘
     │             │             │
     └─────────────┼─────────────┘
                   │
            ┌──────▼──────┐
            │ API Gateway │
            │   (Nginx)   │
            └──────┬──────┘
                   │
            ┌──────▼──────┐
            │   React     │
            │   Client    │
            └─────────────┘
```

**Comparison:**

| Aspect | Monolith | Microservices |
|--------|----------|---------------|
| Complexity | Low | High |
| Deployment | Single unit | Independent services |
| Scaling | Scale entire app | Scale individual services |
| Data | Single database | Database per service |
| Team | Single team | Multiple small teams |
| Debugging | Easier (one codebase) | Harder (distributed tracing) |
| Startup speed | Faster to build | Slower initial setup |

**Interview Tip:** For startups or small teams, recommend a monolith. Microservices are for large teams with well-defined domain boundaries. You can always extract microservices later (the "monolith first" approach).

---

## 2. MERN-Specific System Design Problems

---

### 2.1 Design a URL Shortener

#### Requirements Gathering

**Functional Requirements:**
- Given a long URL, generate a short unique URL
- Redirect short URL to the original URL
- Users can optionally set custom aliases
- Links expire after a configurable time
- Analytics: track click count, location, referrer

**Non-Functional Requirements:**
- Low latency for redirects (< 50ms)
- High availability (99.9% uptime)
- Short URLs should not be predictable

**Capacity Estimates:**
- 100M new URLs/month, 10:1 read-to-write ratio = 1B redirects/month
- ~400 reads/second, ~40 writes/second
- Storage: 100M x 500 bytes = ~50GB/month

#### High-Level Architecture

```
┌──────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────┐
│  React   │────>│   Nginx      │────>│  Node.js/    │────>│ MongoDB  │
│  Client  │     │   (LB)       │     │  Express API │     │          │
└──────────┘     └──────────────┘     └──────┬───────┘     └──────────┘
                                             │
                                      ┌──────▼───────┐
                                      │    Redis     │
                                      │   (Cache)    │
                                      └──────────────┘
```

#### API Design

```
POST   /api/shorten          - Create short URL
GET    /api/:shortCode       - Redirect to original URL (302)
GET    /api/stats/:shortCode - Get click analytics
DELETE /api/:shortCode       - Delete a short URL (authenticated)
```

#### Database Schema

```javascript
// MongoDB Schema
const urlSchema = new mongoose.Schema({
  shortCode: {
    type: String,
    required: true,
    unique: true,
    index: true
  },
  originalUrl: {
    type: String,
    required: true
  },
  customAlias: String,
  userId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User'
  },
  expiresAt: Date,
  clickCount: {
    type: Number,
    default: 0
  },
  createdAt: {
    type: Date,
    default: Date.now
  }
});

// Analytics Schema
const clickSchema = new mongoose.Schema({
  shortCode: { type: String, index: true },
  timestamp: { type: Date, default: Date.now },
  ip: String,
  userAgent: String,
  referrer: String,
  country: String
});
```

#### Key Components

**Short Code Generation:**

```javascript
const crypto = require('crypto');
const base62 = require('base62');

// Approach 1: Base62 encoding of a counter
let counter = 100000; // Start from a base
function generateShortCode() {
  return base62.encode(counter++);
}

// Approach 2: Random + collision check
function generateShortCode(length = 7) {
  const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';
  let code = '';
  const bytes = crypto.randomBytes(length);
  for (let i = 0; i < length; i++) {
    code += chars[bytes[i] % chars.length];
  }
  return code;
}

// Approach 3: MD5 hash of URL + take first 7 chars (base62)
function generateFromHash(url) {
  const hash = crypto.createHash('md5').update(url).digest('hex');
  return base62.encode(parseInt(hash.substring(0, 10), 16)).substring(0, 7);
}
```

**Redirect with Caching:**

```javascript
app.get('/:shortCode', async (req, res) => {
  const { shortCode } = req.params;

  // Check Redis cache first
  let originalUrl = await redisClient.get(`url:${shortCode}`);

  if (!originalUrl) {
    // Cache miss: query MongoDB
    const urlDoc = await Url.findOne({ shortCode });
    if (!urlDoc) return res.status(404).json({ error: 'URL not found' });

    // Check expiry
    if (urlDoc.expiresAt && urlDoc.expiresAt < new Date()) {
      return res.status(410).json({ error: 'URL expired' });
    }

    originalUrl = urlDoc.originalUrl;

    // Cache for 24 hours
    await redisClient.setEx(`url:${shortCode}`, 86400, originalUrl);
  }

  // Async: log click analytics (don't block redirect)
  logClick(shortCode, req).catch(console.error);

  // 302 redirect (temporary, so analytics keep working)
  res.redirect(302, originalUrl);
});
```

#### Scaling Considerations

- **Redis Cache:** Cache hot URLs (most URLs follow a Pareto distribution -- 20% of URLs get 80% of traffic)
- **Database Indexing:** Compound index on `shortCode` for fast lookups
- **Rate Limiting:** Prevent abuse of URL creation endpoint
- **Sharding:** Shard by `shortCode` for horizontal scaling
- **Analytics Pipeline:** Use a message queue to batch-write click events instead of writing on every redirect

#### Trade-offs

| Decision | Option A | Option B | Recommended |
|----------|----------|----------|-------------|
| Redirect code | 301 (permanent) | 302 (temporary) | 302 (allows analytics) |
| ID generation | Counter-based | Random | Counter (no collisions) |
| Expiry check | On read | Background job | On read + background cleanup |
| Analytics write | Synchronous | Async via queue | Async (don't block redirects) |

---

### 2.2 Design a Real-Time Chat Application

#### Requirements Gathering

**Functional:**
- One-on-one and group chats
- Send text messages, images, files
- Online/offline status indicators
- Message read receipts
- Message history with pagination
- Typing indicators

**Non-Functional:**
- Real-time delivery (< 200ms)
- Message ordering guaranteed
- Offline message delivery when user reconnects
- End-to-end encryption (optional)

#### High-Level Architecture

```
┌──────────────┐        ┌──────────────────────────────────────┐
│              │        │          Node.js Server               │
│    React     │  WS    │  ┌────────────┐  ┌───────────────┐   │
│    Client    │◄──────►│  │ Socket.io  │  │ Express API   │   │
│              │        │  │  Server    │  │ (REST for     │   │
│  - ChatList  │        │  └─────┬──────┘  │  auth, files) │   │
│  - ChatRoom  │        │        │         └───────┬───────┘   │
│  - Messages  │        │  ┌─────▼──────┐          │           │
│  - Input     │        │  │   Redis    │          │           │
│              │        │  │  Pub/Sub   │  ┌───────▼───────┐   │
└──────────────┘        │  └────────────┘  │   MongoDB     │   │
                        │                  │   - Messages  │   │
                        │                  │   - Users     │   │
                        │                  │   - Chats     │   │
                        │                  └───────────────┘   │
                        └──────────────────────────────────────┘
```

#### API Design

**REST Endpoints:**
```
POST   /api/auth/login          - Login
POST   /api/auth/register       - Register
GET    /api/chats               - Get user's chat list
POST   /api/chats               - Create new chat/group
GET    /api/chats/:id/messages  - Get message history (paginated)
POST   /api/upload              - Upload file/image
```

**Socket.io Events:**
```
Client -> Server:
  'join_chat'        { chatId }
  'send_message'     { chatId, content, type }
  'typing'           { chatId }
  'stop_typing'      { chatId }
  'mark_read'        { chatId, messageId }

Server -> Client:
  'new_message'      { message }
  'user_typing'      { chatId, userId }
  'user_online'      { userId }
  'user_offline'     { userId }
  'message_read'     { chatId, messageId, readBy }
```

#### Database Schema

```javascript
// User Schema
const userSchema = new mongoose.Schema({
  name: String,
  email: { type: String, unique: true },
  password: String,
  avatar: String,
  isOnline: { type: Boolean, default: false },
  lastSeen: Date
});

// Chat Schema (supports 1-on-1 and group)
const chatSchema = new mongoose.Schema({
  type: { type: String, enum: ['direct', 'group'], default: 'direct' },
  name: String,                          // For group chats
  participants: [{
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User'
  }],
  lastMessage: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Message'
  },
  admin: { type: mongoose.Schema.Types.ObjectId, ref: 'User' }, // Group admin
  createdAt: { type: Date, default: Date.now }
});
chatSchema.index({ participants: 1 });

// Message Schema
const messageSchema = new mongoose.Schema({
  chat: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Chat',
    index: true
  },
  sender: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User'
  },
  content: String,
  type: {
    type: String,
    enum: ['text', 'image', 'file'],
    default: 'text'
  },
  fileUrl: String,
  readBy: [{
    user: { type: mongoose.Schema.Types.ObjectId, ref: 'User' },
    readAt: Date
  }],
  createdAt: { type: Date, default: Date.now }
});
messageSchema.index({ chat: 1, createdAt: -1 });
```

#### Key Components (Socket.io Server)

```javascript
const io = require('socket.io')(server, {
  cors: { origin: 'http://localhost:3000' }
});

// Authentication middleware
io.use((socket, next) => {
  const token = socket.handshake.auth.token;
  try {
    const user = jwt.verify(token, process.env.JWT_SECRET);
    socket.userId = user.id;
    next();
  } catch (err) {
    next(new Error('Authentication failed'));
  }
});

// Track online users: userId -> Set of socketIds
const onlineUsers = new Map();

io.on('connection', (socket) => {
  const userId = socket.userId;

  // Mark user online
  if (!onlineUsers.has(userId)) {
    onlineUsers.set(userId, new Set());
  }
  onlineUsers.get(userId).add(socket.id);
  User.findByIdAndUpdate(userId, { isOnline: true });
  io.emit('user_online', { userId });

  // Join a chat room
  socket.on('join_chat', ({ chatId }) => {
    socket.join(chatId);
  });

  // Handle new message
  socket.on('send_message', async ({ chatId, content, type }) => {
    const message = await Message.create({
      chat: chatId,
      sender: userId,
      content,
      type
    });

    await Chat.findByIdAndUpdate(chatId, { lastMessage: message._id });

    const populated = await message.populate('sender', 'name avatar');
    io.to(chatId).emit('new_message', populated);
  });

  // Typing indicator
  socket.on('typing', ({ chatId }) => {
    socket.to(chatId).emit('user_typing', { chatId, userId });
  });

  // Disconnect
  socket.on('disconnect', () => {
    onlineUsers.get(userId)?.delete(socket.id);
    if (onlineUsers.get(userId)?.size === 0) {
      onlineUsers.delete(userId);
      User.findByIdAndUpdate(userId, { isOnline: false, lastSeen: new Date() });
      io.emit('user_offline', { userId });
    }
  });
});
```

#### React Components

```jsx
// ChatRoom Component
function ChatRoom({ chatId }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const { socket } = useSocket();
  const messagesEndRef = useRef(null);

  useEffect(() => {
    socket.emit('join_chat', { chatId });

    // Load message history
    fetchMessages(chatId).then(setMessages);

    // Listen for new messages
    socket.on('new_message', (message) => {
      setMessages(prev => [...prev, message]);
    });

    return () => {
      socket.off('new_message');
    };
  }, [chatId]);

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = () => {
    if (!input.trim()) return;
    socket.emit('send_message', { chatId, content: input, type: 'text' });
    setInput('');
  };

  return (
    <div className="chat-room">
      <div className="messages">
        {messages.map(msg => (
          <MessageBubble key={msg._id} message={msg} />
        ))}
        <div ref={messagesEndRef} />
      </div>
      <div className="input-area">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
        />
        <button onClick={sendMessage}>Send</button>
      </div>
    </div>
  );
}
```

#### Scaling Considerations

- **Redis Pub/Sub:** When running multiple Node.js instances, use Redis as a Socket.io adapter so messages reach all connected clients regardless of which server they are on.
- **Message Partitioning:** Shard messages by `chatId` for horizontal scaling.
- **Connection Limits:** A single Node.js server can handle ~10K-50K concurrent WebSocket connections. Use sticky sessions with the load balancer.
- **Message Delivery Guarantee:** Store undelivered messages and push them when the user reconnects.

#### Trade-offs

| Decision | Option A | Option B | Recommended |
|----------|----------|----------|-------------|
| Protocol | WebSocket | Long polling | WebSocket (Socket.io handles fallback) |
| Storage | Store all messages | TTL-based expiry | Store all (users expect history) |
| Read receipts | Real-time | Batch update | Real-time for direct, batch for groups |
| File storage | MongoDB GridFS | S3 + URL reference | S3 (cheaper, scalable) |

---

### 2.3 Design an E-Commerce Platform

#### Requirements Gathering

**Functional:**
- Product catalog with search and filters
- Shopping cart (persistent across sessions)
- Order placement and tracking
- Payment processing (Stripe/Razorpay)
- User authentication and profiles
- Admin panel for product management
- Reviews and ratings

**Non-Functional:**
- Handle flash sales (traffic spikes)
- Inventory consistency (no overselling)
- Payment reliability
- Fast search (< 200ms)

#### High-Level Architecture

```
┌───────────────┐     ┌──────────────┐     ┌──────────────────────────────┐
│   React SPA   │────>│    Nginx     │────>│        Node.js/Express       │
│               │     │  (LB + CDN)  │     │                              │
│  - Product    │     └──────────────┘     │  ┌────────┐  ┌───────────┐  │
│    Listing    │                           │  │ Auth   │  │ Product   │  │
│  - Cart       │                           │  │ Routes │  │ Routes    │  │
│  - Checkout   │                           │  └────────┘  └───────────┘  │
│  - Orders     │                           │  ┌────────┐  ┌───────────┐  │
│  - Admin      │                           │  │ Order  │  │ Payment   │  │
│               │                           │  │ Routes │  │ Routes    │  │
└───────────────┘                           │  └────┬───┘  └─────┬─────┘  │
                                            └───────┼────────────┼────────┘
                                                    │            │
                    ┌───────────────┐        ┌──────▼────┐  ┌────▼─────┐
                    │     Redis     │        │  MongoDB  │  │  Stripe  │
                    │ (Cart/Cache)  │        │           │  │   API    │
                    └───────────────┘        └───────────┘  └──────────┘
```

#### API Design

```
# Products
GET    /api/products              - List products (with filters, search, pagination)
GET    /api/products/:id          - Product details
POST   /api/products              - Create product (admin)
PUT    /api/products/:id          - Update product (admin)
DELETE /api/products/:id          - Delete product (admin)

# Cart
GET    /api/cart                  - Get user's cart
POST   /api/cart/items            - Add item to cart
PUT    /api/cart/items/:productId - Update item quantity
DELETE /api/cart/items/:productId - Remove item from cart

# Orders
POST   /api/orders               - Place order (from cart)
GET    /api/orders                - Get user's orders
GET    /api/orders/:id            - Order details

# Payments
POST   /api/payments/create-intent   - Create Stripe payment intent
POST   /api/payments/webhook         - Stripe webhook (confirm payment)

# Reviews
POST   /api/products/:id/reviews - Add review
GET    /api/products/:id/reviews - Get reviews
```

#### Database Schema

```javascript
// Product Schema
const productSchema = new mongoose.Schema({
  name: { type: String, required: true },
  description: String,
  price: { type: Number, required: true },
  compareAtPrice: Number,
  category: { type: String, index: true },
  tags: [String],
  images: [String],           // S3 URLs
  inventory: {
    quantity: { type: Number, default: 0 },
    reserved: { type: Number, default: 0 } // Reserved during checkout
  },
  ratings: {
    average: { type: Number, default: 0 },
    count: { type: Number, default: 0 }
  },
  isActive: { type: Boolean, default: true }
}, { timestamps: true });

productSchema.index({ name: 'text', description: 'text', tags: 'text' });
productSchema.index({ category: 1, price: 1 });

// Order Schema
const orderSchema = new mongoose.Schema({
  user: { type: mongoose.Schema.Types.ObjectId, ref: 'User', index: true },
  items: [{
    product: { type: mongoose.Schema.Types.ObjectId, ref: 'Product' },
    name: String,
    price: Number,
    quantity: Number
  }],
  shippingAddress: {
    street: String,
    city: String,
    state: String,
    zip: String,
    country: String
  },
  payment: {
    method: String,
    stripePaymentIntentId: String,
    status: {
      type: String,
      enum: ['pending', 'paid', 'failed', 'refunded'],
      default: 'pending'
    }
  },
  status: {
    type: String,
    enum: ['pending', 'confirmed', 'shipped', 'delivered', 'cancelled'],
    default: 'pending'
  },
  total: Number,
  tax: Number,
  shippingCost: Number
}, { timestamps: true });

// Cart Schema (or use Redis for speed)
const cartSchema = new mongoose.Schema({
  user: { type: mongoose.Schema.Types.ObjectId, ref: 'User', unique: true },
  items: [{
    product: { type: mongoose.Schema.Types.ObjectId, ref: 'Product' },
    quantity: { type: Number, min: 1 }
  }],
  updatedAt: { type: Date, default: Date.now }
});
```

#### Key Component: Inventory Management

```javascript
// Atomic inventory reservation to prevent overselling
async function reserveInventory(items) {
  const session = await mongoose.startSession();
  session.startTransaction();

  try {
    for (const item of items) {
      const result = await Product.findOneAndUpdate(
        {
          _id: item.productId,
          'inventory.quantity': { $gte: item.quantity } // Only if enough stock
        },
        {
          $inc: {
            'inventory.quantity': -item.quantity,
            'inventory.reserved': item.quantity
          }
        },
        { session, new: true }
      );

      if (!result) {
        throw new Error(`Insufficient inventory for product ${item.productId}`);
      }
    }

    await session.commitTransaction();
    return true;
  } catch (error) {
    await session.abortTransaction();
    throw error;
  } finally {
    session.endSession();
  }
}
```

#### Scaling Considerations

- **Product Search:** Use MongoDB text indexes for basic search, or Elasticsearch for advanced faceted search and autocomplete.
- **Cart:** Store in Redis for speed. Persist to MongoDB periodically or on checkout.
- **Inventory:** Use MongoDB transactions to prevent race conditions during flash sales. Consider optimistic locking.
- **Payment Idempotency:** Use Stripe idempotency keys to prevent duplicate charges.
- **CDN:** Serve product images through CloudFront or similar CDN.
- **Caching:** Cache product listings and details in Redis. Invalidate on updates.

#### Trade-offs

| Decision | Option A | Option B | Recommended |
|----------|----------|----------|-------------|
| Cart storage | MongoDB | Redis | Redis (fast) + MongoDB (persistence) |
| Search | MongoDB text index | Elasticsearch | MongoDB for small catalogs, ES for large |
| Payments | Direct API calls | Webhook-based | Webhooks (reliable, handles edge cases) |
| Inventory | Optimistic locking | Pessimistic (transactions) | Transactions for critical operations |

---

### 2.4 Design a Social Media Feed

#### Requirements Gathering

**Functional:**
- Users create posts (text, images, videos)
- News feed shows posts from followed users
- Like, comment, share
- Infinite scroll pagination
- Hashtags and mentions

**Non-Functional:**
- Feed generation < 500ms
- Support for millions of users
- Eventually consistent is acceptable

#### High-Level Architecture

```
┌──────────────┐     ┌──────────────┐     ┌─────────────────────────────┐
│    React     │────>│    Nginx     │────>│         Node.js API          │
│   Client     │     │              │     │                              │
│              │     └──────────────┘     │  ┌─────────┐ ┌───────────┐  │
│  - Feed      │                          │  │  Feed   │ │   Post    │  │
│  - Profile   │                          │  │ Service │ │  Service  │  │
│  - Post      │                          │  └────┬────┘ └─────┬─────┘  │
│  - Comments  │                          └───────┼────────────┼────────┘
└──────────────┘                                  │            │
                        ┌─────────┐        ┌──────▼────┐  ┌────▼──────┐
                        │  Redis  │        │  MongoDB  │  │  Redis    │
                        │ (Feed   │        │ (Posts,   │  │ (Feed     │
                        │  Cache) │        │  Users)   │  │  Fanout)  │
                        └─────────┘        └───────────┘  └───────────┘
```

#### Feed Generation Strategies

**Pull Model (Fan-out on Read):**
When a user opens their feed, query all followed users' posts and merge them.

```javascript
// Pull model: executed when user requests their feed
async function getFeed(userId, page = 1, limit = 20) {
  const user = await User.findById(userId);
  const following = user.following; // Array of user IDs

  const posts = await Post.find({ author: { $in: following } })
    .sort({ createdAt: -1 })
    .skip((page - 1) * limit)
    .limit(limit)
    .populate('author', 'name avatar')
    .lean();

  return posts;
}
```

- **Pros:** Simple, no extra storage, always fresh
- **Cons:** Slow for users following many people, high DB load

**Push Model (Fan-out on Write):**
When a user creates a post, push it to all followers' feed caches.

```javascript
// Push model: executed when a user creates a post
async function createPost(userId, content) {
  const post = await Post.create({ author: userId, content });

  // Get all followers
  const user = await User.findById(userId);
  const followers = user.followers;

  // Fan-out: add post to each follower's feed in Redis
  const pipeline = redisClient.pipeline();
  for (const followerId of followers) {
    pipeline.lpush(`feed:${followerId}`, JSON.stringify(post));
    pipeline.ltrim(`feed:${followerId}`, 0, 999); // Keep last 1000 posts
  }
  await pipeline.exec();

  return post;
}

// Read feed from cache
async function getFeed(userId, page = 1, limit = 20) {
  const start = (page - 1) * limit;
  const end = start + limit - 1;

  const cached = await redisClient.lrange(`feed:${userId}`, start, end);
  if (cached.length > 0) {
    return cached.map(JSON.parse);
  }

  // Fallback to pull model
  return pullModelFeed(userId, page, limit);
}
```

- **Pros:** Fast reads, precomputed
- **Cons:** High write amplification for users with millions of followers, storage heavy

**Hybrid (Recommended):**
- Push for normal users (< 10K followers)
- Pull for celebrity users (> 10K followers)

#### Database Schema

```javascript
const postSchema = new mongoose.Schema({
  author: { type: mongoose.Schema.Types.ObjectId, ref: 'User', index: true },
  content: String,
  images: [String],
  likes: [{ type: mongoose.Schema.Types.ObjectId, ref: 'User' }],
  likeCount: { type: Number, default: 0 },
  commentCount: { type: Number, default: 0 },
  shareCount: { type: Number, default: 0 },
  hashtags: [{ type: String, index: true }],
  mentions: [{ type: mongoose.Schema.Types.ObjectId, ref: 'User' }]
}, { timestamps: true });

postSchema.index({ author: 1, createdAt: -1 });
postSchema.index({ hashtags: 1, createdAt: -1 });

const commentSchema = new mongoose.Schema({
  post: { type: mongoose.Schema.Types.ObjectId, ref: 'Post', index: true },
  author: { type: mongoose.Schema.Types.ObjectId, ref: 'User' },
  content: String,
  likes: [{ type: mongoose.Schema.Types.ObjectId, ref: 'User' }],
  parentComment: { type: mongoose.Schema.Types.ObjectId, ref: 'Comment' } // For nested comments
}, { timestamps: true });
```

#### Pagination: Cursor-Based vs Offset

```javascript
// Offset-based (simple but has issues with new posts shifting pages)
// GET /api/feed?page=2&limit=20

// Cursor-based (recommended for feeds)
// GET /api/feed?cursor=60f7a1b2c3d4e5f6a7b8c9d0&limit=20
async function getFeedCursor(userId, cursor, limit = 20) {
  const query = { author: { $in: following } };

  if (cursor) {
    query._id = { $lt: cursor }; // Get posts older than cursor
  }

  const posts = await Post.find(query)
    .sort({ _id: -1 })
    .limit(limit + 1) // Fetch one extra to check if there's a next page
    .lean();

  const hasMore = posts.length > limit;
  if (hasMore) posts.pop();

  return {
    posts,
    nextCursor: posts.length > 0 ? posts[posts.length - 1]._id : null,
    hasMore
  };
}
```

#### Scaling Considerations

- **Feed Cache:** Redis sorted sets with post timestamps as scores
- **Like Counts:** Use `$inc` atomic operations, not array length
- **Celebrity Problem:** Hybrid push/pull model
- **Global Feed Ranking:** Add a ranking algorithm (recency + engagement score)

---

### 2.5 Design a File Upload Service

#### Requirements Gathering

**Functional:**
- Upload files (images, documents, videos)
- Chunked uploads for large files
- Progress tracking
- Resume interrupted uploads
- Generate thumbnails for images
- File type validation

**Non-Functional:**
- Support files up to 5GB
- Upload speed limited only by network
- 99.9% durability

#### High-Level Architecture

```
┌──────────────┐          ┌──────────────┐          ┌──────────────┐
│    React     │  chunks  │   Node.js    │  stream  │     AWS      │
│   Client     │─────────>│   API        │─────────>│     S3       │
│              │          │              │          │              │
│  - Dropzone  │  progress│  - Multer    │          └──────────────┘
│  - Progress  │<─────────│  - Streaming │                 │
│    Bar       │          │  - Validation│          ┌──────▼──────┐
└──────────────┘          └──────┬───────┘          │  CloudFront │
                                 │                  │    (CDN)    │
                          ┌──────▼───────┐          └─────────────┘
                          │   MongoDB    │
                          │ (metadata)   │
                          └──────────────┘
```

#### API Design

```
POST   /api/upload/initiate        - Start a multipart upload, get upload ID
POST   /api/upload/:id/chunk       - Upload a chunk
POST   /api/upload/:id/complete    - Complete multipart upload
DELETE /api/upload/:id             - Cancel/abort upload
GET    /api/files/:id              - Get file metadata
GET    /api/files/:id/download     - Download file (signed URL)
DELETE /api/files/:id              - Delete file
```

#### Key Components

**Chunked Upload (Client):**

```javascript
// React: Chunked file upload with progress
async function uploadFile(file, onProgress) {
  const CHUNK_SIZE = 5 * 1024 * 1024; // 5MB chunks
  const totalChunks = Math.ceil(file.size / CHUNK_SIZE);

  // 1. Initiate upload
  const { data: { uploadId } } = await axios.post('/api/upload/initiate', {
    fileName: file.name,
    fileSize: file.size,
    mimeType: file.type,
    totalChunks
  });

  // 2. Upload chunks in parallel (with concurrency limit)
  const uploadedParts = [];
  let completedChunks = 0;

  const uploadChunk = async (chunkIndex) => {
    const start = chunkIndex * CHUNK_SIZE;
    const end = Math.min(start + CHUNK_SIZE, file.size);
    const chunk = file.slice(start, end);

    const formData = new FormData();
    formData.append('chunk', chunk);
    formData.append('chunkIndex', chunkIndex);

    const response = await axios.post(
      `/api/upload/${uploadId}/chunk`,
      formData,
      {
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress: (progressEvent) => {
          const chunkProgress = progressEvent.loaded / progressEvent.total;
          const totalProgress = ((completedChunks + chunkProgress) / totalChunks) * 100;
          onProgress(Math.round(totalProgress));
        }
      }
    );

    completedChunks++;
    uploadedParts.push({ chunkIndex, etag: response.data.etag });
  };

  // Upload with concurrency limit of 3
  const concurrencyLimit = 3;
  for (let i = 0; i < totalChunks; i += concurrencyLimit) {
    const batch = [];
    for (let j = i; j < Math.min(i + concurrencyLimit, totalChunks); j++) {
      batch.push(uploadChunk(j));
    }
    await Promise.all(batch);
  }

  // 3. Complete upload
  const result = await axios.post(`/api/upload/${uploadId}/complete`, {
    parts: uploadedParts.sort((a, b) => a.chunkIndex - b.chunkIndex)
  });

  return result.data;
}
```

**Server-Side (Streaming to S3):**

```javascript
const AWS = require('aws-sdk');
const multer = require('multer');

const s3 = new AWS.S3();
const upload = multer({ storage: multer.memoryStorage() });

// Initiate multipart upload
app.post('/api/upload/initiate', async (req, res) => {
  const { fileName, fileSize, mimeType, totalChunks } = req.body;

  // Validate file type
  const allowedTypes = ['image/jpeg', 'image/png', 'application/pdf', 'video/mp4'];
  if (!allowedTypes.includes(mimeType)) {
    return res.status(400).json({ error: 'File type not allowed' });
  }

  // Validate file size (5GB max)
  if (fileSize > 5 * 1024 * 1024 * 1024) {
    return res.status(400).json({ error: 'File too large' });
  }

  const key = `uploads/${Date.now()}-${fileName}`;

  const multipart = await s3.createMultipartUpload({
    Bucket: process.env.S3_BUCKET,
    Key: key,
    ContentType: mimeType
  }).promise();

  // Save upload metadata
  const uploadDoc = await Upload.create({
    uploadId: multipart.UploadId,
    s3Key: key,
    fileName,
    fileSize,
    mimeType,
    totalChunks,
    status: 'in_progress'
  });

  res.json({ uploadId: uploadDoc._id, s3UploadId: multipart.UploadId });
});

// Upload chunk
app.post('/api/upload/:id/chunk', upload.single('chunk'), async (req, res) => {
  const uploadDoc = await Upload.findById(req.params.id);
  const chunkIndex = parseInt(req.body.chunkIndex);

  const partResult = await s3.uploadPart({
    Bucket: process.env.S3_BUCKET,
    Key: uploadDoc.s3Key,
    UploadId: uploadDoc.s3UploadId,
    PartNumber: chunkIndex + 1,
    Body: req.file.buffer
  }).promise();

  res.json({ etag: partResult.ETag });
});
```

#### Database Schema

```javascript
const uploadSchema = new mongoose.Schema({
  user: { type: mongoose.Schema.Types.ObjectId, ref: 'User' },
  fileName: String,
  fileSize: Number,
  mimeType: String,
  s3Key: String,
  s3UploadId: String,
  totalChunks: Number,
  completedChunks: { type: Number, default: 0 },
  status: {
    type: String,
    enum: ['in_progress', 'completed', 'failed', 'cancelled'],
    default: 'in_progress'
  },
  url: String,          // Final S3 URL after completion
  thumbnailUrl: String  // For images
}, { timestamps: true });
```

#### Scaling Considerations

- **Direct-to-S3 Upload:** For very large files, generate presigned URLs and let the client upload directly to S3, bypassing your server entirely.
- **Image Processing:** Use a message queue to trigger thumbnail generation asynchronously (e.g., AWS Lambda or a worker process).
- **Virus Scanning:** Queue uploaded files for scanning before making them available.
- **Rate Limiting:** Limit upload frequency and total storage per user.

#### Trade-offs

| Decision | Option A | Option B | Recommended |
|----------|----------|----------|-------------|
| Upload path | Through server | Presigned URL (direct to S3) | Presigned for large files |
| Chunk size | Small (1MB) | Large (10MB) | 5MB (balance between retries and overhead) |
| Processing | Synchronous | Async (queue) | Async (don't block uploads) |
| Storage | Local disk | S3 | S3 (durable, scalable, cheap) |

---

### 2.6 Design a Notification System

#### Requirements Gathering

**Functional:**
- Push notifications (browser/mobile)
- Email notifications
- In-app notifications (bell icon with badge count)
- User notification preferences (opt-in/opt-out per channel)
- Mark as read, mark all as read
- Notification grouping (e.g., "5 people liked your post")

**Non-Functional:**
- Deliver push/in-app within 1 second
- Email within 5 minutes
- At-least-once delivery
- Handle millions of notifications per day

#### High-Level Architecture

```
┌────────────┐     ┌────────────────────────────────────────────────┐
│  Event     │     │            Notification Service                 │
│  Sources   │     │                                                 │
│            │     │  ┌────────────┐    ┌──────────────────────┐    │
│ - Post     │────>│  │  Event     │───>│   Message Queue      │    │
│   liked    │     │  │  Router    │    │   (RabbitMQ/Redis)   │    │
│ - New      │     │  └────────────┘    └──────────┬───────────┘    │
│   message  │     │                               │                │
│ - Comment  │     │              ┌─────────────────┼──────────┐    │
│ - Follow   │     │              ▼                 ▼          ▼    │
│ - Order    │     │        ┌──────────┐  ┌──────────┐  ┌────────┐ │
│   update   │     │        │  Push    │  │  Email   │  │ In-App │ │
│            │     │        │  Worker  │  │  Worker  │  │ Worker │ │
└────────────┘     │        └────┬─────┘  └────┬─────┘  └───┬────┘ │
                   └─────────────┼─────────────┼─────────────┼──────┘
                                 ▼             ▼             ▼
                           ┌──────────┐  ┌──────────┐  ┌──────────┐
                           │  FCM /   │  │ SendGrid │  │ MongoDB  │
                           │  Web Push│  │ / SES    │  │          │
                           └──────────┘  └──────────┘  └──────────┘
```

#### API Design

```
GET    /api/notifications              - Get user's notifications (paginated)
PUT    /api/notifications/:id/read     - Mark as read
PUT    /api/notifications/read-all     - Mark all as read
GET    /api/notifications/unread-count - Get unread badge count
GET    /api/notifications/preferences  - Get notification preferences
PUT    /api/notifications/preferences  - Update preferences
POST   /api/notifications/subscribe    - Subscribe to push notifications
```

#### Database Schema

```javascript
// Notification Schema
const notificationSchema = new mongoose.Schema({
  recipient: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    index: true
  },
  type: {
    type: String,
    enum: ['like', 'comment', 'follow', 'message', 'order_update', 'system'],
    index: true
  },
  title: String,
  body: String,
  data: mongoose.Schema.Types.Mixed, // Flexible payload
  // e.g., { postId: '...', commentId: '...', userId: '...' }
  channels: {
    push: { sent: Boolean, sentAt: Date },
    email: { sent: Boolean, sentAt: Date },
    inApp: { sent: Boolean, sentAt: Date }
  },
  isRead: { type: Boolean, default: false },
  readAt: Date,
  groupKey: String, // For grouping similar notifications
  createdAt: { type: Date, default: Date.now, index: true }
});

notificationSchema.index({ recipient: 1, isRead: 1, createdAt: -1 });

// Notification Preferences Schema
const preferenceSchema = new mongoose.Schema({
  user: { type: mongoose.Schema.Types.ObjectId, ref: 'User', unique: true },
  channels: {
    push: { type: Boolean, default: true },
    email: { type: Boolean, default: true },
    inApp: { type: Boolean, default: true }
  },
  types: {
    like: { push: true, email: false, inApp: true },
    comment: { push: true, email: true, inApp: true },
    follow: { push: true, email: false, inApp: true },
    message: { push: true, email: true, inApp: true },
    order_update: { push: true, email: true, inApp: true },
    system: { push: false, email: true, inApp: true }
  }
});

// Push Subscription Schema (for Web Push API)
const pushSubscriptionSchema = new mongoose.Schema({
  user: { type: mongoose.Schema.Types.ObjectId, ref: 'User', index: true },
  subscription: {
    endpoint: String,
    keys: {
      p256dh: String,
      auth: String
    }
  },
  device: String,
  createdAt: { type: Date, default: Date.now }
});
```

#### Key Component: Notification Dispatcher

```javascript
const Queue = require('bull');

// Create queues for each channel
const pushQueue = new Queue('push-notifications', { redis: redisConfig });
const emailQueue = new Queue('email-notifications', { redis: redisConfig });
const inAppQueue = new Queue('inapp-notifications', { redis: redisConfig });

// Main dispatcher function
async function sendNotification({ recipientId, type, title, body, data }) {
  // 1. Check user preferences
  const prefs = await NotificationPreference.findOne({ user: recipientId });
  const typePrefs = prefs?.types?.[type] || { push: true, email: true, inApp: true };

  // 2. Create notification document
  const notification = await Notification.create({
    recipient: recipientId,
    type, title, body, data,
    channels: {
      push: { sent: false },
      email: { sent: false },
      inApp: { sent: false }
    }
  });

  // 3. Dispatch to enabled channels
  if (typePrefs.push) {
    await pushQueue.add({ notificationId: notification._id, recipientId, title, body, data });
  }
  if (typePrefs.email) {
    await emailQueue.add({ notificationId: notification._id, recipientId, title, body, data });
  }
  if (typePrefs.inApp) {
    await inAppQueue.add({ notificationId: notification._id, recipientId });
    // Also emit via Socket.io for real-time delivery
    io.to(`user:${recipientId}`).emit('notification', { notification });
  }

  return notification;
}

// Push worker
pushQueue.process(async (job) => {
  const { recipientId, title, body, data, notificationId } = job.data;
  const subscriptions = await PushSubscription.find({ user: recipientId });

  for (const sub of subscriptions) {
    await webpush.sendNotification(sub.subscription, JSON.stringify({
      title, body, data
    }));
  }

  await Notification.findByIdAndUpdate(notificationId, {
    'channels.push.sent': true,
    'channels.push.sentAt': new Date()
  });
});

// Email worker
emailQueue.process(async (job) => {
  const { recipientId, title, body, notificationId } = job.data;
  const user = await User.findById(recipientId);

  await sendgrid.send({
    to: user.email,
    from: 'notifications@myapp.com',
    subject: title,
    html: renderEmailTemplate(title, body)
  });

  await Notification.findByIdAndUpdate(notificationId, {
    'channels.email.sent': true,
    'channels.email.sentAt': new Date()
  });
});
```

#### React In-App Notifications

```jsx
function NotificationBell() {
  const [notifications, setNotifications] = useState([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [isOpen, setIsOpen] = useState(false);
  const { socket } = useSocket();

  useEffect(() => {
    // Fetch initial unread count
    fetchUnreadCount().then(setUnreadCount);

    // Listen for real-time notifications
    socket.on('notification', ({ notification }) => {
      setNotifications(prev => [notification, ...prev]);
      setUnreadCount(prev => prev + 1);

      // Show browser toast
      if (Notification.permission === 'granted') {
        new Notification(notification.title, { body: notification.body });
      }
    });

    return () => socket.off('notification');
  }, []);

  const markAllRead = async () => {
    await axios.put('/api/notifications/read-all');
    setUnreadCount(0);
    setNotifications(prev => prev.map(n => ({ ...n, isRead: true })));
  };

  return (
    <div className="notification-bell">
      <button onClick={() => setIsOpen(!isOpen)}>
        Bell {unreadCount > 0 && <span className="badge">{unreadCount}</span>}
      </button>
      {isOpen && (
        <div className="notification-dropdown">
          <div className="header">
            <h3>Notifications</h3>
            <button onClick={markAllRead}>Mark all read</button>
          </div>
          {notifications.map(n => (
            <NotificationItem key={n._id} notification={n} />
          ))}
        </div>
      )}
    </div>
  );
}
```

#### Scaling Considerations

- **Batch Processing:** Group notifications (e.g., "John and 4 others liked your post") to reduce noise.
- **Debouncing:** Don't send an email for every like; wait 5 minutes and batch.
- **Dead Letter Queue:** Failed notifications go to a DLQ for retry or manual inspection.
- **Rate Limiting:** Limit notifications per user per hour to prevent spam.
- **Archiving:** Move old notifications (> 30 days) to cold storage.

#### Trade-offs

| Decision | Option A | Option B | Recommended |
|----------|----------|----------|-------------|
| Delivery guarantee | At-most-once | At-least-once | At-least-once (with dedup) |
| Real-time delivery | Polling | WebSocket | WebSocket for in-app, polling as fallback |
| Email batching | Immediate | Digest (batched) | Configurable per user preference |
| Storage | Keep forever | TTL-based cleanup | TTL with archiving |

---

## 3. Full-Stack Coding Questions

### 3.1 Build a REST API with CRUD + React Frontend

This is the most common full-stack coding question. Demonstrate clean patterns.

#### Backend Pattern (Express + MongoDB)

```javascript
// models/Task.js
const mongoose = require('mongoose');

const taskSchema = new mongoose.Schema({
  title: { type: String, required: [true, 'Title is required'], trim: true },
  description: String,
  status: {
    type: String,
    enum: ['todo', 'in_progress', 'done'],
    default: 'todo'
  },
  priority: {
    type: String,
    enum: ['low', 'medium', 'high'],
    default: 'medium'
  },
  user: { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true }
}, { timestamps: true });

module.exports = mongoose.model('Task', taskSchema);

// controllers/taskController.js
const Task = require('../models/Task');

// Factory pattern for CRUD operations
exports.getAll = async (req, res) => {
  try {
    // Filtering
    const filter = { user: req.user.id };
    if (req.query.status) filter.status = req.query.status;
    if (req.query.priority) filter.priority = req.query.priority;

    // Sorting
    const sort = {};
    if (req.query.sortBy) {
      const [field, order] = req.query.sortBy.split(':');
      sort[field] = order === 'desc' ? -1 : 1;
    } else {
      sort.createdAt = -1;
    }

    // Pagination
    const page = parseInt(req.query.page) || 1;
    const limit = parseInt(req.query.limit) || 10;
    const skip = (page - 1) * limit;

    const [tasks, total] = await Promise.all([
      Task.find(filter).sort(sort).skip(skip).limit(limit).lean(),
      Task.countDocuments(filter)
    ]);

    res.json({
      data: tasks,
      pagination: {
        page,
        limit,
        total,
        pages: Math.ceil(total / limit)
      }
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.getOne = async (req, res) => {
  try {
    const task = await Task.findOne({ _id: req.params.id, user: req.user.id });
    if (!task) return res.status(404).json({ error: 'Task not found' });
    res.json(task);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.create = async (req, res) => {
  try {
    const task = await Task.create({ ...req.body, user: req.user.id });
    res.status(201).json(task);
  } catch (error) {
    if (error.name === 'ValidationError') {
      return res.status(400).json({ error: error.message });
    }
    res.status(500).json({ error: error.message });
  }
};

exports.update = async (req, res) => {
  try {
    const task = await Task.findOneAndUpdate(
      { _id: req.params.id, user: req.user.id },
      req.body,
      { new: true, runValidators: true }
    );
    if (!task) return res.status(404).json({ error: 'Task not found' });
    res.json(task);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.remove = async (req, res) => {
  try {
    const task = await Task.findOneAndDelete({ _id: req.params.id, user: req.user.id });
    if (!task) return res.status(404).json({ error: 'Task not found' });
    res.status(204).send();
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

// routes/taskRoutes.js
const express = require('express');
const router = express.Router();
const auth = require('../middleware/auth');
const taskController = require('../controllers/taskController');

router.use(auth); // All routes require authentication

router.route('/')
  .get(taskController.getAll)
  .post(taskController.create);

router.route('/:id')
  .get(taskController.getOne)
  .put(taskController.update)
  .delete(taskController.remove);

module.exports = router;
```

#### Frontend Pattern (React with Custom Hook)

```jsx
// hooks/useTasks.js
import { useState, useEffect, useCallback } from 'react';
import axios from '../utils/axios'; // Pre-configured with base URL and auth header

export function useTasks(initialFilters = {}) {
  const [tasks, setTasks] = useState([]);
  const [pagination, setPagination] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [filters, setFilters] = useState(initialFilters);

  const fetchTasks = useCallback(async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams(filters).toString();
      const { data } = await axios.get(`/api/tasks?${params}`);
      setTasks(data.data);
      setPagination(data.pagination);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.error || 'Something went wrong');
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    fetchTasks();
  }, [fetchTasks]);

  const createTask = async (taskData) => {
    const { data } = await axios.post('/api/tasks', taskData);
    setTasks(prev => [data, ...prev]);
    return data;
  };

  const updateTask = async (id, taskData) => {
    const { data } = await axios.put(`/api/tasks/${id}`, taskData);
    setTasks(prev => prev.map(t => t._id === id ? data : t));
    return data;
  };

  const deleteTask = async (id) => {
    await axios.delete(`/api/tasks/${id}`);
    setTasks(prev => prev.filter(t => t._id !== id));
  };

  return {
    tasks, pagination, loading, error,
    createTask, updateTask, deleteTask,
    setFilters, refetch: fetchTasks
  };
}

// components/TaskList.jsx
function TaskList() {
  const {
    tasks, pagination, loading, error,
    createTask, updateTask, deleteTask, setFilters
  } = useTasks({ page: 1, limit: 10 });

  if (loading) return <Spinner />;
  if (error) return <ErrorMessage message={error} />;

  return (
    <div>
      <TaskFilters onFilterChange={setFilters} />
      <TaskForm onSubmit={createTask} />
      {tasks.map(task => (
        <TaskCard
          key={task._id}
          task={task}
          onUpdate={(data) => updateTask(task._id, data)}
          onDelete={() => deleteTask(task._id)}
        />
      ))}
      <Pagination
        currentPage={pagination.page}
        totalPages={pagination.pages}
        onPageChange={(page) => setFilters(prev => ({ ...prev, page }))}
      />
    </div>
  );
}
```

---

### 3.2 Authentication Flow Implementation

#### JWT-Based Auth (Complete Flow)

```javascript
// Server: controllers/authController.js
const jwt = require('jsonwebtoken');
const bcrypt = require('bcryptjs');

const generateTokens = (userId) => {
  const accessToken = jwt.sign({ id: userId }, process.env.JWT_SECRET, {
    expiresIn: '15m'
  });
  const refreshToken = jwt.sign({ id: userId }, process.env.REFRESH_SECRET, {
    expiresIn: '7d'
  });
  return { accessToken, refreshToken };
};

exports.register = async (req, res) => {
  const { name, email, password } = req.body;

  const exists = await User.findOne({ email });
  if (exists) return res.status(400).json({ error: 'Email already registered' });

  const hashedPassword = await bcrypt.hash(password, 12);
  const user = await User.create({ name, email, password: hashedPassword });

  const { accessToken, refreshToken } = generateTokens(user._id);

  // Store refresh token in httpOnly cookie
  res.cookie('refreshToken', refreshToken, {
    httpOnly: true,
    secure: process.env.NODE_ENV === 'production',
    sameSite: 'strict',
    maxAge: 7 * 24 * 60 * 60 * 1000 // 7 days
  });

  res.status(201).json({
    user: { id: user._id, name: user.name, email: user.email },
    accessToken
  });
};

exports.login = async (req, res) => {
  const { email, password } = req.body;

  const user = await User.findOne({ email }).select('+password');
  if (!user || !(await bcrypt.compare(password, user.password))) {
    return res.status(401).json({ error: 'Invalid credentials' });
  }

  const { accessToken, refreshToken } = generateTokens(user._id);

  res.cookie('refreshToken', refreshToken, {
    httpOnly: true,
    secure: process.env.NODE_ENV === 'production',
    sameSite: 'strict',
    maxAge: 7 * 24 * 60 * 60 * 1000
  });

  res.json({
    user: { id: user._id, name: user.name, email: user.email },
    accessToken
  });
};

exports.refreshToken = async (req, res) => {
  const { refreshToken } = req.cookies;
  if (!refreshToken) return res.status(401).json({ error: 'No refresh token' });

  try {
    const decoded = jwt.verify(refreshToken, process.env.REFRESH_SECRET);
    const { accessToken, refreshToken: newRefreshToken } = generateTokens(decoded.id);

    res.cookie('refreshToken', newRefreshToken, {
      httpOnly: true,
      secure: process.env.NODE_ENV === 'production',
      sameSite: 'strict',
      maxAge: 7 * 24 * 60 * 60 * 1000
    });

    res.json({ accessToken });
  } catch (error) {
    res.status(401).json({ error: 'Invalid refresh token' });
  }
};

exports.logout = async (req, res) => {
  res.clearCookie('refreshToken');
  res.json({ message: 'Logged out' });
};

// middleware/auth.js
module.exports = async (req, res, next) => {
  const authHeader = req.headers.authorization;
  if (!authHeader?.startsWith('Bearer ')) {
    return res.status(401).json({ error: 'Access token required' });
  }

  try {
    const token = authHeader.split(' ')[1];
    const decoded = jwt.verify(token, process.env.JWT_SECRET);
    req.user = { id: decoded.id };
    next();
  } catch (error) {
    if (error.name === 'TokenExpiredError') {
      return res.status(401).json({ error: 'Token expired', code: 'TOKEN_EXPIRED' });
    }
    return res.status(401).json({ error: 'Invalid token' });
  }
};
```

**React Auth Context:**

```jsx
// context/AuthContext.jsx
import { createContext, useContext, useState, useEffect, useCallback } from 'react';
import axios from '../utils/axios';

const AuthContext = createContext();

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // Set up axios interceptor for token refresh
  useEffect(() => {
    const interceptor = axios.interceptors.response.use(
      (response) => response,
      async (error) => {
        const originalRequest = error.config;

        if (error.response?.status === 401 &&
            error.response?.data?.code === 'TOKEN_EXPIRED' &&
            !originalRequest._retry) {
          originalRequest._retry = true;

          try {
            const { data } = await axios.post('/api/auth/refresh');
            localStorage.setItem('accessToken', data.accessToken);
            originalRequest.headers.Authorization = `Bearer ${data.accessToken}`;
            return axios(originalRequest);
          } catch (refreshError) {
            setUser(null);
            localStorage.removeItem('accessToken');
            return Promise.reject(refreshError);
          }
        }

        return Promise.reject(error);
      }
    );

    return () => axios.interceptors.response.eject(interceptor);
  }, []);

  // Check if user is logged in on mount
  useEffect(() => {
    const token = localStorage.getItem('accessToken');
    if (token) {
      axios.get('/api/auth/me')
        .then(({ data }) => setUser(data.user))
        .catch(() => localStorage.removeItem('accessToken'))
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  const login = useCallback(async (email, password) => {
    const { data } = await axios.post('/api/auth/login', { email, password });
    localStorage.setItem('accessToken', data.accessToken);
    setUser(data.user);
    return data.user;
  }, []);

  const logout = useCallback(async () => {
    await axios.post('/api/auth/logout');
    localStorage.removeItem('accessToken');
    setUser(null);
  }, []);

  return (
    <AuthContext.Provider value={{ user, loading, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);

// Protected Route
function ProtectedRoute({ children }) {
  const { user, loading } = useAuth();
  if (loading) return <Spinner />;
  if (!user) return <Navigate to="/login" />;
  return children;
}
```

---

### 3.3 Real-Time Features

#### Live Collaboration (e.g., shared document editing)

```javascript
// Server: real-time cursors and updates
io.on('connection', (socket) => {
  socket.on('join_document', ({ docId }) => {
    socket.join(docId);
    // Notify others
    socket.to(docId).emit('user_joined', {
      userId: socket.userId,
      name: socket.userName
    });
  });

  socket.on('cursor_move', ({ docId, position }) => {
    socket.to(docId).emit('cursor_update', {
      userId: socket.userId,
      position
    });
  });

  socket.on('content_change', ({ docId, delta }) => {
    // Broadcast to all others in the document
    socket.to(docId).emit('content_update', {
      userId: socket.userId,
      delta
    });

    // Persist change (debounced on the server or client)
    saveDocument(docId, delta);
  });
});
```

#### Live Dashboard with Server-Sent Events

```javascript
// Server: SSE endpoint (alternative to WebSocket for one-way data)
app.get('/api/dashboard/stream', auth, (req, res) => {
  res.setHeader('Content-Type', 'text/event-stream');
  res.setHeader('Cache-Control', 'no-cache');
  res.setHeader('Connection', 'keep-alive');

  const sendEvent = (data) => {
    res.write(`data: ${JSON.stringify(data)}\n\n`);
  };

  // Send initial data
  sendEvent({ type: 'init', data: getMetrics() });

  // Send updates every 5 seconds
  const interval = setInterval(() => {
    sendEvent({ type: 'update', data: getMetrics() });
  }, 5000);

  req.on('close', () => {
    clearInterval(interval);
  });
});

// Client: React hook for SSE
function useSSE(url) {
  const [data, setData] = useState(null);

  useEffect(() => {
    const eventSource = new EventSource(url);
    eventSource.onmessage = (event) => {
      setData(JSON.parse(event.data));
    };
    eventSource.onerror = () => eventSource.close();
    return () => eventSource.close();
  }, [url]);

  return data;
}
```

---

### 3.4 File Handling

#### Image Upload with Preview and Compression

```jsx
function ImageUpload({ onUpload }) {
  const [preview, setPreview] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);

  const compressImage = async (file, maxWidth = 1200) => {
    return new Promise((resolve) => {
      const reader = new FileReader();
      reader.onload = (e) => {
        const img = new Image();
        img.onload = () => {
          const canvas = document.createElement('canvas');
          const ratio = Math.min(maxWidth / img.width, 1);
          canvas.width = img.width * ratio;
          canvas.height = img.height * ratio;

          const ctx = canvas.getContext('2d');
          ctx.drawImage(img, 0, 0, canvas.width, canvas.height);

          canvas.toBlob(resolve, 'image/jpeg', 0.8);
        };
        img.src = e.target.result;
      };
      reader.readAsDataURL(file);
    });
  };

  const handleFileChange = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    // Validate
    if (!file.type.startsWith('image/')) {
      alert('Please select an image file');
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      alert('File must be under 10MB');
      return;
    }

    // Preview
    setPreview(URL.createObjectURL(file));

    // Compress and upload
    setUploading(true);
    const compressed = await compressImage(file);

    const formData = new FormData();
    formData.append('image', compressed, file.name);

    try {
      const { data } = await axios.post('/api/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress: (e) => setProgress(Math.round((e.loaded * 100) / e.total))
      });
      onUpload(data.url);
    } catch (err) {
      alert('Upload failed');
    } finally {
      setUploading(false);
      setProgress(0);
    }
  };

  return (
    <div>
      <input type="file" accept="image/*" onChange={handleFileChange} />
      {preview && <img src={preview} alt="Preview" style={{ maxWidth: 200 }} />}
      {uploading && <progress value={progress} max={100}>{progress}%</progress>}
    </div>
  );
}
```

---

### 3.5 Search with Autocomplete

```javascript
// Server: Search endpoint with debounce-friendly design
app.get('/api/search', async (req, res) => {
  const { q, type = 'all', limit = 10 } = req.query;

  if (!q || q.length < 2) {
    return res.json({ results: [] });
  }

  const regex = new RegExp(q, 'i');

  const queries = [];

  if (type === 'all' || type === 'products') {
    queries.push(
      Product.find(
        { $text: { $search: q } },
        { score: { $meta: 'textScore' } }
      )
      .sort({ score: { $meta: 'textScore' } })
      .limit(limit)
      .select('name price images category')
      .lean()
      .then(results => results.map(r => ({ ...r, type: 'product' })))
    );
  }

  if (type === 'all' || type === 'users') {
    queries.push(
      User.find({ name: regex })
        .limit(limit)
        .select('name avatar')
        .lean()
        .then(results => results.map(r => ({ ...r, type: 'user' })))
    );
  }

  const results = (await Promise.all(queries)).flat();
  res.json({ results });
});
```

```jsx
// Client: Autocomplete with debounce
import { useState, useEffect, useRef } from 'react';

function useDebounce(value, delay = 300) {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const timer = setTimeout(() => setDebounced(value), delay);
    return () => clearTimeout(timer);
  }, [value, delay]);
  return debounced;
}

function SearchAutocomplete() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [isOpen, setIsOpen] = useState(false);
  const [selectedIndex, setSelectedIndex] = useState(-1);
  const debouncedQuery = useDebounce(query, 300);
  const inputRef = useRef();

  useEffect(() => {
    if (debouncedQuery.length < 2) {
      setResults([]);
      return;
    }

    const controller = new AbortController();

    axios.get(`/api/search?q=${encodeURIComponent(debouncedQuery)}`, {
      signal: controller.signal
    })
    .then(({ data }) => {
      setResults(data.results);
      setIsOpen(true);
    })
    .catch(() => {}); // Ignore aborted requests

    return () => controller.abort();
  }, [debouncedQuery]);

  const handleKeyDown = (e) => {
    switch (e.key) {
      case 'ArrowDown':
        e.preventDefault();
        setSelectedIndex(prev => Math.min(prev + 1, results.length - 1));
        break;
      case 'ArrowUp':
        e.preventDefault();
        setSelectedIndex(prev => Math.max(prev - 1, -1));
        break;
      case 'Enter':
        if (selectedIndex >= 0) {
          handleSelect(results[selectedIndex]);
        }
        break;
      case 'Escape':
        setIsOpen(false);
        break;
    }
  };

  const handleSelect = (result) => {
    setQuery(result.name);
    setIsOpen(false);
    // Navigate or perform action
  };

  return (
    <div className="search-autocomplete">
      <input
        ref={inputRef}
        type="text"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        onKeyDown={handleKeyDown}
        onFocus={() => results.length > 0 && setIsOpen(true)}
        onBlur={() => setTimeout(() => setIsOpen(false), 200)}
        placeholder="Search products, users..."
        role="combobox"
        aria-expanded={isOpen}
        aria-autocomplete="list"
      />
      {isOpen && results.length > 0 && (
        <ul className="suggestions" role="listbox">
          {results.map((result, index) => (
            <li
              key={result._id}
              role="option"
              aria-selected={index === selectedIndex}
              className={index === selectedIndex ? 'selected' : ''}
              onMouseDown={() => handleSelect(result)}
              onMouseEnter={() => setSelectedIndex(index)}
            >
              {result.type === 'product' ? (
                <div className="product-suggestion">
                  <img src={result.images?.[0]} alt="" />
                  <span>{result.name}</span>
                  <span className="price">${result.price}</span>
                </div>
              ) : (
                <div className="user-suggestion">
                  <img src={result.avatar} alt="" />
                  <span>{result.name}</span>
                </div>
              )}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
```

---

## Quick Reference: System Design Interview Framework

When you get any system design question, follow this framework:

```
Step 1: Requirements (3-5 min)
  - Functional requirements (what the system does)
  - Non-functional requirements (scale, latency, availability)
  - Capacity estimates (users, storage, bandwidth)

Step 2: High-Level Design (5-10 min)
  - Draw the architecture (clients, servers, databases, caches)
  - Identify the main components and how they interact
  - Choose between REST vs WebSocket, SQL vs NoSQL

Step 3: Deep Dive (10-15 min)
  - API design (endpoints, request/response)
  - Database schema (collections, indexes)
  - Core algorithms (feed ranking, URL encoding)
  - Data flow for key operations

Step 4: Scaling (5-10 min)
  - Identify bottlenecks
  - Add caching, load balancing, sharding
  - Discuss trade-offs for each decision

Step 5: Wrap-Up (2-3 min)
  - Summarize key decisions
  - Mention monitoring, logging, alerting
  - Discuss what you would improve given more time
```

---

**Next Chapter:** [Chapter 10 - Mock Interview Practice](./Chapter_10_Mock_Interview_Practice.md)
