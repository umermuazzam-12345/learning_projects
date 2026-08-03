# Module 14 — Service Mesh & Advanced Networking

## Learning Objectives
- Understand what a service mesh is and when you need one
- Learn Istio fundamentals
- Implement traffic management (canary, blue-green deployments)
- Understand mTLS and zero-trust networking

> **When do you need a Service Mesh?** When your Kubernetes cluster has many microservices that need secure communication, traffic control, and observability between services.

---

## 14.1 What is a Service Mesh?

### The Problem (Microservices Networking)
```
In a microservices architecture:
┌────────┐     ┌────────┐     ┌────────┐
│ API    │────→│ Auth   │────→│ Users  │
│ Gateway│     │ Service│     │ Service│
└────────┘     └────────┘     └────────┘
    │              │              │
    ▼              ▼              ▼
┌────────┐     ┌────────┐     ┌────────┐
│ Orders │────→│Payment │────→│ Email  │
│ Service│     │ Service│     │ Service│
└────────┘     └────────┘     └────────┘

Questions:
- How do services find each other?
- How to encrypt traffic between services?
- How to implement retries and circuit breakers?
- How to do canary deployments for one service?
- How to trace a request across all services?
```

### Service Mesh Solution
```
Every pod gets a sidecar proxy (Envoy):

┌─────────────────────┐     ┌─────────────────────┐
│ Pod                  │     │ Pod                  │
│ ┌──────┐ ┌────────┐ │     │ ┌────────┐ ┌──────┐ │
│ │ API  │→│ Envoy  │─┼─────┼→│ Envoy  │→│ Auth │ │
│ │      │ │ Proxy  │ │     │ │ Proxy  │ │      │ │
│ └──────┘ └────────┘ │     │ └────────┘ └──────┘ │
└─────────────────────┘     └─────────────────────┘

The proxy handles:
✅ Encryption (mTLS)
✅ Load balancing
✅ Retries / timeouts
✅ Circuit breaking
✅ Traffic routing (canary, blue-green)
✅ Observability (metrics, tracing)
```

---

## 14.2 Istio Basics

### Install Istio
```bash
# Download Istio
curl -L https://istio.io/downloadIstio | sh -
cd istio-*
export PATH=$PWD/bin:$PATH

# Install on Kubernetes
istioctl install --set profile=demo

# Enable sidecar injection for a namespace
kubectl label namespace default istio-injection=enabled

# Verify
kubectl get pods -n istio-system
```

### Istio Architecture
```
┌─────────────────── Control Plane ───────────────────┐
│                     istiod                           │
│  ┌─────────┐  ┌──────────┐  ┌────────────────────┐  │
│  │ Pilot   │  │ Citadel  │  │ Galley             │  │
│  │ (traffic│  │ (certs/  │  │ (config validation)│  │
│  │  rules) │  │  mTLS)   │  │                    │  │
│  └─────────┘  └──────────┘  └────────────────────┘  │
└─────────────────────┬───────────────────────────────┘
                      │ configures
┌─────────────────────▼───────────────────────────────┐
│                  Data Plane                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐           │
│  │Pod + Envoy│  │Pod + Envoy│  │Pod + Envoy│          │
│  └──────────┘  └──────────┘  └──────────┘           │
└──────────────────────────────────────────────────────┘
```

---

## 14.3 Traffic Management

### Canary Deployment
```yaml
# Route 90% traffic to v1, 10% to v2
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
metadata:
  name: api
spec:
  hosts:
    - api
  http:
    - route:
        - destination:
            host: api
            subset: v1
          weight: 90
        - destination:
            host: api
            subset: v2
          weight: 10

---
apiVersion: networking.istio.io/v1beta1
kind: DestinationRule
metadata:
  name: api
spec:
  host: api
  subsets:
    - name: v1
      labels:
        version: v1
    - name: v2
      labels:
        version: v2
```

### Blue-Green Deployment
```yaml
# Switch all traffic from v1 to v2
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
metadata:
  name: api
spec:
  hosts:
    - api
  http:
    - route:
        - destination:
            host: api
            subset: v2      # Change from v1 to v2
          weight: 100
```

### Header-Based Routing (Testing)
```yaml
# Route requests with header "x-canary: true" to v2
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
metadata:
  name: api
spec:
  hosts:
    - api
  http:
    - match:
        - headers:
            x-canary:
              exact: "true"
      route:
        - destination:
            host: api
            subset: v2
    - route:
        - destination:
            host: api
            subset: v1
```

### Circuit Breaker
```yaml
apiVersion: networking.istio.io/v1beta1
kind: DestinationRule
metadata:
  name: api
spec:
  host: api
  trafficPolicy:
    connectionPool:
      tcp:
        maxConnections: 100
      http:
        h2UpgradePolicy: DEFAULT
        http1MaxPendingRequests: 100
        http2MaxRequests: 1000
    outlierDetection:
      consecutive5xxErrors: 5
      interval: 30s
      baseEjectionTime: 30s
      maxEjectionPercent: 50
```

---

## 14.4 mTLS (Mutual TLS)

```yaml
# Enforce mTLS for all services
apiVersion: security.istio.io/v1beta1
kind: PeerAuthentication
metadata:
  name: default
  namespace: default
spec:
  mtls:
    mode: STRICT    # All traffic must be encrypted
```

With mTLS, every service-to-service call is encrypted automatically. No code changes needed.

---

## 14.5 Observability with Istio

Istio provides built-in observability:

```bash
# Install addons
kubectl apply -f samples/addons/prometheus.yaml
kubectl apply -f samples/addons/grafana.yaml
kubectl apply -f samples/addons/jaeger.yaml
kubectl apply -f samples/addons/kiali.yaml

# Access dashboards
istioctl dashboard kiali      # Service mesh visualization
istioctl dashboard grafana    # Metrics dashboards
istioctl dashboard jaeger     # Distributed tracing
```

---

## Hands-On Labs

### Lab 1: Install Istio
1. Install Istio on Minikube
2. Deploy a sample application with sidecar injection
3. Verify Envoy proxies are running alongside your pods

### Lab 2: Canary Deployment
1. Deploy v1 and v2 of your API
2. Configure 90/10 traffic split
3. Monitor both versions in Kiali
4. Gradually shift traffic to v2

### Lab 3: mTLS
1. Enable strict mTLS
2. Verify traffic is encrypted between services
3. Try to access a service without mTLS — see it fail

### Lab 4: Observability
1. Generate traffic to your services
2. View the service graph in Kiali
3. Trace a request through Jaeger
4. Check metrics in Grafana

---

## Quiz

1. What problem does a service mesh solve?
2. What is a sidecar proxy?
3. How does canary deployment work with Istio?
4. What is mTLS and why is it important?
5. When would you NOT need a service mesh?

---

**Previous: [13 — GitOps ←](../13-GitOps/README.md) | Next: [15 — SRE →](../15-SRE/README.md)**
