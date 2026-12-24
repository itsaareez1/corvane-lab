# Partner API platform. LAB COPY: every name and number is made up.
terraform {
  backend "s3" {
    bucket = "corvane-tfstate"
    key    = "partner/terraform.tfstate"
    region = "eu-north-1"
  }
}

variable "db_password" {
  type      = string
  sensitive = true
  ephemeral = true
}

resource "aws_s3_bucket" "state" {
  bucket = "corvane-tfstate"
}

resource "aws_s3_bucket_public_access_block" "state" {
  bucket                  = aws_s3_bucket.state.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_versioning" "state" {
  bucket = aws_s3_bucket.state.id
  versioning_configuration { status = "Enabled" }
}

resource "aws_eks_cluster" "partner" {
  name     = "partner-prod"
  role_arn = "arn:aws:iam::444455556666:role/eks-partner"
  vpc_config {
    subnet_ids              = ["subnet-aaaa1111", "subnet-bbbb2222"]
    endpoint_public_access  = true
    endpoint_private_access = true
    public_access_cidrs     = ["203.0.113.0/26"]
  }
  enabled_cluster_log_types = ["api", "audit", "authenticator",
    "controllerManager", "scheduler"]
}

resource "aws_security_group" "nodes" {
  name        = "partner-nodes"
  description = "Partner nodes"
}

resource "aws_launch_template" "nodes" {
  name_prefix = "partner-"
  metadata_options {
    http_endpoint = "enabled"
    http_tokens   = "required"
  }
}

resource "aws_ecr_repository" "api" {
  name                 = "partner-api"
  image_tag_mutability = "IMMUTABLE"
  image_scanning_configuration { scan_on_push = true }
}
