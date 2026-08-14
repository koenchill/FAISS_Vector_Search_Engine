# Terraform scaffold

Optional AWS/EKS stack extracted from the notebook and aligned to the same frontend/backend/nginx Helm chart.

This directory is not applied by CI. Create the S3/DynamoDB backend first with `infra/terraform/bootstrap`, then run `terraform plan` from this directory.
