# Module 12 — Security & DevSecOps

## Learning Objectives
- Understand DevSecOps principles (shift-left security)
- Manage secrets securely
- Scan containers and dependencies for vulnerabilities
- Implement security in CI/CD pipelines
- Follow OWASP security best practices

> **Why Security?** A single leaked API key or unpatched vulnerability can compromise your entire application and user data. Security isn't optional — it's your responsibility.

---

## 12.1 DevSecOps — Security Shifted Left

```
Traditional:
Plan → Code → Build → Test → Release → Deploy → SECURITY AUDIT (too late!)

DevSecOps:
Plan → Code → Build → Test → Release → Deploy → Monitor
  │      │      │       │                          │
  │      │      │       │                          │
  ▼      ▼      ▼       ▼                          ▼
Threat  SAST  Container DAST                    Runtime
Model   Scan  Scan     Scan                    Security
```

### Security at Every Stage
| Stage | Security Practice | Tools |
|-------|------------------|-------|
| **Code** | Static analysis (SAST), secret detection | SonarQube, Snyk, git-secrets |
| **Build** | Dependency scanning, container scanning | Trivy, npm audit, Snyk |
| **Test** | Dynamic analysis (DAST), pen testing | OWASP ZAP, Burp Suite |
| **Deploy** | Image signing, policy enforcement | OPA, Kyverno, Cosign |
| **Runtime** | Intrusion detection, WAF | Falco, AWS WAF, ModSecurity |

---

## 12.2 Secrets Management

### The Problem
```
# NEVER do this
// config.js
const DB_PASSWORD = "super-secret-123";
const API_KEY = "sk_live_abcdef123456";

# Or this in docker-compose.yml
environment:
  DB_PASSWORD: "super-secret-123"

# Or commit .env files to Git
```

### Solution 1: Environment Variables
```bash
# Set at runtime (basic, but better than hardcoding)
export DB_PASSWORD="super-secret-123"
docker run -e DB_PASSWORD="super-secret-123" myapp
```

### Solution 2: HashiCorp Vault
```bash
# Run Vault
docker run -d --name vault -p 8200:8200 \
  -e 'VAULT_DEV_ROOT_TOKEN_ID=myroot' vault

# Store secrets
vault kv put secret/myapp/db password="super-secret-123"
vault kv put secret/myapp/api stripe_key="sk_live_xxx"

# Read secrets
vault kv get secret/myapp/db

# Use in application
vault kv get -format=json secret/myapp/db | jq -r '.data.data.password'
```

### Solution 3: AWS Secrets Manager
```bash
# Create secret
aws secretsmanager create-secret \
  --name myapp/production/db \
  --secret-string '{"username":"admin","password":"super-secret"}'

# Retrieve in app
aws secretsmanager get-secret-value --secret-id myapp/production/db
```

```javascript
// In Node.js
const { SecretsManagerClient, GetSecretValueCommand } = require("@aws-sdk/client-secrets-manager");

async function getSecret(secretName) {
  const client = new SecretsManagerClient({ region: "us-east-1" });
  const response = await client.send(
    new GetSecretValueCommand({ SecretId: secretName })
  );
  return JSON.parse(response.SecretString);
}
```

### Solution 4: Kubernetes Secrets + External Secrets Operator
```yaml
# Use External Secrets Operator to sync from Vault/AWS
apiVersion: external-secrets.io/v1beta1
kind: ExternalSecret
metadata:
  name: api-secrets
spec:
  refreshInterval: 1h
  secretStoreRef:
    name: aws-secrets-manager
    kind: ClusterSecretStore
  target:
    name: api-secrets
  data:
    - secretKey: MONGO_URI
      remoteRef:
        key: myapp/production/db
        property: uri
```

---

## 12.3 Container Security

### Scan Images with Trivy
```bash
# Scan a Docker image
trivy image myapp:latest

# Scan with severity filter
trivy image --severity HIGH,CRITICAL myapp:latest

# Scan in CI/CD
trivy image --exit-code 1 --severity CRITICAL myapp:latest
# Exit code 1 = fail the pipeline if critical vulns found
```

### Docker Security Best Practices
```dockerfile
# 1. Use minimal base images
FROM node:20-alpine   # Not node:20 (much larger attack surface)

# 2. Don't run as root
RUN addgroup -S app && adduser -S app -G app
USER app

# 3. Use specific image tags
FROM node:20.11.1-alpine   # Not node:latest

# 4. Scan for vulnerabilities
# (in CI/CD pipeline)

# 5. Don't store secrets in images
# Use environment variables or mounted secrets

# 6. Use multi-stage builds (smaller final image)
FROM node:20-alpine AS builder
# ... build ...
FROM node:20-alpine
COPY --from=builder /app/dist ./dist

# 7. Set read-only filesystem where possible
# docker run --read-only myapp
```

---

## 12.4 Dependency Scanning

### npm audit
```bash
# Check for vulnerabilities
npm audit

# Fix automatically where possible
npm audit fix

# Only check production dependencies
npm audit --production
```

### Snyk
```bash
# Install
npm install -g snyk

# Test for vulnerabilities
snyk test

# Monitor (continuous)
snyk monitor

# In CI/CD
snyk test --severity-threshold=high
```

### GitHub Dependabot
```yaml
# .github/dependabot.yml
version: 2
updates:
  - package-ecosystem: "npm"
    directory: "/"
    schedule:
      interval: "weekly"
    open-pull-requests-limit: 10
    reviewers:
      - "your-team"
```

---

## 12.5 Secret Detection (Pre-Commit)

### git-secrets
```bash
# Install
brew install git-secrets    # macOS

# Configure for AWS secrets
git secrets --register-aws

# Add custom patterns
git secrets --add 'password\s*=\s*.+'
git secrets --add 'api[_-]?key\s*=\s*.+'

# Scan repo
git secrets --scan
```

### GitHub Actions — Secret Scanning
```yaml
# .github/workflows/security.yml
name: Security Scan

on: [push, pull_request]

jobs:
  secret-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - uses: trufflesecurity/trufflehog@main
        with:
          extra_args: --only-verified

  dependency-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: npm audit --audit-level=high

  container-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: docker build -t myapp .
      - uses: aquasecurity/trivy-action@master
        with:
          image-ref: 'myapp'
          severity: 'CRITICAL,HIGH'
          exit-code: '1'
```

---

## 12.6 OWASP Top 10 (Quick Reference)

| # | Vulnerability | Prevention |
|---|--------------|------------|
| 1 | **Broken Access Control** | Validate permissions server-side, deny by default |
| 2 | **Cryptographic Failures** | Use TLS, hash passwords (bcrypt), encrypt sensitive data |
| 3 | **Injection** | Use parameterized queries, validate input |
| 4 | **Insecure Design** | Threat modeling, security requirements |
| 5 | **Security Misconfiguration** | Harden defaults, remove unnecessary features |
| 6 | **Vulnerable Components** | Keep dependencies updated, scan regularly |
| 7 | **Auth Failures** | MFA, strong passwords, rate limiting |
| 8 | **Data Integrity Failures** | Verify software updates, use signed packages |
| 9 | **Logging Failures** | Log security events, monitor for breaches |
| 10 | **SSRF** | Validate URLs, restrict outbound traffic |

### Express Security Essentials
```javascript
const helmet = require('helmet');           // Security headers
const rateLimit = require('express-rate-limit'); // Rate limiting
const cors = require('cors');               // CORS control
const mongoSanitize = require('express-mongo-sanitize'); // NoSQL injection

app.use(helmet());
app.use(cors({ origin: 'https://myapp.com' }));
app.use(mongoSanitize());
app.use(rateLimit({ windowMs: 15 * 60 * 1000, max: 100 }));
```

---

## 12.7 Network Security

### Principle of Least Privilege (Network)
```
Internet ──→ ALB (port 80, 443 only)
              │
              ▼
         Public Subnet (NAT Gateway)
              │
              ▼
         Private Subnet (API servers)
              │   Only port 5000 from ALB
              ▼
         Private Subnet (Database)
                  Only port 27017 from API subnet
```

### Security Groups (Firewall Rules)
```hcl
# Terraform example
resource "aws_security_group" "api" {
  ingress {
    from_port       = 5000
    to_port         = 5000
    protocol        = "tcp"
    security_groups = [aws_security_group.alb.id]  # Only from ALB
  }
}

resource "aws_security_group" "db" {
  ingress {
    from_port       = 27017
    to_port         = 27017
    protocol        = "tcp"
    security_groups = [aws_security_group.api.id]  # Only from API
  }
}
```

---

## Hands-On Labs

### Lab 1: Secret Detection
1. Set up git-secrets or trufflehog
2. Intentionally commit a fake secret
3. Verify it's caught before push
4. Set up a pre-commit hook

### Lab 2: Container Security
1. Build a Docker image for your app
2. Scan with Trivy — note vulnerabilities
3. Fix issues (update base image, remove unnecessary packages)
4. Rescan and verify improvement

### Lab 3: CI/CD Security Pipeline
1. Add npm audit to your CI pipeline
2. Add Trivy container scanning
3. Add secret scanning with trufflehog
4. Configure pipeline to fail on critical issues

### Lab 4: Secrets Management
1. Set up HashiCorp Vault (Docker)
2. Store application secrets
3. Modify your app to read secrets from Vault
4. Rotate a secret and verify the app picks it up

---

## Quiz

1. What does "shift-left security" mean?
2. Why shouldn't you store secrets in Docker images?
3. Name 3 ways to manage application secrets
4. What does Trivy scan for?
5. Name 3 items from the OWASP Top 10 relevant to a MERN app

---

**Previous: [11 — Monitoring ←](../11-Monitoring/README.md) | Next: [13 — GitOps →](../13-GitOps/README.md)**
