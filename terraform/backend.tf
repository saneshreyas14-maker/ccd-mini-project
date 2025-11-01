# This file should be customized with your actual S3 bucket and DynamoDB table
# You must create these resources manually before running terraform init

# Note: The backend configuration in main.tf cannot use variables
# So you need to either:
# 1. Hardcode the values in main.tf backend block, or
# 2. Use backend config file with terraform init -backend-config=backend.hcl

# Create a backend.hcl file with:
# bucket         = "your-terraform-state-bucket"
# key            = "e-learning/terraform.tfstate"
# region         = "us-east-1"
# dynamodb_table = "your-terraform-lock-table"
# encrypt        = true

# Then run: terraform init -backend-config=backend.hcl
