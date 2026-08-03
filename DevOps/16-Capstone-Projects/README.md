# Module 16 — Capstone Projects

## Overview
These projects tie together everything you've learned. Each project increases in complexity. Complete at least 2 to solidify your skills.

---

## Project 1: Dockerized MERN App with CI/CD (Beginner)

### Goal
Take a MERN application and set up a complete DevOps pipeline.

### Requirements
1. **Dockerize** the full MERN stack (React, Express, MongoDB)
2. **Docker Compose** for local development
3. **GitHub Actions CI pipeline**:
   - Lint and test on every PR
   - Build Docker images on merge to main
   - Push images to GitHub Container Registry
4. **Documentation**: README with setup instructions

### Skills Tested
- Docker, Docker Compose
- GitHub Actions
- Git branching strategy

### Stretch Goals
- Add Nginx as reverse proxy
- Implement health checks
- Add code coverage reporting

---

## Project 2: Infrastructure on AWS with Terraform (Intermediate)

### Goal
Deploy the MERN app from Project 1 to AWS using Infrastructure as Code.

### Requirements
1. **Terraform** to provision:
   - VPC with public and private subnets
   - EC2 instances or ECS Fargate
   - Application Load Balancer
   - DocumentDB or MongoDB Atlas
   - S3 bucket for React static files
   - Route 53 DNS (optional)
2. **Ansible** to configure EC2 instances (if using EC2)
3. **Remote Terraform state** in S3 with DynamoDB locking
4. **Separate environments**: staging and production

### Skills Tested
- Terraform, AWS, VPC design
- Ansible (optional)
- Multi-environment management

### Stretch Goals
- CloudFront CDN for the frontend
- Auto-scaling groups
- SSL/TLS with ACM

---

## Project 3: Kubernetes Deployment with GitOps (Intermediate)

### Goal
Deploy a microservices application on Kubernetes using GitOps.

### Requirements
1. **Break the MERN app** into microservices:
   - User service
   - Product service (or your domain)
   - API gateway
   - Frontend
2. **Kubernetes manifests** with Kustomize (base + overlays)
3. **Helm charts** for at least one service
4. **ArgoCD** for GitOps deployment
5. **Separate GitOps repo** for manifests
6. **CI pipeline** that builds images and updates GitOps repo

### Skills Tested
- Kubernetes, Helm, Kustomize
- ArgoCD, GitOps workflow
- Microservices architecture

### Stretch Goals
- Horizontal Pod Autoscaler
- Istio service mesh
- Canary deployments

---

## Project 4: Full Production Setup with Monitoring (Advanced)

### Goal
Build a production-ready infrastructure with complete observability.

### Requirements
1. **All of Project 3** plus:
2. **Monitoring stack**:
   - Prometheus for metrics
   - Grafana dashboards (RED method)
   - ELK or Loki for log aggregation
   - Alerting to Slack
3. **Security**:
   - Trivy image scanning in CI
   - Secret management (Vault or AWS Secrets Manager)
   - Network policies in Kubernetes
   - RBAC configured
4. **SRE practices**:
   - Defined SLOs for each service
   - Error budget tracking dashboard
   - Runbooks for top 5 alerts
   - Post-mortem template ready

### Skills Tested
- Monitoring, alerting, log management
- Security best practices
- SRE principles

### Stretch Goals
- Distributed tracing with Jaeger
- Chaos engineering (inject failures)
- Cost monitoring and optimization

---

## Project 5: End-to-End Platform (Expert)

### Goal
Build a complete internal developer platform.

### Requirements
1. **Infrastructure**:
   - Multi-region Kubernetes (EKS)
   - Terraform modules for all infrastructure
   - Automated cluster provisioning
2. **Developer experience**:
   - Template for new microservices (scaffolding)
   - Automated PR environments (deploy PR to temp namespace)
   - Self-service database provisioning
3. **CI/CD**:
   - GitHub Actions for CI
   - ArgoCD for CD
   - Automated canary deployments with rollback
4. **Observability**:
   - Full Prometheus + Grafana + Loki stack
   - Distributed tracing
   - SLO dashboards per service
5. **Security**:
   - OPA/Kyverno policy enforcement
   - Automated vulnerability scanning
   - mTLS with Istio

### Skills Tested
- Everything in this course
- System design
- Platform engineering

---

## Evaluation Criteria

For each project, evaluate yourself on:

| Criteria | Questions |
|----------|-----------|
| **Functionality** | Does it work? Can you deploy end-to-end? |
| **Automation** | How much is automated vs manual? |
| **Security** | Are secrets managed? Images scanned? Access controlled? |
| **Observability** | Can you tell when something is wrong? |
| **Documentation** | Could someone else set this up from your docs? |
| **Reproducibility** | Can you tear it down and recreate it identically? |

---

## Tips for Success

1. **Start small, iterate**: Get a basic version working before adding complexity
2. **Use Git from day 1**: Commit often, write good commit messages
3. **Document as you go**: Future you will thank present you
4. **Break when stuck**: Walk away for 15 minutes, come back fresh
5. **Show your work**: Put projects on GitHub, write blog posts
6. **Join communities**: r/devops, DevOps Discord servers, local meetups

---

## What's Next After This Course?

### Certifications to Consider
- **AWS Solutions Architect Associate** (highly recommended)
- **Certified Kubernetes Administrator (CKA)**
- **HashiCorp Certified: Terraform Associate**
- **AWS DevOps Engineer Professional** (after some experience)

### Topics to Explore Further
- **Platform Engineering** — building internal developer platforms
- **FinOps** — cloud cost optimization
- **Chaos Engineering** — Netflix's Chaos Monkey, Litmus
- **MLOps** — DevOps for machine learning
- **Edge Computing** — deploying at the edge

### Building Your DevOps Career
1. **Contribute to open source** (Kubernetes, Terraform providers)
2. **Build a portfolio** (these capstone projects!)
3. **Write technical blogs** (share what you learn)
4. **Get certified** (validates your knowledge)
5. **Network** (DevOps conferences: KubeCon, DevOpsDays, re:Invent)

---

> "The only way to go fast is to go well." — Robert C. Martin

**Congratulations on completing the DevOps Mastery course! Now go build something great.**

---

**Previous: [15 — SRE ←](../15-SRE/README.md) | Back to: [Course Home →](../README.md)**
