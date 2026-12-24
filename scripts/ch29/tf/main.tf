# Partner API platform. LAB COPY: every name and number is made up.
terraform {
  backend "s3" {
    bucket = "corvane-tfstate"
    key    = "partner/terraform.tfstate"
    region = "eu-north-1"
  }
}

variable "db_password" {
  type    = string
  default = "Partner-Db-lab-only-2027"
}

resource "aws_s3_bucket" "state" {
  bucket = "corvane-tfstate"
}

resource "aws_eks_cluster" "partner" {
  name     = "partner-prod"
  role_arn = "arn:aws:iam::444455556666:role/eks-partner"
  vpc_config {
    subnet_ids              = ["subnet-aaaa1111", "subnet-bbbb2222"]
    endpoint_public_access  = true
    endpoint_private_access = false
  }
}

resource "aws_security_group" "nodes" {
  name        = "partner-nodes"
  description = "Partner nodes"
  ingress {
    description = "SSH, remove after go-live"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_launch_template" "nodes" {
  name_prefix = "partner-"
  metadata_options {
    http_endpoint = "enabled"
    http_tokens   = "optional"
  }
}

resource "aws_ecr_repository" "api" {
  name                 = "partner-api"
  image_tag_mutability = "MUTABLE"
}
