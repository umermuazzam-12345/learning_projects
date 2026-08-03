# Module 10 — CI/CD, Monitoring, Logging & Reliability

**Goal:** ship safely on every merge and observe the system in production.
**Time:** ~3 weeks · **Prereq:** Modules 08–09.

---

## Lesson 10.1 — CI/CD concepts

- **CI (Continuous Integration)**: every push runs lint → test → build → security scan. Catch problems before merge.
- **CD (Continuous Delivery/Deployment)**: automatically build an artifact and deploy it (to staging always; to prod automatically or behind one approval).

Pipeline stages:
```
checkout → install (cached) → lint → unit+integration tests → build image → scan → push → deploy → smoke test
```

### GitHub Actions pipeline

```yaml
# .github/workflows/ci-cd.yml
name: ci-cd
on:
  push: { branches: [main] }
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    services:                                  # spin up real deps for integration tests
      mongo: { image: mongo:7, ports: ['27017:27017'] }
      redis: { image: redis:7, ports: ['6379:6379'] }
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: 20, cache: npm }  # cache node_modules between runs
      - run: npm ci
      - run: npm run lint
      - run: npm test
        env: { MONGO_URL: mongodb://localhost:27017/test, REDIS_URL: redis://localhost:6379 }

  build-deploy:
    needs: test
    if: github.ref == 'refs/heads/main'        # only deploy from main
    runs-on: ubuntu-latest
    environment: production                     # enables required reviewers / secrets scoping
    steps:
      - uses: actions/checkout@v4
      - run: docker build -t $REGISTRY/myapi:${{ github.sha }} .
      - run: trivy image --exit-code 1 --severity HIGH,CRITICAL $REGISTRY/myapi:${{ github.sha }}
      - run: docker push $REGISTRY/myapi:${{ github.sha }}
      - run: ./deploy.sh ${{ github.sha }}      # kubectl set image / ecs update-service
```

### Deployment strategies
- **Rolling** (default in K8s): replace Pods gradually.
- **Blue-green**: run new version alongside old, switch traffic at once; instant rollback.
- **Canary**: send a small % of traffic to the new version, watch metrics, then ramp up.
- **Feature flags**: deploy code dark, enable per user/percentage without redeploying.
- **DB migrations**: run as a pipeline step; make them **backward-compatible** (expand → migrate → contract) so old and new code coexist during rollout.

---

## Lesson 10.2 — The three pillars of observability

| Pillar | Question it answers | Tool |
|--------|---------------------|------|
| **Logs** | What happened in this request? | pino → Loki / ELK / CloudWatch |
| **Metrics** | How is the system behaving over time? | Prometheus → Grafana |
| **Traces** | Where did the time go across services? | OpenTelemetry → Jaeger |

### Structured logging with correlation IDs

```js
const pino = require('pino');
const logger = pino({ level: process.env.LOG_LEVEL || 'info' });

app.use((req, res, next) => {
  req.id = req.headers['x-request-id'] || crypto.randomUUID();
  req.log = logger.child({ requestId: req.id });   // every log line carries the request id
  res.setHeader('x-request-id', req.id);
  next();
});

// usage
req.log.info({ userId }, 'fetched user');
// JSON logs are machine-parseable → searchable/filterable in your log platform.
```
Log levels: `error` (needs attention) > `warn` > `info` (key events) > `debug` (dev only). Never log secrets/PII. Propagate the request id to downstream services so a single id traces a request end-to-end.

### Metrics with Prometheus

```js
const client = require('prom-client');
client.collectDefaultMetrics();                    // process/event-loop metrics
const httpDuration = new client.Histogram({
  name: 'http_request_duration_seconds',
  help: 'request duration',
  labelNames: ['method', 'route', 'status'],
});
app.use((req, res, next) => {
  const end = httpDuration.startTimer();
  res.on('finish', () => end({ method: req.method, route: req.route?.path || req.path, status: res.statusCode }));
  next();
});
app.get('/metrics', async (req, res) => { res.set('Content-Type', client.register.contentType); res.end(await client.register.metrics()); });
```
Grafana scrapes `/metrics` and dashboards it. Track the **RED** method (Rate, Errors, Duration) for services and **USE** (Utilization, Saturation, Errors) for resources.

### Distributed tracing
OpenTelemetry auto-instruments Express/Mongo/Redis → spans show time spent in each hop. Essential once you have multiple services.

---

## Lesson 10.3 — Reliability: SLI/SLO & alerting

- **SLI** (indicator): a measured number, e.g. "99th-percentile latency", "% of 200 responses".
- **SLO** (objective): the target, e.g. "99.9% of requests succeed over 30 days".
- **SLA**: the contractual promise (with penalties).
- **Error budget**: `1 - SLO`. If you're within budget, ship features; if you've burned it, focus on reliability.
- **Alert on symptoms users feel** (error rate, latency), not every internal metric — avoid alert fatigue. Page only on actionable, urgent conditions.

---

## Practice

1. **Pipeline.** Build the GitHub Actions workflow: lint + tests (with Mongo/Redis services) on every PR; on merge to main, build + scan + push the image and deploy. Add branch protection requiring the checks.
2. **Structured logs.** Add pino with per-request correlation IDs; propagate `x-request-id`; ship logs somewhere centralized (even just a file + `docker logs` to start).
3. **Metrics + dashboard.** Expose `/metrics`; run Prometheus + Grafana locally (Compose); build a dashboard with request rate, error rate, p95 latency. Add one alert (error rate > 5% for 5 min).
4. **Canary (stretch).** Describe (or implement in K8s) a canary rollout for your API and what metric you'd watch before ramping.

---

## Solutions (sketches)

- **1.** See Lesson 10.1; the `services:` block gives tests a real DB; `needs: test` + `if: main` gates deploy.
- **2.** See the pino middleware; in Compose add a log driver or a Loki/Promtail sidecar.
- **3.** `prom-client` histogram → Grafana panel `histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket[5m])) by (le))` for p95.

---

## ✅ Checkpoint

- [ ] A push to main runs tests and safely deploys without manual steps.
- [ ] Every request emits structured logs with a correlation id you can trace end-to-end.
- [ ] You expose metrics and have a Grafana dashboard with rate/errors/p95.
- [ ] You can define an SLO + error budget and set a symptom-based alert.
- [ ] You can explain rolling vs blue-green vs canary and backward-compatible migrations.

Next → [Module 11 — Testing & Performance](phase-11-testing-performance.md)
