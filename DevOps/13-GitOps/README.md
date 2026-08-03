# Module 13 — GitOps & ArgoCD

## Learning Objectives
- Understand GitOps principles
- Set up ArgoCD for Kubernetes deployments
- Implement GitOps workflow for your applications
- Handle environment promotion with GitOps

> **GitOps in one sentence:** Git is the single source of truth for your infrastructure and application state. Push to Git = deploy to production.

---

## 13.1 What is GitOps?

### Traditional Deployment
```
Developer → CI builds image → CI pushes to registry → CI runs kubectl apply
                                                       (push-based)
Problem: CI system has cluster credentials
         No audit trail of what changed
         Hard to rollback
```

### GitOps Deployment
```
Developer → Pushes code → CI builds image → Updates Git manifest → ArgoCD syncs to cluster
                                                                    (pull-based)
Benefits: Git has full history of every deployment
          Easy rollback (git revert)
          Cluster pulls changes (no credentials in CI)
          Self-healing (drift detection)
```

### GitOps Principles
1. **Declarative**: Entire system described declaratively (YAML manifests)
2. **Versioned**: Desired state stored in Git (source of truth)
3. **Automated**: Approved changes auto-applied to system
4. **Self-healing**: Agents ensure actual state matches desired state

---

## 13.2 GitOps Repository Structure

### Two-Repo Pattern (Recommended)
```
Repo 1: Application Code (source code)
├── src/
├── Dockerfile
├── package.json
└── .github/workflows/ci.yml    # CI only: test, build, push image

Repo 2: GitOps Config (deployment manifests)
├── apps/
│   ├── api/
│   │   ├── base/
│   │   │   ├── deployment.yaml
│   │   │   ├── service.yaml
│   │   │   └── kustomization.yaml
│   │   └── overlays/
│   │       ├── staging/
│   │       │   ├── kustomization.yaml
│   │       │   └── patch.yaml
│   │       └── production/
│   │           ├── kustomization.yaml
│   │           └── patch.yaml
│   └── frontend/
│       └── ...
└── argocd/
    └── applications.yaml
```

### CI Pipeline Updates GitOps Repo
```yaml
# In application repo CI pipeline
- name: Update GitOps repo
  run: |
    git clone https://github.com/myorg/gitops-config.git
    cd gitops-config
    # Update image tag in staging overlay
    cd apps/api/overlays/staging
    kustomize edit set image myregistry/api=myregistry/api:${{ github.sha }}
    git commit -am "deploy api:${{ github.sha }} to staging"
    git push
```

---

## 13.3 ArgoCD

### Installation
```bash
# Install ArgoCD on Kubernetes
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# Access the UI
kubectl port-forward svc/argocd-server -n argocd 8080:443

# Get initial admin password
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d

# Install ArgoCD CLI
# Windows
choco install argocd-cli

# Login
argocd login localhost:8080
```

### Create an Application
```yaml
# argocd/application.yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: api-staging
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/myorg/gitops-config.git
    targetRevision: main
    path: apps/api/overlays/staging
  destination:
    server: https://kubernetes.default.svc
    namespace: staging
  syncPolicy:
    automated:
      prune: true          # Delete resources removed from Git
      selfHeal: true       # Fix manual changes (drift)
    syncOptions:
      - CreateNamespace=true
```

### ArgoCD Sync Strategies
```
Manual Sync:    Developer clicks "Sync" in ArgoCD UI
Auto Sync:      ArgoCD detects Git changes, syncs automatically
Self-Heal:      ArgoCD reverts manual kubectl changes to match Git
Prune:          ArgoCD deletes resources removed from Git
```

### Environment Promotion Flow
```
1. CI builds image → pushes to registry
2. CI updates staging manifests in GitOps repo
3. ArgoCD auto-syncs staging
4. Run tests against staging
5. Create PR: staging → production manifests
6. Review and merge PR
7. ArgoCD auto-syncs production

                Git Repo
   ┌──────────────────────────────┐
   │  staging/   │  production/   │
   │  image:v2   │  image:v1      │
   │             │                │
   │  [auto]     │  [PR merge]   │
   └──────┬──────┴───────┬───────┘
          │              │
   ┌──────▼────┐  ┌──────▼────┐
   │  Staging   │  │Production │
   │  Cluster   │  │ Cluster   │
   └───────────┘  └───────────┘
```

---

## 13.4 Kustomize (GitOps-Friendly Config)

### Base Configuration
```yaml
# apps/api/base/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  replicas: 1
  selector:
    matchLabels:
      app: api
  template:
    metadata:
      labels:
        app: api
    spec:
      containers:
        - name: api
          image: myregistry/api:latest
          ports:
            - containerPort: 5000

# apps/api/base/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - deployment.yaml
  - service.yaml
```

### Staging Overlay
```yaml
# apps/api/overlays/staging/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
bases:
  - ../../base
namePrefix: staging-
patches:
  - patch.yaml
images:
  - name: myregistry/api
    newTag: abc123   # Updated by CI

# apps/api/overlays/staging/patch.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  replicas: 2       # Staging: 2 replicas
```

### Production Overlay
```yaml
# apps/api/overlays/production/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
bases:
  - ../../base
namePrefix: prod-
patches:
  - patch.yaml
images:
  - name: myregistry/api
    newTag: v1.2.0   # Promoted from staging

# apps/api/overlays/production/patch.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  replicas: 5       # Production: 5 replicas
  template:
    spec:
      containers:
        - name: api
          resources:
            requests:
              memory: "256Mi"
              cpu: "500m"
            limits:
              memory: "512Mi"
              cpu: "1000m"
```

---

## Hands-On Labs

### Lab 1: ArgoCD Setup
1. Install ArgoCD on Minikube
2. Access the ArgoCD UI
3. Deploy a simple app via ArgoCD
4. Make a change in Git and watch ArgoCD sync

### Lab 2: GitOps Workflow
1. Create a GitOps config repo with Kustomize
2. Set up base + staging + production overlays
3. Configure ArgoCD to watch the repo
4. Practice the full workflow: code change → CI → GitOps update → sync

### Lab 3: Drift Detection
1. Deploy an app via ArgoCD
2. Manually change the deployment with kubectl
3. Watch ArgoCD detect and fix the drift (self-heal)

### Lab 4: Environment Promotion
1. Deploy to staging via auto-sync
2. Test in staging
3. Create a PR to promote to production
4. Merge and watch production update

---

## Quiz

1. What is the key difference between push-based and pull-based deployments?
2. Why use a separate GitOps repo from your application repo?
3. What does ArgoCD's self-heal feature do?
4. How does Kustomize help manage multiple environments?
5. How do you rollback a deployment in a GitOps workflow?

---

**Previous: [12 — Security ←](../12-Security/README.md) | Next: [14 — Service Mesh →](../14-Service-Mesh/README.md)**
