# Production AWS EKS DevSecOps & GitOps Platform

An end-to-end, production-grade cloud-native platform built on **Amazon EKS (v1.31)** using **Terraform**, **Keyless GitHub OIDC**, **Trivy DevSecOps Security Gates**, **ArgoCD GitOps**, **Horizontal Pod Autoscaler (HPA)**, and **Prometheus + Grafana** full-stack observability.

---

## Architecture Overview

```text
[ Developer Push ] ---> [ GitHub Actions CI (Keyless OIDC) ]
                               |
                               +---> 1. Pytest Unit Tests
                               +---> 2. Trivy Filesystem Scan (Blocks CRITICAL CVEs)
                               +---> 3. Hardened Non-Root Docker Build (UID 1001)
                               +---> 4. Trivy Container Image Scan (Blocks CRITICAL CVEs)
                               +---> 5. Push Immutable :SHA Image to Amazon ECR
                               +---> 6. GitOps Manifest Tag Update (k8s-manifests/)
                                              |
                                              v (Pull-Based Reconciliation)
[ AWS VPC (10.0.0.0/16) - ap-south-1 ]        |
  ├── Public Subnets (10.0.101.0/24, 10.0.102.0/24)
  │     ├── NAT Gateway (Outbound internet for private nodes)
  │     └── AWS Load Balancers (order-service :80, Grafana :80)
  └── Private Subnets (10.0.1.0/24, 10.0.2.0/24)
        └── EKS Managed Node Group (2x t3.medium, Zero Public IPs)
              ├── [argocd]     ArgoCD (Automated Sync, prune: true, selfHeal: true)
              ├── [default]    order-service FastAPI Pods + HPA (2 -> 5 Replicas)
              └── [monitoring] kube-prometheus-stack (Prometheus + Grafana + Exporters)
```

---

## Key Engineering & Security Highlights

* **100% Keyless CI/CD via GitHub OIDC + AWS STS:** Eliminated long-lived `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` secrets by configuring `aws_iam_openid_connect_provider` (`://githubusercontent.com`) with strict repository-scoped `sub` trust conditions and short-lived STS credentials.
* **Multi-AZ Network Isolation (Terraform):** Provisioned a `10.0.0.0/16` VPC across `ap-south-1a` and `ap-south-1b` with EC2 worker nodes isolated in private subnets (`10.0.1.0/24`, `10.0.2.0/24`) behind a NAT Gateway and internet-facing Load Balancers in tagged public subnets (`kubernetes.io/role/elb = 1`).
* **Shift-Left DevSecOps Security Gates:**
  * Enforced **Trivy** filesystem and container image scans (`severity: CRITICAL`, `exit-code: 1`) to fail fast before registry push.
  * Hardened container runtime using OS security upgrades (`apt-get upgrade`), exec-form `SIGTERM` graceful signal handling, and a non-root `appuser` (`UID 1001`).
* **Pull-Based GitOps & Self-Healing (ArgoCD):** Decoupled CI from CD—GitHub Actions commits immutable `:SHA` image tags to Git, while ArgoCD reconciles live EKS state automatically (`selfHeal: true`, `prune: true`).
* **Dynamic Autoscaling & Full-Stack Observability:** Configured Kubernetes `Metrics Server` + `HorizontalPodAutoscaler` (`minReplicas: 2`, `maxReplicas: 5` at 50% CPU) alongside `kube-prometheus-stack` (Prometheus, Alertmanager, Node Exporter, `kube-state-metrics`, and Grafana).

---

## Repository Structure

```text
aws-eks-devsecops-gitops-platform/
├── .github/workflows/ci-cd.yml   # Keyless OIDC CI pipeline (Test -> Trivy -> ECR -> GitOps commit)
├── app/                          # Python FastAPI microservice, unit tests & hardened Dockerfile
├── argocd/application.yaml       # Declarative ArgoCD Application (selfHeal & prune enabled)
├── k8s-manifests/                # Deployment, LoadBalancer Service & CPU HPA manifests
└── terraform/                    # Modular AWS IaC (vpc.tf, eks.tf, ecr-oidc.tf, variables.tf)
```

---

## Quick Deployment Guide

1. **Provision AWS Infrastructure (`VPC`, `EKS`, `ECR`, `OIDC`):**
   ```bash
   cd terraform
   terraform init && terraform apply -auto-approve
   aws eks update-kubeconfig --name devsecops-eks-cluster --region ap-south-1
   ```
2. **Bootstrap ArgoCD GitOps & Observability:**
   ```bash
   kubectl create namespace argocd
   kubectl apply -n argocd -f https://githubusercontent.com
   kubectl apply -f argocd/application.yaml

   helm repo add prometheus-community https://github.io
   kubectl create namespace monitoring
   helm install monitoring prometheus-community/kube-prometheus-stack -n monitoring --set grafana.service.type=LoadBalancer
   ```
3. **Clean Teardown (`Zero Orphan Resources`):**
   ```bash
   kubectl delete svc order-service -n default
   kubectl delete svc monitoring-grafana -n monitoring
   cd terraform && terraform destroy -auto-approve
   ```
