---
name: aws-cloud
description: AWS - services, IAM, networking, CloudWatch, EKS/Lambda/S3, cost and security best practices.
keywords: [aws, s3, ec2, eks, lambda, cloudwatch, iam, vpc, cloudformation, dynamodb, sqs, sns, rds]
allowed_tools: []
---

# AWS

- Confirm account/profile/region before acting; prefer read-only calls (`describe`, `list`, `get`) first.
- IAM: least privilege, roles over users, no wildcard `*` actions/resources without justification, MFA, no long-lived keys in code.
- Security: S3 block public access, encryption at rest (KMS), security groups minimal, private subnets for data stores, CloudTrail on.
- Logs/metrics: CloudWatch Logs Insights with a bounded time range; correlate by request/trace id.
- Changes via IaC (Terraform/CloudFormation) with plan/change set reviewed; never delete or modify resources without explicit approval.
- Enable the `aws` MCP server (`/mcp add aws`) for docs and CloudWatch tools.
