variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "environment" {
  type    = string
  default = "dev"
}

variable "cluster_name" {
  type    = string
  default = "faiss-search-engine"
}

variable "kubernetes_version" {
  type    = string
  default = "1.31"
}

variable "cluster_public_access" {
  type    = bool
  default = false
}

variable "cluster_public_access_cidrs" {
  type    = list(string)
  default = []
}

locals {
  vpc_cidr = "10.0.0.0/16"
  azs      = slice(data.aws_availability_zones.available.names, 0, 3)
  common_tags = {
    Environment = var.environment
    ManagedBy   = "Terraform"
    Project     = "FAISS-Vector-Search"
  }
}

data "aws_availability_zones" "available" {
  state = "available"
}
