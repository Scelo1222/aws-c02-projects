# Project 1: Full Build Report & Troubleshooting Log

**Date:** December 2026  
**Region:** us-east-1 (US East - N. Virginia)  
**Account ID:** 561520727870  
**Methods:** AWS Management Console + AWS CloudShell  

---

## 1. Objective
Build a multi-tier architecture and fully connected serverless event pipeline in AWS:
`SNS Topic -> SQS Queue -> Lambda -> DynamoDB + S3`

---

## 2. Day 1: VPC Foundation via CloudFormation (CloudShell Commands)

### Files created and stack deployed
Created `project1-vpc.yaml` using `cat > ... << 'EOF'` and deployed the stack with:

```bash
aws cloudformation deploy \
  --template-file project1-vpc.yaml \
  --stack-name project1-vpc-11
Verification commands run on Day 1

Confirmed stack creation status:

```bash
aws cloudformation describe-stacks \
  --stack-name project1-vpc-11 \
  --query 'Stacks[0].StackStatus'
# Result: "CREATE_COMPLETE"
```

Confirmed no EC2 instances were running:

```bash
aws ec2 describe-instances --query 'Reservations[].Instances[].InstanceId'
# Result: []
```

Checked existing S3 buckets:

```bash
aws s3 ls
# Result: 2026-10-05 22:23:29 qylos3
```

Checked stack outputs (VpcId, subnets):

```bash
aws cloudformation describe-stacks \
  --stack-name project1-vpc-11 \
  --query 'Stacks[0].Outputs' \
  --output table
```

Deleting the Day 1 stack (reset before Console build)

Deleted the VPC stack so we could rebuild the remaining services in the Console:

```bash
aws cloudformation delete-stack --stack-name project1-vpc-11
```

Confirmed deletion:

```bash
aws cloudformation describe-stacks --stack-name project1-vpc-11
# Result: ValidationError: Stack with id project1-vpc-11 does not exist
```

KeyPair creation and verification

Created the EC2 key pair in CloudShell:

```bash
aws ec2 create-key-pair \
  --key-name project1-key \
  --query 'KeyMaterial' \
  --output text > project1-key.pem
```

Confirmed the key pair exists:

```bash
aws ec2 describe-key-pairs --key-names project1-key
# Result: KeyName project1-key, KeyType rsa, KeyFingerprint eb:ff:23:...
```

---

3. Day 2: Console Build (Compute, Storage, Messaging, Serverless)

· Security Group: project1-web-sg allowing SSH (22) and HTTP (80) from 0.0.0.0/0.
· EC2 Instance: project1-ec2 (Amazon Linux 2023, ami-0ef46b6cf044a28ae, t3.nano, key pair project1-key, 8 GiB gp3 EBS encrypted with KMS aws/ebs). Launched in Default VPC.
· S3 Bucket: project1-assets-561520727870-us-east-1 with Intelligent-Tiering (Archive 90 days, Deep Archive 180 days) applied to all objects.
· DynamoDB Table: project1-orders, partition key orderId (String), On-Demand capacity.
· SQS Queue: project1-order-queue (Standard).
· SNS Topic: project1-order-topic with SQS subscription.
· SQS Access Policy: Allowed sns.amazonaws.com to call sqs:SendMessage with aws:SourceArn condition.
· Lambda Function: project1-order-processor (Python 3.12) with SQS trigger. Writes to DynamoDB (put_item) and S3 (put_object).
· IAM Role: Attached SQS execution, DynamoDB full access, and S3 full access managed policies.

---

4. Errors Encountered & How They Were Fixed

Error 1: S3 ls typo in CloudShell

· What happened: Typed aws s3 Is (capital I) instead of aws s3 ls.
· Result: ParamValidation: Found invalid subcommand.
· Fix: Corrected to lowercase aws s3 ls.

Error 2: $ pasted into terminal

· What happened: Copied commands with the leading $ prompt symbol.
· Result: bash: $: command not found.
· Fix: Pasted commands without the $.

Error 3: chmod command not found

· What happened: Ran chmod 400 project1-key.pem in CloudShell.
· Result: bash: chmod: command not found.
· Fix: Skipped chmod (not needed when not SSH-ing from a local machine).

Error 4: Availability Zone index swap in VPC template

· What happened: Entered 1 for the first subnet AZ index and 0 for the second.
· Fix: Deleted stack project1-vpc-11 and redeployed with correct 0 / 1 ordering.

Error 5: No Public IPv4 on EC2

· What happened: project1-ec2 launched in Default VPC without a public IP (subnet had auto-assign public IPv4 disabled).
· Fix: Checked subnet settings; noted for future that "Auto-assign public IPv4" must be enabled at launch.

Error 6: KMS key empty on EC2 storage configuration

· What happened: Volume encryption was set to "Encrypted" but KMS key dropdown was blank.
· Fix: Selected aws/ebs managed key before launch.

Error 7: S3 Intelligent-Tiering validation error

· What happened: Left "Limit the scope of this configuration using filters" selected with an empty prefix and no tag.
· Result: Red validation error: "You must specify a prefix or another filter."
· Fix: Selected "This configuration applies to all objects in the bucket".

Error 8: SNS -> SQS message not arriving

· What happened: Published to SNS and polled SQS, but got "No messages available".
· Root cause 1: SQS Access Policy was missing "Action": "sqs:SendMessage".
· Root cause 2: Had to confirm subscription status was Confirmed.
· Fix: Added the Action line to the SQS Access Policy JSON and saved.

Error 9: DynamoDB key name mismatch

· What happened: Lambda code wrote 'order_id' instead of 'orderId'.
· Result: DynamoDB write failed (partition key is case-sensitive).
· Fix: Changed code to 'orderId': order_id.

Error 10: Lambda handler SyntaxError

· What happened: Defined function as def lambda_function.lambda_handler(event, context):.
· Result: Invalid Python syntax (dot inside function name).
· Fix: Changed to def lambda_handler(event, context): and set Runtime Handler to lambda_function.lambda_handler.

Error 11: mv and mv*.png typo in CloudShell

· What happened: Screenshots uploaded to ~, not the current repo folder; then typed mv*.png without a space.
· Result: No such file or directory / command not found.
· Fix: Used mv ~/*.png project1-architecture/screenshots/.

---

5. Final Verification

· Published test message to SNS -> SQS delivered -> Lambda triggered -> DynamoDB row created with orderId and payload -> S3 JSON file saved under order/.
· Screenshots captured before teardown.
· All resources deleted manually (console resources) and via CloudFormation delete (VPC stack) to avoid charges.

6. Lessons Learned (Exam-Relevant)

· Decoupling: SNS + SQS + Lambda is the standard event-driven pattern.
· Least Privilege vs. Learning: Used managed full-access policies for speed; in production, inline least-privilege policies are required.
· Cost Control: Gateway Endpoints replace NAT Gateway; DynamoDB On-Demand avoids idle capacity charges; Intelligent-Tiering handles unknown access patterns; t3.nano keeps EC2 costs minimal.
· Troubleshooting skill: Most failures were permissions (SQS policy, IAM role) or exact-name typos (orderId, handler syntax).
  EOF
'EOF'
