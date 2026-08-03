# Module 06 — Container Orchestration with Kubernetes

## Learning Objectives
- Understand why Kubernetes exists and what it solves
- Master core Kubernetes objects (Pods, Deployments, Services)
- Deploy applications to a Kubernetes cluster
- Manage scaling, updates, and rollbacks
- Use Helm for package management

> **Why Kubernetes?** Docker runs containers. Kubernetes runs containers at scale — hundreds of containers across many machines, with self-healing, auto-scaling, and zero-downtime deployments.

---

## 6.1 Why Kubernetes?

### The Problem Docker Alone Can't Solve
```
Single server with Docker:
┌──────────────────────────┐
│  Container 1 (API)       │ ← What if this crashes?
│  Container 2 (Frontend)  │ ← What if you need 10 of these?
│  Container 3 (MongoDB)   │ ← What if the server runs out of memory?
└──────────────────────────┘

Questions Docker alone can't answer:
- How do I run my app across multiple servers?
- How do I auto-restart crashed containers?
- How do I scale from 1 to 100 instances?
- How do I deploy new versions with zero downtime?
- How do I route traffic to healthy instances only?
```

### Kubernetes Answers All of These
```
Kubernetes Cluster:
┌─────────────────────────────────────────────────┐
│  Control Plane (Brain)                          │
│  ┌──────────┐ ┌─────────┐ ┌──────────────────┐ │
│  │API Server│ │Scheduler│ │Controller Manager│ │
│  └──────────┘ └─────────┘ └──────────────────┘ │
└────────────────────┬────────────────────────────┘
                     │ manages
     ┌───────────────┼───────────────┐
     ▼               ▼               ▼
┌─────────┐    ┌─────────┐    ┌─────────┐
│ Node 1  │    │ Node 2  │    │ Node 3  │
│┌──┐┌──┐│    │┌──┐┌──┐│    │┌──┐┌──┐│
││P1││P2││    ││P3││P4││    ││P5││P6││
│└──┘└──┘│    │└──┘└──┘│    │└──┘└──┘│
└─────────┘    └─────────┘    └─────────┘
   Workers (Muscle)
```

---

## 6.2 Kubernetes Architecture

### Control Plane Components
| Component | Purpose |
|-----------|---------|
| **API Server** | Front door — all communication goes through here |
| **etcd** | Key-value store — cluster's database (desired state) |
| **Scheduler** | Decides which node to place new pods on |
| **Controller Manager** | Ensures actual state matches desired state |

### Worker Node Components
| Component | Purpose |
|-----------|---------|
| **kubelet** | Agent on each node — manages pods |
| **kube-proxy** | Networking — routes traffic to pods |
| **Container Runtime** | Runs containers (containerd, Docker) |

### MERN Analogy:
- **API Server** = Your Express API (entry point for all requests)
- **etcd** = MongoDB (stores all the state)
- **Scheduler** = A load balancer deciding where to put things
- **kubelet** = `pm2` managing your Node.js processes

---

## 6.3 Setting Up Kubernetes Locally

### Option 1: Minikube (Recommended for Learning)
```bash
# Install minikube
# Windows (with chocolatey)
choco install minikube

# Start cluster
minikube start

# Check status
minikube status
kubectl cluster-info
```

### Option 2: Docker Desktop
```
Docker Desktop → Settings → Kubernetes → Enable Kubernetes
```

### Option 3: kind (Kubernetes IN Docker)
```bash
# Install kind
go install sigs.k8s.io/kind@latest

# Create cluster
kind create cluster --name devops-lab
```

### kubectl — The Kubernetes CLI
```bash
# Install kubectl
# Comes with Docker Desktop or install separately

# Verify
kubectl version
kubectl cluster-info
kubectl get nodes
```

---

## 6.4 Core Kubernetes Objects

### Pod — The Smallest Unit
```yaml
# pod.yaml
apiVersion: v1
kind: Pod
metadata:
  name: my-api
  labels:
    app: my-api
spec:
  containers:
    - name: api
      image: node:20-alpine
      ports:
        - containerPort: 5000
      env:
        - name: NODE_ENV
          value: "production"
```

```bash
kubectl apply -f pod.yaml
kubectl get pods
kubectl describe pod my-api
kubectl logs my-api
kubectl exec -it my-api -- sh
kubectl delete pod my-api
```

> **You rarely create Pods directly.** Use Deployments instead.

---

### Deployment — Manages Pod Replicas
```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api-deployment
spec:
  replicas: 3                    # Run 3 copies
  selector:
    matchLabels:
      app: my-api
  template:                      # Pod template
    metadata:
      labels:
        app: my-api
    spec:
      containers:
        - name: api
          image: myregistry/my-api:v1
          ports:
            - containerPort: 5000
          resources:
            requests:
              memory: "128Mi"
              cpu: "250m"
            limits:
              memory: "256Mi"
              cpu: "500m"
          livenessProbe:
            httpGet:
              path: /health
              port: 5000
            initialDelaySeconds: 10
            periodSeconds: 30
          readinessProbe:
            httpGet:
              path: /ready
              port: 5000
            initialDelaySeconds: 5
            periodSeconds: 10
```

```bash
kubectl apply -f deployment.yaml
kubectl get deployments
kubectl get pods                  # See 3 pods created
kubectl scale deployment api-deployment --replicas=5
kubectl rollout status deployment api-deployment
```

---

### Service — Expose Pods to Network
```yaml
# service.yaml
apiVersion: v1
kind: Service
metadata:
  name: api-service
spec:
  selector:
    app: my-api                  # Matches pods with this label
  type: ClusterIP                # Internal only (default)
  ports:
    - port: 80                   # Service port
      targetPort: 5000           # Container port
```

### Service Types
```
ClusterIP (default):  Internal only — pods can reach it, outside can't
                      api-service:80 → pods on port 5000

NodePort:             Exposes on each node's IP at a static port
                      <NodeIP>:30080 → pods on port 5000

LoadBalancer:         Creates external load balancer (cloud provider)
                      External IP:80 → pods on port 5000

ExternalName:         Maps to an external DNS name
                      Maps to external-db.example.com
```

```yaml
# NodePort service (for local testing)
apiVersion: v1
kind: Service
metadata:
  name: api-nodeport
spec:
  type: NodePort
  selector:
    app: my-api
  ports:
    - port: 80
      targetPort: 5000
      nodePort: 30080            # Access via localhost:30080
```

---

### ConfigMap and Secret
```yaml
# configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: api-config
data:
  NODE_ENV: "production"
  LOG_LEVEL: "info"
  API_URL: "http://api-service:80"

---
# secret.yaml
apiVersion: v1
kind: Secret
metadata:
  name: api-secrets
type: Opaque
data:
  MONGO_URI: bW9uZ29kYjovL2FkbWluOnNlY3JldEBtb25nbzo....   # base64 encoded
  JWT_SECRET: c3VwZXItc2VjcmV0LWtleQ==                       # base64 encoded
```

```yaml
# Using in a Deployment
spec:
  containers:
    - name: api
      envFrom:
        - configMapRef:
            name: api-config
        - secretRef:
            name: api-secrets
```

```bash
# Create secret from command line
kubectl create secret generic api-secrets \
  --from-literal=MONGO_URI='mongodb://admin:secret@mongo:27017' \
  --from-literal=JWT_SECRET='super-secret-key'

# Encode/decode base64
echo -n "my-secret" | base64         # Encode
echo "bXktc2VjcmV0" | base64 -d     # Decode
```

---

### Ingress — HTTP Routing
```yaml
# ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: app-ingress
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
spec:
  rules:
    - host: myapp.com
      http:
        paths:
          - path: /api
            pathType: Prefix
            backend:
              service:
                name: api-service
                port:
                  number: 80
          - path: /
            pathType: Prefix
            backend:
              service:
                name: frontend-service
                port:
                  number: 80
```

### MERN Analogy:
Ingress is like your Nginx reverse proxy or Express router:
```javascript
// This is essentially what Ingress does
app.use('/api', apiRouter);      // → api-service
app.use('/', frontendRouter);    // → frontend-service
```

---

## 6.5 Deploying a Full MERN Stack on Kubernetes

### Directory Structure
```
k8s/
├── namespace.yaml
├── mongo/
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── pvc.yaml
│   └── secret.yaml
├── api/
│   ├── deployment.yaml
│   ├── service.yaml
│   └── configmap.yaml
├── frontend/
│   ├── deployment.yaml
│   └── service.yaml
└── ingress.yaml
```

### MongoDB with Persistent Storage
```yaml
# k8s/mongo/pvc.yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: mongo-pvc
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 5Gi

---
# k8s/mongo/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mongo
spec:
  replicas: 1
  selector:
    matchLabels:
      app: mongo
  template:
    metadata:
      labels:
        app: mongo
    spec:
      containers:
        - name: mongo
          image: mongo:7
          ports:
            - containerPort: 27017
          volumeMounts:
            - name: mongo-storage
              mountPath: /data/db
          envFrom:
            - secretRef:
                name: mongo-secrets
      volumes:
        - name: mongo-storage
          persistentVolumeClaim:
            claimName: mongo-pvc

---
# k8s/mongo/service.yaml
apiVersion: v1
kind: Service
metadata:
  name: mongo
spec:
  selector:
    app: mongo
  ports:
    - port: 27017
      targetPort: 27017
```

---

## 6.6 Scaling and Updates

### Horizontal Pod Autoscaler (HPA)
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: api-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: api-deployment
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
```

### Rolling Updates (Zero Downtime)
```yaml
spec:
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 1          # Max pods that can be down
      maxSurge: 1                # Max extra pods during update
```

```bash
# Update image
kubectl set image deployment/api-deployment api=myregistry/my-api:v2

# Watch rollout
kubectl rollout status deployment/api-deployment

# Rollback if something goes wrong
kubectl rollout undo deployment/api-deployment
kubectl rollout undo deployment/api-deployment --to-revision=2

# View rollout history
kubectl rollout history deployment/api-deployment
```

---

## 6.7 Essential kubectl Commands

```bash
# Get resources
kubectl get pods
kubectl get pods -o wide                  # More details
kubectl get all                           # All resources
kubectl get all -n my-namespace           # Specific namespace

# Describe (detailed info)
kubectl describe pod <pod-name>
kubectl describe deployment <name>

# Logs
kubectl logs <pod-name>
kubectl logs <pod-name> -f                # Follow
kubectl logs <pod-name> -c <container>    # Specific container
kubectl logs <pod-name> --previous        # Previous crashed container

# Execute
kubectl exec -it <pod-name> -- sh
kubectl exec -it <pod-name> -- bash

# Port forwarding (access pod locally)
kubectl port-forward pod/<pod-name> 8080:5000
kubectl port-forward svc/api-service 8080:80

# Apply/Delete
kubectl apply -f manifest.yaml
kubectl delete -f manifest.yaml

# Namespaces
kubectl create namespace staging
kubectl get pods -n staging

# Debug
kubectl get events --sort-by='.lastTimestamp'
kubectl top pods                          # Resource usage
kubectl top nodes
```

---

## 6.8 Helm — The Kubernetes Package Manager

### What is Helm?
Helm is to Kubernetes what npm is to Node.js — a package manager.

```bash
# Install Helm
# Windows
choco install kubernetes-helm

# Add a chart repository
helm repo add bitnami https://charts.bitnami.com/bitnami
helm repo update

# Search for charts
helm search repo mongodb

# Install a chart
helm install my-mongo bitnami/mongodb

# List installed releases
helm list

# Uninstall
helm uninstall my-mongo
```

### Creating a Helm Chart
```bash
helm create my-api
```

```
my-api/
├── Chart.yaml            # Chart metadata
├── values.yaml           # Default configuration values
├── templates/
│   ├── deployment.yaml   # Deployment template
│   ├── service.yaml      # Service template
│   ├── ingress.yaml      # Ingress template
│   └── _helpers.tpl      # Template helpers
└── charts/               # Dependencies
```

### values.yaml
```yaml
replicaCount: 3

image:
  repository: myregistry/my-api
  tag: "v1"
  pullPolicy: IfNotPresent

service:
  type: ClusterIP
  port: 80

resources:
  limits:
    cpu: 500m
    memory: 256Mi
  requests:
    cpu: 250m
    memory: 128Mi
```

```bash
# Install with custom values
helm install my-api ./my-api -f custom-values.yaml

# Upgrade
helm upgrade my-api ./my-api --set image.tag=v2

# Rollback
helm rollback my-api 1
```

---

## Hands-On Labs

### Lab 1: Deploy a Simple App
1. Start Minikube
2. Create a Deployment with 3 replicas of an Nginx container
3. Create a NodePort Service
4. Access the app in your browser

### Lab 2: Full MERN on Kubernetes
1. Dockerize your MERN app (frontend, backend, MongoDB)
2. Create Kubernetes manifests for all three
3. Deploy to Minikube
4. Verify all services communicate correctly

### Lab 3: Rolling Updates
1. Deploy version 1 of your API
2. Update to version 2 using rolling update
3. Verify zero downtime during the update
4. Practice rollback to version 1

### Lab 4: Helm Chart
1. Create a Helm chart for your API
2. Deploy using Helm with default values
3. Create a `staging-values.yaml` and `production-values.yaml`
4. Deploy to both environments using different values

---

## Quiz

1. What problem does Kubernetes solve that Docker alone can't?
2. What's the difference between a Pod and a Deployment?
3. Explain the 3 types of Services (ClusterIP, NodePort, LoadBalancer)
4. How does a rolling update achieve zero-downtime deployment?
5. What is Helm and why would you use it?

---

**Previous: [05 — Docker ←](../05-Docker/README.md) | Next: [07 — CI/CD →](../07-CICD/README.md)**
