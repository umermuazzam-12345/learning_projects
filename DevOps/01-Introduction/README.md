# Module 01 — Introduction to DevOps

## Learning Objectives
- Understand what DevOps is and why it matters
- Learn the history and evolution of software delivery
- Understand the DevOps lifecycle and key principles
- Know the DevOps toolchain landscape

---

## 1.1 What is DevOps?

DevOps is a **culture, set of practices, and tools** that combines software development (Dev) and IT operations (Ops). It aims to shorten the development lifecycle and deliver high-quality software continuously.

### Think of it this way (MERN analogy):
- As a MERN developer, you write code, test it locally, then... what?
- Someone has to deploy it, monitor it, scale it, keep it running
- DevOps bridges that gap — you own the entire lifecycle

### DevOps is NOT:
- A job title (though it's used as one)
- A single tool
- Just automation
- Just CI/CD

### DevOps IS:
- A cultural shift
- Shared responsibility between dev and ops
- Continuous improvement
- Automation of repetitive tasks
- Feedback loops

---

## 1.2 Traditional vs DevOps

### The Old Way (Waterfall/Siloed)
```
Developers write code → Throw it "over the wall" → Ops team deploys
     (weeks)                    (days)                  (days)

Problems:
- "It works on my machine" syndrome
- Slow releases (monthly/quarterly)
- Blame game between teams
- Manual, error-prone deployments
```

### The DevOps Way
```
Plan → Code → Build → Test → Release → Deploy → Operate → Monitor
  ↑                                                           |
  └───────────────── Feedback Loop ───────────────────────────┘

Benefits:
- Continuous delivery (multiple deploys per day)
- Shared ownership
- Automated everything
- Fast feedback and recovery
```

---

## 1.3 The DevOps Lifecycle (Infinity Loop)

```
    ┌──────── DEVELOPMENT ─────────┐  ┌────────── OPERATIONS ──────────┐
    │                               │  │                                │
    │  Plan → Code → Build → Test  │→ │  Release → Deploy → Operate → Monitor
    │                               │  │                                │
    └───────────────────────────────┘  └────────────────────────────────┘
                    ↑                                    |
                    └──────────── Feedback ──────────────┘
```

### Each Phase:
| Phase | What Happens | Tools |
|-------|-------------|-------|
| **Plan** | Define requirements, track work | Jira, Trello, GitHub Issues |
| **Code** | Write and review code | VS Code, Git, GitHub |
| **Build** | Compile, bundle, create artifacts | npm, webpack, Docker |
| **Test** | Automated testing | Jest, Cypress, Selenium |
| **Release** | Version and package | GitHub Releases, npm publish |
| **Deploy** | Push to production | Kubernetes, AWS, Terraform |
| **Operate** | Manage infrastructure | Ansible, Terraform |
| **Monitor** | Track performance and errors | Prometheus, Grafana, ELK |

---

## 1.4 Key DevOps Principles

### 1. Automation
Automate everything that can be automated:
- Testing → automated test suites
- Building → CI pipelines
- Deploying → CD pipelines
- Infrastructure → Infrastructure as Code
- Monitoring → automated alerting

### 2. Continuous Integration (CI)
- Developers merge code to main branch frequently (multiple times/day)
- Every merge triggers automated builds and tests
- Catch bugs early, fix them fast

### 3. Continuous Delivery/Deployment (CD)
- **Continuous Delivery**: Code is always in a deployable state
- **Continuous Deployment**: Every change that passes tests goes to production automatically

### 4. Infrastructure as Code (IaC)
- Define infrastructure in code files (like writing a `package.json` for your servers)
- Version controlled, reviewable, repeatable
- Tools: Terraform, CloudFormation, Pulumi

### 5. Monitoring and Observability
- Know what's happening in production at all times
- Logs, metrics, traces
- Alert before users notice problems

### 6. Collaboration and Communication
- Break down silos between teams
- Shared responsibility for the product
- Blameless post-mortems

---

## 1.5 DevOps Toolchain Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    DevOps Toolchain                         │
├──────────────┬──────────────────────────────────────────────┤
│ Source Control│ Git, GitHub, GitLab, Bitbucket              │
├──────────────┼──────────────────────────────────────────────┤
│ CI/CD        │ GitHub Actions, Jenkins, GitLab CI, CircleCI│
├──────────────┼──────────────────────────────────────────────┤
│ Containers   │ Docker, Podman                               │
├──────────────┼──────────────────────────────────────────────┤
│ Orchestration│ Kubernetes, Docker Swarm, ECS                │
├──────────────┼──────────────────────────────────────────────┤
│ IaC          │ Terraform, Ansible, CloudFormation, Pulumi   │
├──────────────┼──────────────────────────────────────────────┤
│ Cloud        │ AWS, Azure, GCP                              │
├──────────────┼──────────────────────────────────────────────┤
│ Monitoring   │ Prometheus, Grafana, Datadog, ELK Stack      │
├──────────────┼──────────────────────────────────────────────┤
│ Security     │ Vault, Trivy, SonarQube, Snyk               │
└──────────────┴──────────────────────────────────────────────┘
```

---

## 1.6 DevOps Roles and Career Path

### Common DevOps Job Titles:
- **DevOps Engineer** — builds and maintains CI/CD, infrastructure
- **Site Reliability Engineer (SRE)** — focuses on reliability, uptime
- **Platform Engineer** — builds internal developer platforms
- **Cloud Engineer** — manages cloud infrastructure
- **Release Engineer** — manages release processes

### Skills You'll Build in This Course:
```
Linux ──→ Networking ──→ Git ──→ Docker ──→ Kubernetes
  │                                              │
  └── Scripting ──→ CI/CD ──→ Terraform ──→ AWS ─┘
                                              │
                        Monitoring ──→ Security ──→ SRE
```

---

## 1.7 Hands-On Exercise

### Exercise 1: Map Your Current Workflow
1. Draw your current development workflow (from writing code to it reaching users)
2. Identify manual steps that could be automated
3. Identify pain points and bottlenecks
4. List what you'd like to improve

### Exercise 2: Explore a DevOps-Mature Project
1. Go to a popular open-source project on GitHub (e.g., `kubernetes/kubernetes`, `nodejs/node`)
2. Look at their:
   - `.github/workflows/` folder (CI/CD)
   - `Dockerfile` (containerization)
   - `Makefile` (build automation)
   - Contributing guide (development workflow)
3. Note what tools and practices they use

### Exercise 3: Set Up Your Learning Environment
Install the following tools (we'll use them throughout the course):
- [ ] Git (you have this)
- [ ] VS Code (you have this)
- [ ] Docker Desktop
- [ ] A terminal (Git Bash on Windows, or WSL2 recommended)
- [ ] An AWS free-tier account

---

## Quiz

1. What does DevOps stand for?
2. Name 3 key principles of DevOps
3. What is the difference between Continuous Delivery and Continuous Deployment?
4. Why is "it works on my machine" a problem that DevOps solves?
5. Name 5 tools from the DevOps toolchain and their purpose

---

## Further Reading
- [The Phoenix Project](https://itrevolution.com/the-phoenix-project/) (book — highly recommended)
- [Google's SRE Book](https://sre.google/sre-book/table-of-contents/) (free online)
- [DevOps Roadmap](https://roadmap.sh/devops)

---

**Next Module: [02 — Linux Fundamentals →](../02-Linux-Fundamentals/README.md)**
