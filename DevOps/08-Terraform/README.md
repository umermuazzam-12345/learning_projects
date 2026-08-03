# Module 08 — Infrastructure as Code with Terraform

## Learning Objectives
- Understand Infrastructure as Code (IaC) concepts
- Write Terraform configurations
- Manage state and workspaces
- Use modules for reusable infrastructure
- Follow Terraform best practices

> **Why Terraform?** Instead of clicking through AWS console to create servers, databases, and networks, you write code. It's like a `docker-compose.yml` but for your entire cloud infrastructure.

---

## 8.1 Infrastructure as Code (IaC)

### Without IaC (The Old Way)
```
1. Log into AWS Console
2. Click "Launch Instance"
3. Select Ubuntu, t2.micro
4. Configure security group manually
5. Click through 7 more screens
6. Repeat for every server
7. Forget what you configured 3 months later
8. Can't reproduce the setup
```

### With IaC (Terraform)
```hcl
resource "aws_instance" "api_server" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t2.micro"
  tags = { Name = "api-server" }
}
```
```bash
terraform apply   # Done. Reproducible. Version controlled.
```

### IaC Benefits
- **Reproducible**: Same code = same infrastructure every time
- **Version controlled**: Git tracks all changes
- **Reviewable**: PRs for infrastructure changes
- **Self-documenting**: The code IS the documentation
- **Automated**: No manual clicking

### MERN Analogy:
IaC is like your `package.json` + `docker-compose.yml` — but for cloud resources. Instead of manually installing MongoDB on a server, you declare it in code.

---

## 8.2 Terraform Basics

### How Terraform Works
```
                    ┌─────────────┐
                    │  .tf files   │  ← Your code (desired state)
                    └──────┬──────┘
                           │
                    ┌──────▼──────┐
                    │  terraform   │  ← Terraform CLI
                    │   plan       │
                    └──────┬──────┘
                           │
              ┌────────────▼────────────┐
              │    Terraform State       │  ← Tracks current state
              │   (terraform.tfstate)    │
              └────────────┬────────────┘
                           │
         ┌─────────────────▼─────────────────┐
         │         Cloud Provider API          │
         │    (AWS, Azure, GCP, etc.)          │
         └─────────────────────────────────────┘
```

### Core Workflow
```bash
terraform init      # Initialize — download providers/modules
terraform plan      # Preview changes (dry run)
terraform apply     # Apply changes (create/modify resources)
terraform destroy   # Tear down all resources
```

### File Structure
```
project/
├── main.tf           # Main resources
├── variables.tf      # Input variables
├── outputs.tf        # Output values
├── providers.tf      # Provider configuration
├── terraform.tfvars  # Variable values (don't commit secrets!)
└── .gitignore        # Ignore .terraform/, *.tfstate, *.tfvars
```

---

## 8.3 Your First Terraform Configuration

### providers.tf
```hcl
terraform {
  required_version = ">= 1.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}
```

### variables.tf
```hcl
variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t2.micro"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "dev"
}

variable "app_name" {
  description = "Application name"
  type        = string
  default     = "mern-app"
}
```

### main.tf — VPC + EC2 Example
```hcl
# VPC
resource "aws_vpc" "main" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true

  tags = {
    Name        = "${var.app_name}-vpc"
    Environment = var.environment
  }
}

# Subnet
resource "aws_subnet" "public" {
  vpc_id                  = aws_vpc.main.id
  cidr_block              = "10.0.1.0/24"
  map_public_ip_on_launch = true
  availability_zone       = "${var.aws_region}a"

  tags = {
    Name = "${var.app_name}-public-subnet"
  }
}

# Internet Gateway
resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id

  tags = {
    Name = "${var.app_name}-igw"
  }
}

# Route Table
resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.main.id
  }
}

resource "aws_route_table_association" "public" {
  subnet_id      = aws_subnet.public.id
  route_table_id = aws_route_table.public.id
}

# Security Group
resource "aws_security_group" "api" {
  name        = "${var.app_name}-api-sg"
  description = "Security group for API server"
  vpc_id      = aws_vpc.main.id

  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]   # Restrict in production!
  }

  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# EC2 Instance
resource "aws_instance" "api" {
  ami                    = "ami-0c55b159cbfafe1f0"   # Ubuntu 22.04
  instance_type          = var.instance_type
  subnet_id              = aws_subnet.public.id
  vpc_security_group_ids = [aws_security_group.api.id]
  key_name               = "my-key-pair"

  user_data = <<-EOF
    #!/bin/bash
    apt-get update
    apt-get install -y docker.io docker-compose
    systemctl start docker
    systemctl enable docker
  EOF

  tags = {
    Name        = "${var.app_name}-api"
    Environment = var.environment
  }
}
```

### outputs.tf
```hcl
output "instance_public_ip" {
  description = "Public IP of the API server"
  value       = aws_instance.api.public_ip
}

output "vpc_id" {
  description = "VPC ID"
  value       = aws_vpc.main.id
}
```

---

## 8.4 Terraform State

### What is State?
Terraform state (`terraform.tfstate`) maps your config to real resources.

```json
// terraform.tfstate (simplified)
{
  "resources": [
    {
      "type": "aws_instance",
      "name": "api",
      "instances": [
        {
          "attributes": {
            "id": "i-0abc123def456",
            "public_ip": "54.123.45.67"
          }
        }
      ]
    }
  ]
}
```

### Remote State (Best Practice)
```hcl
# Store state in S3 (team collaboration)
terraform {
  backend "s3" {
    bucket         = "my-terraform-state"
    key            = "mern-app/terraform.tfstate"
    region         = "us-east-1"
    dynamodb_table = "terraform-locks"    # State locking
    encrypt        = true
  }
}
```

### State Commands
```bash
terraform state list                    # List resources in state
terraform state show aws_instance.api   # Show specific resource
terraform state mv                      # Rename/move resources
terraform state rm                      # Remove from state (not cloud!)
terraform import aws_instance.api i-0abc123  # Import existing resource
```

---

## 8.5 Terraform Modules

Modules are reusable Terraform packages (like npm packages for infra).

### Module Structure
```
modules/
├── vpc/
│   ├── main.tf
│   ├── variables.tf
│   └── outputs.tf
├── ec2/
│   ├── main.tf
│   ├── variables.tf
│   └── outputs.tf
└── rds/
    ├── main.tf
    ├── variables.tf
    └── outputs.tf
```

### Using Modules
```hcl
# main.tf
module "vpc" {
  source      = "./modules/vpc"
  environment = var.environment
  app_name    = var.app_name
}

module "api_server" {
  source        = "./modules/ec2"
  instance_type = "t2.micro"
  subnet_id     = module.vpc.public_subnet_id
  sg_ids        = [module.vpc.api_sg_id]
}

module "database" {
  source    = "./modules/rds"
  vpc_id    = module.vpc.vpc_id
  subnet_ids = module.vpc.private_subnet_ids
}
```

### Public Modules (Terraform Registry)
```hcl
module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "5.0.0"

  name = "my-vpc"
  cidr = "10.0.0.0/16"

  azs             = ["us-east-1a", "us-east-1b"]
  private_subnets = ["10.0.1.0/24", "10.0.2.0/24"]
  public_subnets  = ["10.0.101.0/24", "10.0.102.0/24"]

  enable_nat_gateway = true
}
```

---

## 8.6 Workspaces (Multi-Environment)

```bash
# Create workspaces
terraform workspace new dev
terraform workspace new staging
terraform workspace new production

# Switch workspace
terraform workspace select dev

# List workspaces
terraform workspace list

# Use in config
resource "aws_instance" "api" {
  instance_type = terraform.workspace == "production" ? "t2.large" : "t2.micro"

  tags = {
    Environment = terraform.workspace
  }
}
```

---

## 8.7 Terraform Best Practices

### 1. Never Commit State or Secrets
```gitignore
# .gitignore
*.tfstate
*.tfstate.*
.terraform/
*.tfvars      # If it contains secrets
```

### 2. Use Variables for Everything
```hcl
# Bad
resource "aws_instance" "api" {
  instance_type = "t2.micro"
}

# Good
resource "aws_instance" "api" {
  instance_type = var.instance_type
}
```

### 3. Tag Everything
```hcl
locals {
  common_tags = {
    Project     = var.app_name
    Environment = var.environment
    ManagedBy   = "terraform"
  }
}

resource "aws_instance" "api" {
  tags = merge(local.common_tags, {
    Name = "${var.app_name}-api"
  })
}
```

### 4. Use `terraform plan` Before `apply`
Always review what will change before applying.

### 5. Lock Provider Versions
```hcl
required_providers {
  aws = {
    source  = "hashicorp/aws"
    version = "~> 5.0"    # Any 5.x but not 6.0
  }
}
```

---

## 8.8 Real-World Example: Full MERN Infrastructure

```hcl
# Complete infrastructure for a MERN app
module "vpc" {
  source = "./modules/vpc"
  # VPC with public and private subnets
}

module "ecs_cluster" {
  source = "./modules/ecs"
  # ECS cluster for running Docker containers
}

module "api_service" {
  source       = "./modules/ecs-service"
  cluster_id   = module.ecs_cluster.id
  image        = "myregistry/api:latest"
  port         = 5000
  desired_count = 3
}

module "frontend_service" {
  source       = "./modules/ecs-service"
  cluster_id   = module.ecs_cluster.id
  image        = "myregistry/frontend:latest"
  port         = 80
  desired_count = 2
}

module "database" {
  source         = "./modules/documentdb"   # or Atlas
  vpc_id         = module.vpc.id
  instance_class = "db.t3.medium"
}

module "alb" {
  source = "./modules/alb"
  # Application Load Balancer routing traffic
}

module "route53" {
  source = "./modules/dns"
  # DNS records pointing to ALB
}
```

---

## Hands-On Labs

### Lab 1: Terraform Basics
1. Install Terraform
2. Write a config that creates an AWS S3 bucket
3. Run `init`, `plan`, `apply`
4. Modify the config and run `plan` to see changes
5. Run `destroy` to clean up

### Lab 2: VPC + EC2
1. Create a VPC with public subnet
2. Launch an EC2 instance
3. Configure security group for SSH and HTTP
4. Output the public IP
5. SSH into the instance

### Lab 3: Modules
1. Refactor Lab 2 into modules (vpc, ec2)
2. Create `dev.tfvars` and `prod.tfvars`
3. Deploy to both environments

### Lab 4: Remote State
1. Create an S3 bucket and DynamoDB table for state
2. Configure remote backend
3. Verify state is stored remotely
4. Try concurrent access to see locking in action

---

## Quiz

1. What is Infrastructure as Code and why does it matter?
2. What does `terraform plan` do?
3. Why should you use remote state instead of local state?
4. What are Terraform modules and when should you use them?
5. How do workspaces help manage multiple environments?

---

**Previous: [07 — CI/CD ←](../07-CICD/README.md) | Next: [09 — Ansible →](../09-Ansible/README.md)**
