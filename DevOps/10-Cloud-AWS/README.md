# Module 10 — Cloud Providers: AWS

## Learning Objectives
- Understand cloud computing models (IaaS, PaaS, SaaS)
- Master core AWS services for DevOps
- Deploy applications on AWS
- Design secure, scalable cloud architectures
- Manage costs effectively

> **Why AWS?** AWS has ~32% cloud market share and is the most requested in DevOps job postings. The concepts transfer to Azure and GCP.

---

## 10.1 Cloud Computing Fundamentals

### Service Models
```
┌──────────────────────────────────────────────────────┐
│                      SaaS                             │
│         (Gmail, Slack, Salesforce)                    │
│    You manage: Nothing (just use it)                 │
├──────────────────────────────────────────────────────┤
│                      PaaS                             │
│       (Heroku, AWS Elastic Beanstalk, Vercel)        │
│    You manage: Code and data                         │
├──────────────────────────────────────────────────────┤
│                      IaaS                             │
│          (AWS EC2, Azure VMs, GCP Compute)           │
│    You manage: OS, runtime, code, data               │
├──────────────────────────────────────────────────────┤
│                   On-Premises                         │
│    You manage: EVERYTHING (hardware → application)   │
└──────────────────────────────────────────────────────┘
```

### MERN Analogy
- **SaaS**: Using MongoDB Atlas (managed database)
- **PaaS**: Deploying on Vercel/Heroku (just push code)
- **IaaS**: Running on EC2 (you manage the server)

---

## 10.2 AWS Core Services Map

```
┌─────────────── AWS Services for DevOps ──────────────────┐
│                                                           │
│  COMPUTE          STORAGE          DATABASE                │
│  ├─ EC2           ├─ S3            ├─ RDS (SQL)           │
│  ├─ ECS/EKS      ├─ EBS           ├─ DynamoDB (NoSQL)    │
│  ├─ Lambda        └─ EFS           └─ DocumentDB (Mongo)  │
│  └─ Fargate                                               │
│                                                           │
│  NETWORKING       SECURITY         DEPLOYMENT             │
│  ├─ VPC           ├─ IAM           ├─ CodePipeline        │
│  ├─ Route 53      ├─ KMS           ├─ CodeBuild           │
│  ├─ CloudFront    ├─ Secrets Mgr   ├─ CodeDeploy          │
│  ├─ ALB/NLB       └─ WAF           └─ Elastic Beanstalk   │
│  └─ API Gateway                                           │
│                                                           │
│  MONITORING       CONTAINERS       MESSAGING              │
│  ├─ CloudWatch    ├─ ECR           ├─ SQS                 │
│  ├─ CloudTrail    ├─ ECS           ├─ SNS                 │
│  └─ X-Ray         └─ EKS           └─ EventBridge         │
└───────────────────────────────────────────────────────────┘
```

---

## 10.3 IAM — Identity and Access Management

IAM controls **who** can do **what** on AWS.

### Key Concepts
```
Users     → Individual people (you, your teammates)
Groups    → Collection of users (developers, devops, admins)
Roles     → Permissions for AWS services (EC2 can access S3)
Policies  → JSON documents defining permissions
```

### Example IAM Policy
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject"
      ],
      "Resource": "arn:aws:s3:::my-app-bucket/*"
    },
    {
      "Effect": "Deny",
      "Action": "s3:DeleteBucket",
      "Resource": "*"
    }
  ]
}
```

### IAM Best Practices
- **Never use root account** for daily work
- **Enable MFA** on all accounts
- **Principle of least privilege** — give minimum permissions needed
- **Use roles** for applications, not access keys
- **Rotate credentials** regularly

---

## 10.4 VPC — Virtual Private Cloud

Your private network in AWS.

```
┌─────────────────── VPC (10.0.0.0/16) ────────────────────┐
│                                                            │
│  ┌──── AZ: us-east-1a ────┐  ┌──── AZ: us-east-1b ────┐  │
│  │                         │  │                         │  │
│  │ Public Subnet           │  │ Public Subnet           │  │
│  │ 10.0.1.0/24            │  │ 10.0.2.0/24            │  │
│  │ ┌─────┐ ┌─────┐        │  │ ┌─────┐ ┌─────┐        │  │
│  │ │ EC2 │ │ NAT │        │  │ │ EC2 │ │ ALB │        │  │
│  │ └─────┘ └─────┘        │  │ └─────┘ └─────┘        │  │
│  │                         │  │                         │  │
│  │ Private Subnet          │  │ Private Subnet          │  │
│  │ 10.0.3.0/24            │  │ 10.0.4.0/24            │  │
│  │ ┌─────┐ ┌─────┐        │  │ ┌─────┐ ┌─────┐        │  │
│  │ │ API │ │ App │        │  │ │ API │ │ App │        │  │
│  │ └─────┘ └─────┘        │  │ └─────┘ └─────┘        │  │
│  │                         │  │                         │  │
│  │ Database Subnet         │  │ Database Subnet         │  │
│  │ 10.0.5.0/24            │  │ 10.0.6.0/24            │  │
│  │ ┌─────┐                 │  │ ┌─────┐                 │  │
│  │ │ RDS │                 │  │ │ RDS │ (standby)       │  │
│  │ └─────┘                 │  │ └─────┘                 │  │
│  └─────────────────────────┘  └─────────────────────────┘  │
│                                                            │
│  ┌─────────────┐                                           │
│  │ Internet GW  │ ← Public subnets can reach internet      │
│  └─────────────┘                                           │
└────────────────────────────────────────────────────────────┘
```

### VPC Components
| Component | Purpose |
|-----------|---------|
| **Subnets** | Segments of IP space (public/private) |
| **Internet Gateway** | Connects VPC to internet |
| **NAT Gateway** | Lets private subnets access internet (outbound only) |
| **Route Tables** | Rules for directing network traffic |
| **Security Groups** | Instance-level firewall (stateful) |
| **NACLs** | Subnet-level firewall (stateless) |

---

## 10.5 EC2 — Elastic Compute Cloud

### Launch an EC2 Instance (CLI)
```bash
# Create key pair
aws ec2 create-key-pair --key-name my-key --query 'KeyMaterial' --output text > my-key.pem
chmod 400 my-key.pem

# Launch instance
aws ec2 run-instances \
  --image-id ami-0c55b159cbfafe1f0 \
  --instance-type t2.micro \
  --key-name my-key \
  --security-group-ids sg-xxxxx \
  --subnet-id subnet-xxxxx \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=my-api}]'

# SSH into instance
ssh -i my-key.pem ubuntu@<public-ip>
```

### Instance Types
```
General Purpose:  t2.micro (free tier), t3.medium, m5.large
Compute Optimized: c5.large, c6g.xlarge
Memory Optimized:  r5.large, r6g.xlarge
Storage Optimized: i3.large, d2.xlarge

Naming: t3.micro
        │ │  │
        │ │  └── Size (nano, micro, small, medium, large, xlarge, 2xlarge...)
        │ └───── Generation (higher = newer)
        └─────── Family (t=general, c=compute, r=memory)
```

---

## 10.6 S3 — Simple Storage Service

```bash
# Create bucket
aws s3 mb s3://my-mern-app-assets

# Upload files
aws s3 cp ./build s3://my-mern-app-assets/ --recursive

# Sync (like rsync)
aws s3 sync ./build s3://my-mern-app-assets/

# List files
aws s3 ls s3://my-mern-app-assets/

# Host static React app on S3
aws s3 website s3://my-mern-app-assets/ \
  --index-document index.html \
  --error-document index.html
```

### S3 Use Cases for MERN
- **Static website hosting** (React build files)
- **File uploads** (user avatars, documents)
- **Backups** (database dumps)
- **Terraform state** storage
- **CI/CD artifacts**

---

## 10.7 ECS/EKS — Container Services

### ECS (Elastic Container Service) — AWS-native
```
┌─────────────────────────────────┐
│         ECS Cluster              │
│                                  │
│  ┌──────────┐  ┌──────────┐     │
│  │  Service  │  │  Service  │    │
│  │  (API)    │  │ (Frontend)│    │
│  │ ┌──┐┌──┐ │  │ ┌──┐┌──┐ │    │
│  │ │T1││T2│ │  │ │T1││T2│ │    │
│  │ └──┘└──┘ │  │ └──┘└──┘ │    │
│  └──────────┘  └──────────┘     │
│                                  │
│  Running on: Fargate (serverless)│
│  or EC2 instances                │
└─────────────────────────────────┘
```

### EKS (Elastic Kubernetes Service) — Managed Kubernetes
Same Kubernetes you learned in Module 6, but AWS manages the control plane.

```bash
# Create EKS cluster
eksctl create cluster \
  --name mern-cluster \
  --region us-east-1 \
  --nodegroup-name workers \
  --node-type t3.medium \
  --nodes 3

# Update kubeconfig
aws eks update-kubeconfig --name mern-cluster

# Now use kubectl as normal
kubectl get nodes
```

---

## 10.8 Lambda — Serverless Computing

```javascript
// lambda/handler.js
exports.handler = async (event) => {
  const body = JSON.parse(event.body);

  // Process the request (e.g., send email, resize image)
  const result = await processRequest(body);

  return {
    statusCode: 200,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message: 'Success', data: result })
  };
};
```

### When to Use Lambda
- Image/file processing after upload
- Cron jobs (scheduled tasks)
- API endpoints (via API Gateway)
- Event-driven processing (S3 upload triggers, SQS messages)

---

## 10.9 Route 53 + CloudFront (DNS + CDN)

```
User Request
     │
     ▼
Route 53 (DNS)
     │
     ▼
CloudFront (CDN) ──→ Edge locations worldwide
     │                (cached static content)
     ▼
ALB (Load Balancer)
     │
     ├──→ ECS/EKS (API)
     └──→ S3 (Frontend static files)
```

---

## 10.10 AWS Architecture for MERN App

```
                         ┌─── Route 53 (DNS) ───┐
                         │    myapp.com          │
                         └──────────┬────────────┘
                                    │
                         ┌──────────▼────────────┐
                         │   CloudFront (CDN)     │
                         │   HTTPS termination    │
                         └──────────┬────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    │               │               │
              ┌─────▼─────┐  ┌─────▼─────┐  ┌─────▼─────┐
              │ S3 Bucket  │  │    ALB     │  │ S3 Bucket  │
              │ (React     │  │ (Load      │  │ (User      │
              │  build)    │  │  Balancer) │  │  uploads)  │
              └────────────┘  └─────┬─────┘  └────────────┘
                                    │
                         ┌──────────▼──────────┐
                         │   ECS Fargate        │
                         │   ┌────┐ ┌────┐      │
                         │   │API │ │API │      │
                         │   │ #1 │ │ #2 │      │
                         │   └──┬─┘ └──┬─┘      │
                         └──────┼──────┼────────┘
                                │      │
                         ┌──────▼──────▼────────┐
                         │  DocumentDB/MongoDB   │
                         │  (private subnet)     │
                         └───────────────────────┘
```

---

## Hands-On Labs

### Lab 1: AWS Free Tier Setup
1. Create AWS account (free tier)
2. Set up IAM user (don't use root)
3. Enable MFA
4. Install and configure AWS CLI
5. Create your first S3 bucket

### Lab 2: Deploy React App to S3 + CloudFront
1. Build your React app
2. Create S3 bucket with static website hosting
3. Upload build files
4. Set up CloudFront distribution
5. Configure custom domain with Route 53

### Lab 3: Deploy Express API on EC2
1. Launch EC2 instance
2. Configure security groups
3. SSH in, install Node.js and Docker
4. Deploy your Express API
5. Set up Nginx as reverse proxy

### Lab 4: Full MERN on ECS
1. Push Docker images to ECR
2. Create ECS cluster with Fargate
3. Create task definitions for API and frontend
4. Set up ALB to route traffic
5. Connect to DocumentDB

---

## Quiz

1. What is the difference between IaaS, PaaS, and SaaS?
2. Why should you never use the AWS root account?
3. What's the difference between a public and private subnet?
4. When would you choose ECS over EKS?
5. How does CloudFront improve your app's performance?

---

**Previous: [09 — Ansible ←](../09-Ansible/README.md) | Next: [11 — Monitoring →](../11-Monitoring/README.md)**
