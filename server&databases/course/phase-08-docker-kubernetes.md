# Module 08 — Docker & Kubernetes

**Goal:** containerize your stack and run it on Kubernetes.
**Time:** ~4 weeks · **Prereq:** Modules 01–06.

---

## Lesson 8.1 — Docker fundamentals

- **Image**: an immutable blueprint (layers). **Container**: a running instance of an image.
- Each Dockerfile instruction = a cached layer. Order from least- to most-frequently-changing for cache hits.

### A production-grade Node Dockerfile (multi-stage, small, non-root)

```dockerfile
# ---- build stage ----
FROM node:20-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci                      # reproducible install from lockfile
COPY . .
RUN npm run build               # if using TypeScript

# ---- runtime stage ----
FROM node:20-alpine AS runtime
WORKDIR /app
ENV NODE_ENV=production
COPY package*.json ./
RUN npm ci --omit=dev           # no dev deps in the final image
COPY --from=build /app/dist ./dist
USER node                       # don't run as root
EXPOSE 3000
CMD ["node", "dist/server.js"]
```

Why multi-stage: the final image carries only runtime deps + built code — smaller (often <150MB), faster to pull, smaller attack surface. Add a `.dockerignore` (`node_modules`, `.git`, `.env`).

```bash
docker build -t myapi:1.0 .
docker run -p 3000:3000 --env-file .env myapi:1.0
docker scan myapi:1.0          # or trivy image myapi:1.0  → vulnerabilities
```

### Local multi-service dev with Compose

```yaml
# docker-compose.yml
services:
  api:
    build: .
    ports: ["3000:3000"]
    environment:
      MONGO_URL: mongodb://mongo:27017/app
      REDIS_URL: redis://redis:6379
    depends_on: [mongo, redis]
  mongo:
    image: mongo:7
    volumes: ["mongo-data:/data/db"]
  redis:
    image: redis:7
volumes:
  mongo-data:
```
```bash
docker compose up --build      # api + mongo + redis, networked by service name
```

---

## Lesson 8.2 — Kubernetes: why & what

When you have many containers across many machines, you need orchestration: scheduling, self-healing, scaling, rolling updates, service discovery. That's Kubernetes.

Core objects:
- **Pod** — one or more containers, the smallest deployable unit.
- **Deployment** — declares desired replicas of a Pod; handles rollouts/rollbacks/self-healing.
- **Service** — stable network endpoint + load balancing across Pods (ClusterIP/NodePort/LoadBalancer).
- **Ingress** — HTTP routing + TLS from outside into Services.
- **ConfigMap / Secret** — config and sensitive data injected as env/volumes.
- **HPA** — Horizontal Pod Autoscaler scales replicas on CPU/custom metrics.

---

## Lesson 8.3 — Deploying the API

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata: { name: api }
spec:
  replicas: 3
  selector: { matchLabels: { app: api } }
  template:
    metadata: { labels: { app: api } }
    spec:
      containers:
        - name: api
          image: myapi:1.0
          ports: [{ containerPort: 3000 }]
          envFrom:
            - configMapRef: { name: api-config }
            - secretRef: { name: api-secrets }
          resources:                          # scheduler needs these; prevents noisy neighbors
            requests: { cpu: "100m", memory: "128Mi" }
            limits:   { cpu: "500m", memory: "256Mi" }
          readinessProbe:                      # don't send traffic until ready
            httpGet: { path: /healthz, port: 3000 }
            initialDelaySeconds: 5
          livenessProbe:                       # restart if wedged
            httpGet: { path: /healthz, port: 3000 }
            initialDelaySeconds: 15
---
apiVersion: v1
kind: Service
metadata: { name: api }
spec:
  selector: { app: api }
  ports: [{ port: 80, targetPort: 3000 }]
```

```bash
kubectl apply -f deployment.yaml
kubectl get pods                       # watch them come up
kubectl logs -f deploy/api
kubectl rollout status deploy/api
kubectl rollout undo deploy/api        # rollback
kubectl scale deploy/api --replicas=5
```

**Health endpoints your app must expose** (tie back to Module 01 graceful shutdown):
```js
app.get('/healthz', (req, res) => res.sendStatus(200));                 // liveness
app.get('/readyz', (req, res) => res.sendStatus(dbReady ? 200 : 503));  // readiness
```

- **Rolling update**: change the image, `kubectl apply` → K8s replaces Pods gradually (readiness gates ensure zero downtime).
- **HPA**: `kubectl autoscale deploy/api --cpu-percent=70 --min=3 --max=10`.
- **Helm**: package these manifests as a reusable, parameterized chart for multiple environments.

---

## Practice

1. **Containerize.** Write a multi-stage Dockerfile for your Tasks/Auth API; get the final image under ~150MB, running as non-root. Add `.dockerignore`. Scan it (trivy).
2. **Compose.** Run api + mongo + redis with `docker compose up`; confirm the API reaches Mongo/Redis by service name.
3. **Local cluster.** Install `kind` or `minikube`. Deploy the API with a Deployment (3 replicas), Service, ConfigMap, Secret, readiness + liveness probes.
4. **Add Ingress + TLS** routing `api.localtest.me` to your Service.
5. **Operate it.** Trigger a rolling update (bump the image tag), watch it, then `rollout undo`. Configure an HPA and load it to see it scale.

---

## Solutions (sketches)

- **1.** See Lesson 8.1 Dockerfile; `USER node` + `--omit=dev` are the key bits. Verify size with `docker images`.
- **3.** `kind create cluster`; `kubectl create configmap api-config --from-env-file=.env`; `kubectl create secret generic api-secrets --from-literal=...`; apply the manifests; expose health endpoints so probes pass.
- **5.** Edit `image: myapi:1.1`, `kubectl apply`, observe Pods cycle with no dropped requests (because of readiness probes + graceful shutdown).

---

## ✅ Checkpoint

- [ ] You can write a small, secure, multi-stage Dockerfile and explain each stage.
- [ ] You can spin up your whole stack locally with Compose.
- [ ] You can deploy to Kubernetes with Deployment/Service/Ingress/ConfigMap/Secret + probes.
- [ ] You can perform a zero-downtime rolling update and a rollback.
- [ ] You understand requests/limits and HPA autoscaling.

Next → [Module 09 — Cloud & IaC](phase-09-cloud.md)
