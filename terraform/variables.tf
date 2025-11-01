variable "aws_region" {
  description = "AWS region for all resources"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Project name used for resource naming"
  type        = string
  default     = "e-learning"
}

variable "terraform_state_bucket" {
  description = "S3 bucket name for Terraform state storage"
  type        = string
}

variable "terraform_lock_table" {
  description = "DynamoDB table name for Terraform state locking"
  type        = string
}

variable "ec2_key_name" {
  description = "EC2 key pair name for SSH access to monitoring instance"
  type        = string
}

variable "jwt_secret" {
  description = "JWT secret key for authentication service"
  type        = string
  sensitive   = true
}

# ECR Image URIs - These will be provided by Jenkins pipeline
variable "auth_service_image_uri" {
  description = "ECR URI for auth service Docker image"
  type        = string
}

variable "course_service_image_uri" {
  description = "ECR URI for course service Docker image"
  type        = string
}

variable "content_service_image_uri" {
  description = "ECR URI for content service Docker image"
  type        = string
}

variable "enrollment_service_image_uri" {
  description = "ECR URI for enrollment service Docker image"
  type        = string
}

variable "quiz_service_image_uri" {
  description = "ECR URI for quiz service Docker image"
  type        = string
}

variable "frontend_image_uri" {
  description = "ECR URI for frontend Docker image"
  type        = string
}
