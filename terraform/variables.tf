variable "aws_region" {
  description = "AWS region for EKS and ECR"
  type        = string
  default     = "ap-south-1"
}

variable "cluster_name" {
  description = "Name of the Amazon EKS cluster"
  type        = string
  default     = "devsecops-eks-cluster"
}

variable "github_repo" {
  description = "GitHub repository in format username/repo-name for OIDC trust"
  type        = string
  default     = "sumanthbhagwat/aws-eks-devsecops-gitops-platform"
}
