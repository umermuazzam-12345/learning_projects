# Module 09 — Cloud Platforms & Infrastructure as Code

**Goal:** deploy a production-shaped stack to the cloud, provisioned from code.
**Time:** ~4 weeks · **Prereq:** Module 08.

> Examples use **AWS** (broadest job market). Concepts map directly to Azure/GCP — learn one deeply.

---

## Lesson 9.1 — Cloud mental model (provider-agnostic)

| Concept | AWS | Azure | GCP |
|---|---|---|---|
| Virtual machine | EC2 | VM | Compute Engine |
| Managed containers | ECS / Fargate / EKS | ACI / AKS | Cloud Run / GKE |
| Serverless functions | Lambda | Functions | Cloud Functions |
| Object storage | S3 | Blob Storage | Cloud Storage |
| Managed SQL | RDS | Azure SQL | Cloud SQL |
| Managed NoSQL | DynamoDB | Cosmos DB | Firestore |
| CDN | CloudFront | Front Door | Cloud CDN |
| Secrets | Secrets Manager / SSM | Key Vault | Secret Manager |
| Queue / pub-sub | SQS / SNS | Service Bus | Pub/Sub |

---

## Lesson 9.2 — The foundational pieces

- **IAM** — identities and permissions. **Least privilege**: grant only what's needed. Prefer **roles** (assumed by services) over long-lived user access keys. This is the #1 thing to get right.
- **Regions & Availability Zones (AZs)** — deploy across ≥2 AZs for high availability.
- **VPC / networking** — your private network: public subnets (load balancers) vs private subnets (app + DB); security groups (instance firewalls); NAT for outbound.
- **Compute choice**:
  - **Serverless (Lambda)** — event-driven, scales to zero, pay per request; cold starts; good for spiky/glue workloads.
  - **Containers (ECS Fargate / EKS)** — long-running services, full control; the natural home for your Express API.
  - **VMs (EC2)** — most control, most ops.
- **Managed databases** — RDS (Postgres) or MongoDB **Atlas** (multi-cloud, the easy path for this course). Don't run your own DB on a VM in production unless you must.
- **Object storage (S3)** — user uploads, backups, static assets; serve via **CloudFront** CDN.

---

## Lesson 9.3 — A production-shaped deployment

Target architecture for your API:

```
Internet
  └── Route 53 (DNS)
       └── CloudFront (CDN, TLS) ──> static assets in S3
       └── Application Load Balancer (HTTPS, multi-AZ)
            └── ECS Fargate service (2+ tasks, private subnets, autoscaling)
                 ├── MongoDB Atlas (or RDS)         [managed DB]
                 ├── ElastiCache Redis              [cache/sessions]
                 └── Secrets Manager                [DB creds, JWT secrets]
       └── SQS  ← producers/consumers (background jobs)
       └── CloudWatch (logs + metrics + alarms)
```

Key practices:
- App is **stateless** (sessions in Redis) so the ALB can balance across tasks and autoscaling works.
- Secrets come from Secrets Manager / SSM at runtime — **never baked into the image or committed**.
- DB and Redis live in **private subnets**, reachable only from the app's security group.
- Push your Docker image to **ECR**; ECS pulls it.

---

## Lesson 9.4 — Infrastructure as Code with Terraform

Click-ops doesn't scale or reproduce. Declare infra in code, version it, review it.

```hcl
# main.tf — minimal example: an S3 bucket + a parameterized ECS-ready security group
terraform {
  required_providers { aws = { source = "hashicorp/aws", version = "~> 5.0" } }
}
provider "aws" { region = var.region }

variable "region"      { default = "eu-west-1" }
variable "environment" { default = "dev" }

resource "aws_s3_bucket" "uploads" {
  bucket = "myapp-uploads-${var.environment}"
  tags   = { Environment = var.environment, ManagedBy = "terraform" }
}

resource "aws_security_group" "api" {
  name_prefix = "api-${var.environment}-"
  ingress { from_port = 3000, to_port = 3000, protocol = "tcp", security_groups = [aws_security_group.alb.id] }
  egress  { from_port = 0,    to_port = 0,    protocol = "-1",  cidr_blocks = ["0.0.0.0/0"] }
}
```

```bash
terraform init       # download providers
terraform plan       # preview changes (review like a PR!)
terraform apply      # create/update infra
terraform destroy    # tear down (great for keeping costs ~$0 while learning)
```

Practices: keep **state** in a remote backend (S3 + DynamoDB lock); use **modules** for reuse; separate **workspaces/dirs per environment**; never commit secrets to `.tf` (use variables + a secrets store).

> **Cost discipline while learning**: use free-tier resources, set a billing alarm, `terraform destroy` when done each session, and prefer Fargate/Atlas free tiers. Tag everything.

---

## Lesson 9.5 — Well-Architected pillars (checklist lens)

Operational excellence · Security · Reliability · Performance efficiency · Cost optimization · Sustainability. Run any design through these to spot gaps.

---

## Practice

1. **Deploy.** Push your containerized API to ECR and run it on **ECS Fargate** (or a managed K8s) behind an **ALB with HTTPS** across 2 AZs.
2. **Managed data.** Connect it to **MongoDB Atlas** (or RDS) and **ElastiCache Redis**, both reachable only from the app's security group.
3. **Secrets.** Store DB URL + JWT secrets in **Secrets Manager**; load them at runtime; confirm none are in the image or repo.
4. **IaC.** Reproduce the S3 bucket + security group + (stretch) the ECS service in **Terraform**; run `plan`/`apply`/`destroy`.
5. **Cost hygiene.** Set a billing alarm; tag resources; destroy everything at the end.

---

## Solutions (sketches)

- **1.** `aws ecr create-repository`; `docker tag` + `docker push`; ECS task definition references the ECR image and a Secrets Manager ARN for env; service runs `desiredCount: 2` across subnets in 2 AZs; ALB target group health checks `/healthz`.
- **3.** ECS task definition `secrets: [{ name: 'JWT_SECRET', valueFrom: '<secret-arn>' }]` → injected as env at start.
- **4.** See Lesson 9.4; commit `.tf` + a `.tfvars.example`, never real secrets.

---

## ✅ Checkpoint

- [ ] You can deploy a containerized API to the cloud behind an HTTPS load balancer across AZs.
- [ ] Your app uses managed DB + cache and loads secrets from a secrets manager.
- [ ] You can explain IAM least privilege and roles vs users.
- [ ] You can provision and tear down infra reproducibly with Terraform.
- [ ] You practice cost hygiene (alarms, tags, destroy).

Next → [Module 10 — CI/CD & Observability](phase-10-cicd-observability.md)
