# Module 11 — Monitoring & Observability

## Learning Objectives
- Understand the 3 pillars of observability (logs, metrics, traces)
- Set up Prometheus for metrics collection
- Build Grafana dashboards
- Implement the ELK Stack for log management
- Create effective alerting strategies

> **Why Monitoring?** You deployed your MERN app. It's running. But IS it running well? Are users experiencing errors? Is the database slow? Monitoring answers these questions 24/7.

---

## 11.1 Observability vs Monitoring

```
Monitoring:    "Is my system UP?"      (known unknowns)
Observability: "WHY is my system slow?" (unknown unknowns)
```

### The 3 Pillars of Observability
```
┌─────────────────────────────────────────────┐
│              OBSERVABILITY                   │
│                                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  LOGS    │  │ METRICS  │  │ TRACES   │   │
│  │          │  │          │  │          │   │
│  │ What     │  │ How much │  │ Where    │   │
│  │ happened │  │ / how    │  │ time is  │   │
│  │          │  │ many     │  │ spent    │   │
│  │ Error    │  │ CPU: 85% │  │ API→DB   │   │
│  │ messages │  │ Req/s: 1k│  │ 200ms    │   │
│  │ Events   │  │ Errors:5%│  │          │   │
│  └──────────┘  └──────────┘  └──────────┘   │
│                                              │
│  Tools:        Tools:        Tools:          │
│  ELK Stack     Prometheus    Jaeger          │
│  Fluentd       Grafana       Zipkin          │
│  CloudWatch    Datadog       AWS X-Ray       │
└──────────────────────────────────────────────┘
```

### MERN Analogy
- **Logs**: `console.log()` and `console.error()` — but structured and centralized
- **Metrics**: Like counting how many API requests you get per second
- **Traces**: Following a request from React → Express → MongoDB and back

---

## 11.2 Prometheus (Metrics)

### Architecture
```
┌────────────┐     scrapes      ┌──────────────────┐
│ Prometheus │◀─────────────────│ Your API          │
│ Server     │  /metrics        │ (with metrics     │
│            │                  │  endpoint)         │
│ ┌────────┐ │                  └──────────────────┘
│ │ TSDB   │ │     scrapes      ┌──────────────────┐
│ │(storage)│ │◀─────────────────│ Node Exporter    │
│ └────────┘ │                  │ (system metrics)  │
│            │                  └──────────────────┘
│ ┌────────┐ │
│ │ Alert  │─────→ AlertManager ──→ Slack/Email/PagerDuty
│ │ Rules  │ │
│ └────────┘ │
└──────┬─────┘
       │ query
┌──────▼─────┐
│  Grafana   │  ← Beautiful dashboards
└────────────┘
```

### Docker Compose Setup
```yaml
# docker-compose.monitoring.yml
version: '3.8'

services:
  prometheus:
    image: prom/prometheus:latest
    container_name: prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus-data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.retention.time=15d'

  grafana:
    image: grafana/grafana:latest
    container_name: grafana
    ports:
      - "3001:3000"
    volumes:
      - grafana-data:/var/lib/grafana
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin123

  node-exporter:
    image: prom/node-exporter:latest
    container_name: node-exporter
    ports:
      - "9100:9100"

volumes:
  prometheus-data:
  grafana-data:
```

### Prometheus Configuration
```yaml
# prometheus/prometheus.yml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  - "alert_rules.yml"

alerting:
  alertmanagers:
    - static_configs:
        - targets: ['alertmanager:9093']

scrape_configs:
  - job_name: 'api'
    static_configs:
      - targets: ['api:5000']

  - job_name: 'node-exporter'
    static_configs:
      - targets: ['node-exporter:9100']
```

### Adding Metrics to Your Express API
```javascript
// npm install prom-client
const promClient = require('prom-client');

// Collect default metrics (CPU, memory, etc.)
promClient.collectDefaultMetrics();

// Custom metrics
const httpRequestDuration = new promClient.Histogram({
  name: 'http_request_duration_seconds',
  help: 'Duration of HTTP requests in seconds',
  labelNames: ['method', 'route', 'status_code'],
  buckets: [0.01, 0.05, 0.1, 0.5, 1, 5]
});

const httpRequestsTotal = new promClient.Counter({
  name: 'http_requests_total',
  help: 'Total HTTP requests',
  labelNames: ['method', 'route', 'status_code']
});

// Middleware to track metrics
app.use((req, res, next) => {
  const start = Date.now();
  res.on('finish', () => {
    const duration = (Date.now() - start) / 1000;
    httpRequestDuration.observe(
      { method: req.method, route: req.route?.path || req.path, status_code: res.statusCode },
      duration
    );
    httpRequestsTotal.inc(
      { method: req.method, route: req.route?.path || req.path, status_code: res.statusCode }
    );
  });
  next();
});

// Metrics endpoint
app.get('/metrics', async (req, res) => {
  res.set('Content-Type', promClient.register.contentType);
  res.end(await promClient.register.metrics());
});
```

### PromQL (Prometheus Query Language)
```promql
# Request rate (requests per second)
rate(http_requests_total[5m])

# 95th percentile response time
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))

# Error rate
sum(rate(http_requests_total{status_code=~"5.."}[5m]))
/ sum(rate(http_requests_total[5m])) * 100

# CPU usage
100 - (avg(rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)

# Memory usage
node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes
```

---

## 11.3 Grafana (Dashboards)

### Key Dashboard Panels for a MERN App

**RED Method (for services):**
- **R**ate: Request throughput (req/s)
- **E**rrors: Error rate (%)
- **D**uration: Latency (p50, p95, p99)

**USE Method (for infrastructure):**
- **U**tilization: How busy (CPU %, Memory %)
- **S**aturation: How overloaded (queue depth)
- **E**rrors: Error count

### Example Dashboard Layout
```
┌────────────────────────────────────────────────┐
│              MERN App Dashboard                │
├────────────┬────────────┬──────────────────────┤
│ Request    │ Error Rate │ Response Time        │
│ Rate       │            │ (p50, p95, p99)      │
│ 1.2k/s     │ 0.5%       │ 45ms / 120ms / 500ms │
├────────────┴────────────┴──────────────────────┤
│     Request Rate Over Time (graph)             │
├────────────────────────────────────────────────┤
│     Response Time Distribution (heatmap)       │
├────────────┬────────────┬──────────────────────┤
│ CPU Usage  │ Memory     │ Disk I/O             │
│ 45%        │ 68%        │ 120 MB/s             │
├────────────┴────────────┴──────────────────────┤
│     Top 10 Slowest Endpoints (table)           │
└────────────────────────────────────────────────┘
```

---

## 11.4 ELK Stack (Log Management)

```
Elasticsearch + Logstash + Kibana

┌─────────┐    ┌──────────┐    ┌───────────────┐    ┌─────────┐
│  Apps   │───→│ Logstash  │───→│ Elasticsearch │◀───│ Kibana  │
│ (logs)  │    │ (process) │    │ (store/index) │    │ (view)  │
└─────────┘    └──────────┘    └───────────────┘    └─────────┘
```

### Structured Logging in Express
```javascript
// npm install winston
const winston = require('winston');

const logger = winston.createLogger({
  level: 'info',
  format: winston.format.combine(
    winston.format.timestamp(),
    winston.format.json()
  ),
  transports: [
    new winston.transports.File({ filename: 'logs/error.log', level: 'error' }),
    new winston.transports.File({ filename: 'logs/combined.log' }),
    new winston.transports.Console({ format: winston.format.simple() })
  ]
});

// Use in your app
logger.info('User logged in', { userId: user.id, ip: req.ip });
logger.error('Database connection failed', { error: err.message, stack: err.stack });
logger.warn('Rate limit approaching', { currentRate: 450, limit: 500 });
```

### Log Output (Structured JSON)
```json
{
  "timestamp": "2026-03-28T10:30:00.000Z",
  "level": "error",
  "message": "Database connection failed",
  "error": "MongoNetworkError: connection refused",
  "service": "api",
  "requestId": "req-abc-123"
}
```

---

## 11.5 Alerting

### Alert Rules (Prometheus)
```yaml
# alert_rules.yml
groups:
  - name: api-alerts
    rules:
      - alert: HighErrorRate
        expr: sum(rate(http_requests_total{status_code=~"5.."}[5m])) / sum(rate(http_requests_total[5m])) > 0.05
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "High error rate detected"
          description: "Error rate is {{ $value | humanizePercentage }} (threshold: 5%)"

      - alert: HighLatency
        expr: histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m])) > 1
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High latency detected"
          description: "95th percentile latency is {{ $value }}s"

      - alert: HighCPU
        expr: 100 - (avg(rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100) > 80
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "CPU usage above 80%"

      - alert: InstanceDown
        expr: up == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Instance {{ $labels.instance }} is down"
```

### Alerting Best Practices
1. **Alert on symptoms, not causes** (alert on "high error rate" not "CPU is 80%")
2. **Set appropriate thresholds** (avoid alert fatigue)
3. **Include runbooks** in alert annotations
4. **Escalation paths**: Warning → Slack, Critical → PagerDuty
5. **Silence during maintenance**

---

## Hands-On Labs

### Lab 1: Prometheus + Grafana Setup
1. Deploy Prometheus and Grafana using Docker Compose
2. Add Node Exporter for system metrics
3. Create a basic Grafana dashboard showing CPU, memory, disk

### Lab 2: Application Metrics
1. Add Prometheus metrics to an Express API
2. Track request rate, error rate, and duration
3. Build a Grafana dashboard for these metrics

### Lab 3: Log Management
1. Set up structured logging with Winston
2. Deploy ELK Stack with Docker Compose
3. Ship logs to Elasticsearch
4. Create Kibana dashboards for log analysis

### Lab 4: Alerting
1. Configure Prometheus alert rules
2. Set up AlertManager with Slack notifications
3. Simulate a failure and verify alert fires
4. Create a basic runbook for the alert

---

## Quiz

1. What are the 3 pillars of observability?
2. What does Prometheus scrape from your application?
3. Write a PromQL query for "requests per second with 5xx status"
4. What is the RED method?
5. Why should you "alert on symptoms, not causes"?

---

**Previous: [10 — Cloud AWS ←](../10-Cloud-AWS/README.md) | Next: [12 — Security →](../12-Security/README.md)**
