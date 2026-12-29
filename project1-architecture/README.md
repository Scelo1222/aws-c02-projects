# Project 1: Multi-Tier Architecture & Serverless Event Flow

## Overview
Built a complete multi-tier architecture and decoupled serverless event pipeline in `us-east-1` using the AWS Management Console. The workflow proves how SNS, SQS, Lambda, DynamoDB, and S3 connect securely.

## End-to-End Flow
SNS Topic -> SQS Queue -> Lambda Function -> DynamoDB + S3

## Services Built & Configured
- **EC2:** `project1-ec2` (Amazon Linux 2023, **t3.nano**) with an encrypted 8 GiB gp3 EBS root volume using KMS key `aws/ebs`.
- **Security Group:** `project1-web-sg` allowing inbound SSH (port 22) and HTTP (port 80).
- **S3:** `project1-assets-561520727870-us-east-1` with **Intelligent-Tiering** configured (Archive at 90 days, Deep Archive at 180 days) applied to all objects.
- **DynamoDB:** `project1-orders` table (Partition key: `orderId` String, On-Demand capacity mode).
- **SQS:** `project1-order-queue` (Standard queue).
- **SNS:** `project1-order-topic` with an Amazon SQS subscription.
- **SQS Access Policy:** Allows `sns.amazonaws.com` to perform `sqs:SendMessage` with `aws:SourceArn` condition tied to the SNS topic.
- **Lambda:** `project1-order-processor` (Python 3.12) triggered by SQS. Reads the SQS message, writes an item to DynamoDB, and saves a JSON receipt to S3.
- **IAM:** Lambda execution role with SQS execution permissions and access to DynamoDB and S3.
- **CloudFormation (Day 1):** Built the custom VPC foundation (public/private subnets across 2 AZs, IGW, route tables, free S3/DynamoDB Gateway Endpoints) as Infrastructure as Code, then deleted it to avoid costs before rebuilding compute/services in the Console.

## Key Troubleshooting Notes (What I Learned)
1. **S3 Intelligent-Tiering scope:** Must either choose a prefix/tag filter or select "This configuration applies to all objects in the bucket". Leaving filters empty fails validation.
2. **SNS to SQS delivery:** SQS blocks SNS by default. You must edit the SQS Access Policy to allow `sns.amazonaws.com` to call `sqs:SendMessage`, and include the `Action` line (missing `Action` caused silent blocking).
3. **DynamoDB key case-sensitivity:** The partition key is `orderId` (camelCase). Writing `order_id` causes a `ValidationException`.
4. **Lambda handler syntax:** The function must be defined as `def lambda_handler(event, context):`. Writing `def lambda_function.lambda_handler` causes a Python SyntaxError.
5. **EC2 Public IP:** Without auto-assign public IPv4 enabled on the subnet/launch config, the instance has no public IP.
6. **Cost safety:** Used free S3/DynamoDB Gateway Endpoints instead of a NAT Gateway, DynamoDB On-Demand capacity, S3 Intelligent-Tiering, and `t3.nano` for EC2.

## Screenshots
- `screenshots/Screenshot (7).png`
- `screenshots/Screenshot (8).png`
- `screenshots/Screenshot (9).png`
- `screenshots/Screenshot (10).png`
- `screenshots/Screenshot (11).png`
- `screenshots/Screenshot (12).png`
- `screenshots/Screenshot (13).png`
- `screenshots/Screenshot (14).png`
- `screenshots/Screenshot (15).png`
