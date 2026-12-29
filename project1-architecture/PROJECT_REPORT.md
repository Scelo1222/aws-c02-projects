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
```

### Verification commands run on Day 1

Confirmed stack creation status:

```bash
aws cloudformation describe-stacks \
  --stack-name project1-vpc-11 \
  --query 'Stacks[0].StackStatus'
```

Result: `CREATE_COMPLETE`

Confirmed no EC2 instances were running:

```bash
aws ec2 describe-instances --query 'Reservations[].Instances[].InstanceId'
```

Result: `[]`

Checked existing S3 buckets:

```bash
aws s3 ls
```

Example result: `2026-10-05 22:23:29 qylos3`

Checked stack outputs, including the VPC ID and subnet IDs:

```bash
aws cloudformation describe-stacks \
  --stack-name project1-vpc-11 \
  --query 'Stacks[0].Outputs' \
  --output table
```

### Deleting the Day 1 stack

Deleted the VPC stack so the remaining services could be rebuilt in the Console:

```bash
aws cloudformation delete-stack --stack-name project1-vpc-11
```

Confirmed deletion:

```bash
aws cloudformation describe-stacks --stack-name project1-vpc-11
```

When deletion was complete, the result was a `ValidationError` stating that stack `project1-vpc-11` did not exist.

### Key pair creation and verification

Created the EC2 key pair in CloudShell:

```bash
aws ec2 create-key-pair \
  --key-name project1-key \
  --query 'KeyMaterial' \
  --output text > project1-key.pem
```

Confirmed that the key pair exists:

```bash
aws ec2 describe-key-pairs --key-names project1-key
```

The result included `KeyName: project1-key`, `KeyType: rsa`, and a key fingerprint.

---

## 3. Day 2: Console Build (Compute, Storage, Messaging, Serverless)

- **Security Group:** `project1-web-sg` allowed SSH (TCP 22) and HTTP (TCP 80) from `0.0.0.0/0`.
- **EC2 Instance:** `project1-ec2` ran Amazon Linux 2023 with a `t3.nano` instance type. It used the `project1-key` key pair and an 8 GiB gp3 EBS root volume encrypted with the `aws/ebs` KMS key.
- **S3 Bucket:** `project1-assets-561520727870-us-east-1` used Intelligent-Tiering, with Archive at 90 days and Deep Archive at 180 days applied to all objects.
- **DynamoDB Table:** `project1-orders` used the string partition key `orderId` and On-Demand capacity mode.
- **SQS Queue:** `project1-order-queue` was a Standard queue.
- **SNS Topic:** `project1-order-topic` subscribed to the SQS queue.
- **SQS Access Policy:** Allowed `sns.amazonaws.com` to call `sqs:SendMessage`, with `aws:SourceArn` restricted to the SNS topic ARN.
- **Lambda Function:** `project1-order-processor` used Python 3.12 and an SQS trigger. It wrote items to DynamoDB with `put_item` and JSON objects to S3 with `put_object`.
- **IAM Role:** The Lambda role included SQS execution permissions and DynamoDB and S3 access through AWS managed policies.

---

## 4. Errors Encountered & How They Were Fixed

### Error 1: S3 `ls` typo in CloudShell

- **What happened:** Typed `aws s3 Is` with a capital I instead of `aws s3 ls`.
- **Result:** CloudShell reported an invalid subcommand.
- **Fix:** Used the lowercase command `aws s3 ls`.

### Error 2: Pasted shell prompt symbol

- **What happened:** Copied commands with the leading `$` prompt symbol.
- **Result:** Bash reported `$: command not found`.
- **Fix:** Pasted only the command, without the prompt symbol.

### Error 3: Key file permissions

- **What happened:** Ran `chmod 400 project1-key.pem` in CloudShell while preparing the key for SSH use.
- **Result:** The CloudShell environment did not recognize the command as needed for this workflow.
- **Fix:** Skipped `chmod` because CloudShell was not used to make a local SSH connection. For SSH from a Unix-like local machine, use:

```bash
chmod 400 project1-key.pem
```

### Error 4: Availability Zone index swap in VPC template

- **What happened:** The first subnet selected AZ index `1` while the second selected AZ index `0`.
- **Fix:** Deleted stack `project1-vpc-11` and redeployed with the AZ indexes in the intended order: `0` and `1`.

### Error 5: No public IPv4 address on EC2

- **What happened:** `project1-ec2` launched in the default VPC without a public IPv4 address because the selected subnet did not auto-assign public IPs.
- **Fix:** Checked the subnet setting and enabled **Auto-assign public IPv4** in the launch configuration or subnet for any future instance that requires one.

### Error 6: Empty KMS key selection on EC2 storage configuration

- **What happened:** Volume encryption was enabled, but the KMS key dropdown was empty.
- **Fix:** Selected the AWS managed key `aws/ebs` before launching the instance.

### Error 7: S3 Intelligent-Tiering validation error

- **What happened:** Left **Limit the scope of this configuration using filters** selected while providing no prefix or tag.
- **Result:** S3 showed: `You must specify a prefix or another filter.`
- **Fix:** Selected **This configuration applies to all objects in the bucket**.

### Error 8: SNS-to-SQS message not arriving

- **What happened:** Published a message to SNS and polled SQS, but SQS returned no messages.
- **Root causes:**
  - The SQS access policy lacked `Action: sqs:SendMessage`.
  - The SNS subscription status had to be confirmed.
- **Fix:** Added `sqs:SendMessage` to the SQS policy and confirmed the subscription status before testing again.

### Error 9: DynamoDB key name mismatch

- **What happened:** The Lambda code initially used `order_id` instead of `orderId`.
- **Result:** DynamoDB rejected the item because the partition-key name is case-sensitive.
- **Fix:** Changed the item key to `orderId`:

```python
order_id = str(uuid.uuid4())
table.put_item(Item={
    'orderId': order_id,
    'payload': body
})
```

### Error 10: Lambda handler syntax

- **What happened:** The function was incorrectly defined as `def lambda_function.lambda_handler(event, context):`.
- **Result:** Python raised a syntax error.
- **Fix:** Defined `lambda_handler` correctly and configured the Lambda runtime handler as `lambda_function.lambda_handler`:

```python
def lambda_handler(event, context):
    # Process event records
```

### Error 11: Screenshot move command typo

- **What happened:** Screenshots were in `~`, not in the current repository folder, and the wildcard command lacked the required space.
- **Fix:** Changed to the repository directory and moved the PNG files explicitly:

```bash
cd ~/aws-c02-projects
mv ~/*.png project1-architecture/screenshots/
```

---

## 5. Final Verification

- Published a test message to SNS.
- Confirmed SNS delivered the message to SQS.
- Confirmed Lambda processed the SQS event.
- Confirmed DynamoDB created a row with `orderId` and `payload` fields.
- Confirmed S3 saved a JSON file under the `order/` prefix.
- Captured screenshots before teardown.
- Deleted the console-created resources and the VPC CloudFormation stack to avoid charges.

## 6. Lessons Learned (Exam-Relevant)

- **Decoupling:** SNS plus SQS plus Lambda is a standard event-driven pattern.
- **Least privilege vs. learning:** AWS managed full-access policies enabled fast testing, but production should use narrowly scoped IAM policies.
- **Cost control:** Gateway endpoints replace some NAT Gateway needs, DynamoDB On-Demand avoids idle capacity charges, Intelligent-Tiering handles unknown access patterns, and `t3.nano` reduces EC2 cost.
- **Troubleshooting:** Many failures involved permissions or exact-name mismatches, including the SQS policy, IAM role, `orderId`, and Lambda handler settings.
