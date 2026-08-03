# Module 07 — CI/CD Pipelines

## Learning Objectives
- Understand CI/CD concepts deeply
- Build pipelines with GitHub Actions
- Set up Jenkins pipelines
- Implement automated testing in pipelines
- Deploy automatically to staging and production

> **Why CI/CD?** Instead of manually building, testing, and deploying your MERN app, CI/CD does it automatically every time you push code.

---

## 7.1 CI/CD Concepts

### Continuous Integration (CI)
```
Developer pushes code
        │
        ▼
┌─────────────────┐
│   CI Pipeline    │
│                  │
│  1. Pull code    │
│  2. Install deps │
│  3. Lint code    │
│  4. Run tests    │
│  5. Build app    │
│  6. Build image  │
│  7. Push image   │
└────────┬─────────┘
         │
    Pass? ──→ ✅ Ready for deployment
         │
    Fail? ──→ ❌ Notify developer, block merge
```

### Continuous Delivery (CD)
Code is **always deployable** — deployment requires manual approval.

### Continuous Deployment (CD)
Code is **automatically deployed** to production after passing all checks.

```
CI                              Continuous Delivery         Continuous Deployment
Code → Build → Test ──→ Artifact ──→ [Manual Approve] ──→  Production
Code → Build → Test ──→ Artifact ──→ Staging ──→ [Auto] ──→ Production
```

---

## 7.2 GitHub Actions (Primary Focus)

### How GitHub Actions Works
```
.github/
└── workflows/
    ├── ci.yml          # Runs on every push/PR
    ├── deploy.yml      # Runs on merge to main
    └── release.yml     # Runs on tag creation
```

### Basic CI Pipeline
```yaml
# .github/workflows/ci.yml
name: CI Pipeline

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest

    strategy:
      matrix:
        node-version: [18, 20]

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: ${{ matrix.node-version }}
          cache: 'npm'

      - name: Install dependencies
        run: npm ci

      - name: Run linter
        run: npm run lint

      - name: Run tests
        run: npm test

      - name: Run build
        run: npm run build
```

### Full CI/CD Pipeline for MERN App
```yaml
# .github/workflows/deploy.yml
name: Build and Deploy

on:
  push:
    branches: [main]

env:
  REGISTRY: ghcr.io
  IMAGE_NAME: ${{ github.repository }}

jobs:
  # Job 1: Test
  test:
    runs-on: ubuntu-latest
    services:
      mongo:
        image: mongo:7
        ports:
          - 27017:27017
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 20
          cache: 'npm'
      - run: npm ci
      - run: npm test
        env:
          MONGO_URI: mongodb://localhost:27017/testdb

  # Job 2: Build and Push Docker Image
  build:
    needs: test
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write
    outputs:
      image-tag: ${{ steps.meta.outputs.tags }}
    steps:
      - uses: actions/checkout@v4

      - name: Log in to Container Registry
        uses: docker/login-action@v3
        with:
          registry: ${{ env.REGISTRY }}
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      - name: Extract metadata
        id: meta
        uses: docker/metadata-action@v5
        with:
          images: ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}
          tags: |
            type=sha
            type=ref,event=branch

      - name: Build and push Docker image
        uses: docker/build-push-action@v5
        with:
          context: .
          push: true
          tags: ${{ steps.meta.outputs.tags }}
          cache-from: type=gha
          cache-to: type=gha,mode=max

  # Job 3: Deploy to Staging
  deploy-staging:
    needs: build
    runs-on: ubuntu-latest
    environment: staging
    steps:
      - name: Deploy to staging
        run: |
          echo "Deploying to staging..."
          # kubectl set image deployment/api api=${{ needs.build.outputs.image-tag }}
          # or SSH and docker pull, etc.

  # Job 4: Deploy to Production (manual approval)
  deploy-production:
    needs: deploy-staging
    runs-on: ubuntu-latest
    environment: production     # Requires manual approval in GitHub settings
    steps:
      - name: Deploy to production
        run: |
          echo "Deploying to production..."
```

### GitHub Actions Key Concepts
```yaml
# Triggers
on:
  push:                    # On push
  pull_request:            # On PR
  schedule:                # Cron schedule
    - cron: '0 0 * * *'   # Daily at midnight
  workflow_dispatch:       # Manual trigger
  release:                 # On release creation

# Secrets and Variables
${{ secrets.AWS_ACCESS_KEY }}       # Repository secrets
${{ vars.ENVIRONMENT }}             # Repository variables
${{ github.sha }}                   # Commit SHA
${{ github.ref_name }}              # Branch name

# Caching
- uses: actions/cache@v3
  with:
    path: ~/.npm
    key: ${{ runner.os }}-node-${{ hashFiles('**/package-lock.json') }}

# Artifacts
- uses: actions/upload-artifact@v4
  with:
    name: build-output
    path: dist/

# Matrix strategy (test multiple versions)
strategy:
  matrix:
    node-version: [18, 20]
    os: [ubuntu-latest, windows-latest]

# Job dependencies
jobs:
  test:
    ...
  build:
    needs: test            # Runs after test
  deploy:
    needs: [test, build]   # Runs after both
```

### Useful GitHub Actions
```yaml
# Code quality
- uses: github/super-linter@v5       # Multi-language linter
- uses: sonarsource/sonarcloud-github-action@v2  # Code analysis

# Security
- uses: aquasecurity/trivy-action@master   # Container scanning
- uses: snyk/actions/node@master           # Dependency scanning

# Cloud deployment
- uses: aws-actions/configure-aws-credentials@v4
- uses: azure/login@v1
- uses: google-github-actions/auth@v2

# Notifications
- uses: slackapi/slack-github-action@v1    # Slack notification
```

---

## 7.3 Jenkins

### Jenkins Architecture
```
┌──────────────┐
│ Jenkins       │
│ Controller    │ ← Manages pipelines, UI
│              │
│  ┌──────┐    │
│  │ Job  │───────→ Agent 1 (build)
│  │ Job  │───────→ Agent 2 (test)
│  │ Job  │───────→ Agent 3 (deploy)
│  └──────┘    │
└──────────────┘
```

### Jenkinsfile (Declarative Pipeline)
```groovy
// Jenkinsfile
pipeline {
    agent any

    environment {
        REGISTRY = 'myregistry.com'
        IMAGE_NAME = 'my-api'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install') {
            steps {
                sh 'npm ci'
            }
        }

        stage('Test') {
            steps {
                sh 'npm test'
            }
            post {
                always {
                    junit 'test-results/**/*.xml'
                }
            }
        }

        stage('Build Docker Image') {
            steps {
                script {
                    docker.build("${REGISTRY}/${IMAGE_NAME}:${env.BUILD_NUMBER}")
                }
            }
        }

        stage('Push Image') {
            steps {
                script {
                    docker.withRegistry("https://${REGISTRY}", 'registry-credentials') {
                        docker.image("${REGISTRY}/${IMAGE_NAME}:${env.BUILD_NUMBER}").push()
                        docker.image("${REGISTRY}/${IMAGE_NAME}:${env.BUILD_NUMBER}").push('latest')
                    }
                }
            }
        }

        stage('Deploy to Staging') {
            steps {
                sh 'kubectl set image deployment/api api=${REGISTRY}/${IMAGE_NAME}:${BUILD_NUMBER}'
            }
        }

        stage('Deploy to Production') {
            input {
                message "Deploy to production?"
                ok "Yes, deploy!"
            }
            steps {
                sh 'kubectl set image deployment/api api=${REGISTRY}/${IMAGE_NAME}:${BUILD_NUMBER} -n production'
            }
        }
    }

    post {
        success {
            echo 'Pipeline succeeded!'
        }
        failure {
            echo 'Pipeline failed!'
        }
    }
}
```

### Run Jenkins with Docker
```bash
docker run -d \
  --name jenkins \
  -p 8080:8080 \
  -p 50000:50000 \
  -v jenkins_home:/var/jenkins_home \
  jenkins/jenkins:lts
```

---

## 7.4 GitLab CI (Brief Overview)

```yaml
# .gitlab-ci.yml
stages:
  - test
  - build
  - deploy

test:
  stage: test
  image: node:20
  script:
    - npm ci
    - npm test

build:
  stage: build
  image: docker:latest
  services:
    - docker:dind
  script:
    - docker build -t $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA .
    - docker push $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA

deploy:
  stage: deploy
  script:
    - kubectl set image deployment/api api=$CI_REGISTRY_IMAGE:$CI_COMMIT_SHA
  only:
    - main
```

---

## 7.5 CI/CD Best Practices

### 1. Keep Pipelines Fast
```
Target times:
- CI (test + build): < 10 minutes
- Full pipeline: < 20 minutes

How:
- Parallel jobs where possible
- Cache dependencies
- Use smaller Docker images
- Only run relevant tests (test affected modules)
```

### 2. Pipeline as Code
- Define pipelines in version-controlled files
- Review pipeline changes in PRs
- Same pipeline across all environments

### 3. Environment Promotion
```
Build once → Deploy to Staging → Test → Deploy to Production

NOT:
Build for staging → Deploy
Build for production → Deploy (different build = different artifact!)
```

### 4. Secrets Management
```yaml
# Never hardcode secrets!
# Bad
env:
  DB_PASSWORD: "mysecret123"

# Good — use GitHub Secrets
env:
  DB_PASSWORD: ${{ secrets.DB_PASSWORD }}
```

### 5. Branch Protection
```
main branch:
✅ Require PR reviews
✅ Require CI to pass
✅ No direct pushes
✅ Require up-to-date branches
```

---

## Hands-On Labs

### Lab 1: GitHub Actions CI
1. Create a Node.js project with tests
2. Write a GitHub Actions workflow that:
   - Runs on push and PR
   - Installs deps, lints, tests, builds
   - Tests on Node 18 and 20
3. Push and verify the workflow runs

### Lab 2: Docker Build Pipeline
1. Add Docker build to your CI pipeline
2. Push the image to GitHub Container Registry
3. Tag with both commit SHA and `latest`
4. Verify the image is in the registry

### Lab 3: Full CD Pipeline
1. Add staging deployment job (can use a simple SSH deploy)
2. Add production deployment with manual approval
3. Set up GitHub environments with protection rules
4. Test the full pipeline end-to-end

### Lab 4: Jenkins Pipeline
1. Run Jenkins in Docker
2. Create a Jenkinsfile for your project
3. Configure a pipeline that builds and tests your app
4. Add Docker build and push stages

---

## Quiz

1. What's the difference between Continuous Delivery and Continuous Deployment?
2. How do you securely store credentials in GitHub Actions?
3. Why should you "build once, deploy many" instead of building per environment?
4. What triggers a GitHub Actions workflow?
5. How do you implement manual approval gates in a pipeline?

---

**Previous: [06 — Kubernetes ←](../06-Kubernetes/README.md) | Next: [08 — Terraform →](../08-Terraform/README.md)**
