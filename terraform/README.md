# E-Learning Platform - AWS Infrastructure with Terraform

Complete Terraform configuration to deploy the E-Learning microservices platform on AWS using maximum Free Tier resources.

## 📋 Table of Contents

- [Architecture Overview](#architecture-overview)
- [Prerequisites](#prerequisites)
- [Cost Optimization](#cost-optimization)
- [Quick Start](#quick-start)
- [Detailed Setup](#detailed-setup)
- [Configuration](#configuration)
- [Deployment](#deployment)
- [Post-Deployment](#post-deployment)
- [Monitoring](#monitoring)
- [Cleanup](#cleanup)

## 🏗️ Architecture Overview

### Infrastructure Components

1. **VPC & Networking**
   - Multi-AZ VPC (2 Availability Zones)
   - 2 Public Subnets (ALB, NAT Instance, Monitoring)
   - 2 Private Subnets (ECS tasks)
   - Internet Gateway
   - NAT Instance (t2.micro - Free Tier alternative to NAT Gateway)

2. **Compute**
   - ECS Cluster with EC2 launch type
   - Single t2.micro EC2 instance (Auto Scaling Group)
   - All 5 microservices + frontend run on this single instance
   - Monitoring EC2 instance (t2.micro) for Prometheus & Grafana

3. **Container Registry**
   - 6 ECR repositories (5 services + frontend)

4. **Load Balancing**
   - Application Load Balancer
   - Path-based routing to services
   - 6 Target Groups

5. **Monitoring**
   - Prometheus (metrics collection)
   - Grafana (visualization)
   - CloudWatch Logs

## ✅ Prerequisites

### Required Tools
- AWS CLI configured with appropriate credentials
- Terraform >= 1.0
- An AWS account with Free Tier eligibility

### AWS Resources to Create First

1. **EC2 Key Pair**: Create in AWS Console for SSH access
   ```bash
   aws ec2 create-key-pair --key-name e-learning-key --query 'KeyMaterial' --output text > e-learning-key.pem
   chmod 400 e-learning-key.pem
   ```

2. **S3 Bucket & DynamoDB Table** for remote state (automated script provided)

## 💰 Cost Optimization

This configuration maximizes AWS Free Tier usage:

### Free Tier Resources Used
- **EC2**: 2× t2.micro instances (750 hours/month total)
  - 1× ECS host (runs all containers)
  - 1× NAT instance (egress routing)
  - 1× Monitoring instance (Prometheus/Grafana)
  
- **ECR**: 500MB storage/month (Free Tier)
- **CloudWatch Logs**: 5GB ingestion, 5GB storage (Free Tier)
- **Data Transfer**: 100GB/month outbound (Free Tier)

### Non-Free Resources
- **ALB**: ~$16-22/month (minimal Free Tier - 750 hours)
  - Consider using NLB or CloudFront if cost is critical
- **EBS Volumes**: ~$2-3/month for 3 instances
- **DynamoDB**: On-demand pricing (minimal for state locking)

### Cost Estimates
- **With ALB**: ~$18-25/month
- **Without ALB** (using only EC2): ~$2-5/month (within Free Tier)

## 🚀 Quick Start

### 1. Setup Backend

```bash
cd terraform

# Run the setup script to create S3 bucket and DynamoDB table
chmod +x setup-backend.sh
./setup-backend.sh

# Copy the backend configuration
cp backend.hcl.example backend.hcl
# Edit backend.hcl with the bucket name from setup script output
```

### 2. Configure Variables

```bash
# Copy the example file
cp terraform.tfvars.example terraform.tfvars

# Edit terraform.tfvars with your values
nano terraform.tfvars
```

### 3. Initialize and Deploy

```bash
# Initialize Terraform with backend config
terraform init -backend-config=backend.hcl

# Review the plan
terraform plan

# Apply the configuration
terraform apply
```

## 🔧 Detailed Setup

### Step 1: Backend Configuration

Since Terraform backend blocks cannot use variables, you must configure the backend separately:

**Option A: Use backend config file (Recommended)**
```bash
# Create backend.hcl
cat > backend.hcl <<EOF
bucket         = "your-terraform-state-bucket"
key            = "e-learning/terraform.tfstate"
region         = "us-east-1"
dynamodb_table = "your-terraform-lock-table"
encrypt        = true
EOF

# Initialize with backend config
terraform init -backend-config=backend.hcl
```

**Option B: Edit main.tf directly**

Edit the `backend "s3"` block in `main.tf` and replace the variable references with actual values.

### Step 2: Variable Configuration

Required variables in `terraform.tfvars`:

```hcl
# AWS Configuration
aws_region   = "us-east-1"
project_name = "e-learning"

# Remote State
terraform_state_bucket = "your-bucket-name"
terraform_lock_table   = "your-table-name"

# EC2 Access
ec2_key_name = "your-ec2-keypair-name"

# Security
jwt_secret = "your-secure-random-string-here"

# ECR Image URIs (update after first ECR creation)
auth_service_image_uri       = "account.dkr.ecr.region.amazonaws.com/e-learning-auth-service:latest"
course_service_image_uri     = "account.dkr.ecr.region.amazonaws.com/e-learning-course-service:latest"
content_service_image_uri    = "account.dkr.ecr.region.amazonaws.com/e-learning-content-service:latest"
enrollment_service_image_uri = "account.dkr.ecr.region.amazonaws.com/e-learning-enrollment-service:latest"
quiz_service_image_uri       = "account.dkr.ecr.region.amazonaws.com/e-learning-quiz-service:latest"
frontend_image_uri           = "account.dkr.ecr.region.amazonaws.com/e-learning-frontend:latest"
```

## 📦 Configuration

### Network Configuration

The default configuration creates:
- VPC CIDR: `10.0.0.0/16`
- Public Subnets: `10.0.0.0/24`, `10.0.1.0/24`
- Private Subnets: `10.0.10.0/24`, `10.0.11.0/24`

### Resource Limits

ECS Task Definitions are configured for t2.micro capacity:
- Auth Service: 128 CPU / 128 MB
- Course Service: 128 CPU / 128 MB
- Content Service: 128 CPU / 128 MB
- Enrollment Service: 128 CPU / 128 MB
- Quiz Service: 128 CPU / 128 MB
- Frontend: 256 CPU / 256 MB

**Total**: 896 CPU units / 896 MB (fits on t2.micro: 1024 CPU / 1024 MB)

### Security Groups

- **ALB**: Allows inbound HTTP (80) and HTTPS (443) from anywhere
- **ECS Tasks**: Allows traffic from ALB and Monitoring instance
- **NAT Instance**: Allows traffic from private subnets
- **Monitoring**: Allows SSH (22), Prometheus (9090), Grafana (3000)

## 🚀 Deployment

### First-Time Deployment

```bash
# 1. Create backend resources
./setup-backend.sh

# 2. Initialize Terraform
terraform init -backend-config=backend.hcl

# 3. Create ECR repositories first
terraform apply -target=aws_ecr_repository.auth_service \
                -target=aws_ecr_repository.course_service \
                -target=aws_ecr_repository.content_service \
                -target=aws_ecr_repository.enrollment_service \
                -target=aws_ecr_repository.quiz_service \
                -target=aws_ecr_repository.frontend

# 4. Note the ECR repository URIs from output
terraform output

# 5. Build and push Docker images to ECR
# (See Docker deployment section below)

# 6. Update terraform.tfvars with actual image URIs

# 7. Deploy full infrastructure
terraform apply
```

### Docker Image Build & Push

```bash
# Get ECR login
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build and push each service
cd ../auth-service
docker build -t e-learning-auth-service .
docker tag e-learning-auth-service:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/e-learning-auth-service:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/e-learning-auth-service:latest

# Repeat for all services...
```

### CI/CD Integration (Jenkins)

Example Jenkinsfile stage:

```groovy
stage('Deploy to AWS') {
    steps {
        script {
            sh """
                cd terraform
                terraform init -backend-config=backend.hcl
                terraform apply -auto-approve \
                    -var="auth_service_image_uri=${ECR_REPO_URI}/auth-service:${BUILD_NUMBER}" \
                    -var="course_service_image_uri=${ECR_REPO_URI}/course-service:${BUILD_NUMBER}" \
                    # ... other services
            """
        }
    }
}
```

## 🔍 Post-Deployment

### Verify Deployment

```bash
# Get outputs
terraform output

# Test ALB endpoint
ALB_DNS=$(terraform output -raw alb_dns_name)
curl http://$ALB_DNS/health

# Test individual services
curl http://$ALB_DNS/courses
curl http://$ALB_DNS/register
```

### Access Services

```bash
# Application
APPLICATION_URL=$(terraform output -raw alb_url)
echo "Application: $APPLICATION_URL"

# Prometheus
PROMETHEUS_URL=$(terraform output -raw prometheus_url)
echo "Prometheus: $PROMETHEUS_URL"

# Grafana
GRAFANA_URL=$(terraform output -raw grafana_url)
echo "Grafana: $GRAFANA_URL (admin/admin)"
```

### SSH Access

```bash
# Monitoring instance
MONITORING_IP=$(terraform output -raw monitoring_instance_public_ip)
ssh -i e-learning-key.pem ec2-user@$MONITORING_IP
```

## 📊 Monitoring

### Prometheus Configuration

Prometheus is pre-configured to scrape:
- Itself (localhost:9090)
- ECS instances (EC2 service discovery)

Access: `http://<monitoring-ip>:9090`

### Grafana Setup

1. Access Grafana: `http://<monitoring-ip>:3000`
2. Default credentials: `admin` / `admin`
3. Add Prometheus data source:
   - URL: `http://prometheus:9090`
   - Click "Save & Test"

4. Import dashboards:
   - Docker Container Dashboard (ID: 193)
   - Node Exporter Dashboard (ID: 1860)

### CloudWatch Logs

View logs for each service:
```bash
aws logs tail /ecs/e-learning-auth-service --follow
aws logs tail /ecs/e-learning-course-service --follow
# ... etc
```

## 🔄 Updates

### Update Service Images

```bash
terraform apply -var="auth_service_image_uri=<new-image-uri>"
```

### Scale Services

Edit task definitions in `main.tf` to change `desired_count`.

### Infrastructure Changes

```bash
terraform plan   # Review changes
terraform apply  # Apply changes
```

## 🧹 Cleanup

### Destroy All Resources

```bash
# Destroy infrastructure
terraform destroy

# Remove backend resources (optional)
aws s3 rb s3://your-bucket-name --force
aws dynamodb delete-table --table-name your-table-name
```

### Estimated Cleanup Time
- Terraform destroy: ~10-15 minutes
- Backend cleanup: ~2 minutes

## 📝 Important Notes

### Free Tier Limitations

1. **750 hours/month** = ~1 instance running 24/7
   - You have 3 t2.micro instances, so monitor usage
   - Consider stopping non-essential instances

2. **ECR Storage**: 500MB free
   - Optimize Docker images
   - Use multi-stage builds
   - Clean up old images

3. **CloudWatch Logs**: 5GB ingestion
   - Set 7-day retention
   - Monitor log volume

### Production Considerations

For production deployment, consider:
1. Replace SQLite with RDS PostgreSQL/MySQL
2. Use NAT Gateway instead of NAT instance for HA
3. Add multiple ECS instances across AZs
4. Enable HTTPS with ACM certificate
5. Add WAF for security
6. Use Secrets Manager for sensitive data
7. Enable backup strategies
8. Implement auto-scaling policies

### Troubleshooting

**ECS Tasks Not Starting**
```bash
# Check cluster
aws ecs describe-clusters --clusters e-learning-cluster

# Check service events
aws ecs describe-services --cluster e-learning-cluster --services e-learning-auth-service
```

**ALB Health Checks Failing**
- Verify security group rules
- Check task logs in CloudWatch
- Ensure health check paths exist

**NAT Instance Issues**
- Verify source/dest check is disabled
- Check route table configuration
- Review instance user data logs

## 📚 Additional Resources

- [AWS Free Tier](https://aws.amazon.com/free/)
- [ECS Best Practices](https://docs.aws.amazon.com/AmazonECS/latest/bestpracticesguide/)
- [Terraform AWS Provider Docs](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [ALB Routing](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-listeners.html)

## 📄 License

This project is for educational purposes.
