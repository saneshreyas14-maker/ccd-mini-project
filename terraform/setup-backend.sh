#!/bin/bash

# Script to create S3 bucket and DynamoDB table for Terraform remote state
# Run this before executing terraform init

# Configuration
BUCKET_NAME="e-learning-terraform-state-$(date +%s)"
TABLE_NAME="e-learning-terraform-lock"
AWS_REGION="us-east-1"

echo "Creating S3 bucket for Terraform state..."
aws s3api create-bucket \
    --bucket $BUCKET_NAME \
    --region $AWS_REGION

echo "Enabling versioning on S3 bucket..."
aws s3api put-bucket-versioning \
    --bucket $BUCKET_NAME \
    --versioning-configuration Status=Enabled

echo "Enabling encryption on S3 bucket..."
aws s3api put-bucket-encryption \
    --bucket $BUCKET_NAME \
    --server-side-encryption-configuration '{
        "Rules": [{
            "ApplyServerSideEncryptionByDefault": {
                "SSEAlgorithm": "AES256"
            }
        }]
    }'

echo "Blocking public access to S3 bucket..."
aws s3api put-public-access-block \
    --bucket $BUCKET_NAME \
    --public-access-block-configuration \
        BlockPublicAcls=true,\
IgnorePublicAcls=true,\
BlockPublicPolicy=true,\
RestrictPublicBuckets=true

echo "Creating DynamoDB table for state locking..."
aws dynamodb create-table \
    --table-name $TABLE_NAME \
    --attribute-definitions AttributeName=LockID,AttributeType=S \
    --key-schema AttributeName=LockID,KeyType=HASH \
    --billing-mode PAY_PER_REQUEST \
    --region $AWS_REGION

echo ""
echo "✅ Backend resources created successfully!"
echo ""
echo "Update your backend.hcl file with:"
echo "bucket         = \"$BUCKET_NAME\""
echo "dynamodb_table = \"$TABLE_NAME\""
echo ""
echo "Then run: terraform init -backend-config=backend.hcl"
