# Raj Shah

Senior DevSecOps & Cloud Security Consultant (AWS • EKS/CKS • Terraform • AI Security) | AWS Community Builder | Building open-source security tooling for cloud & AI agents.

AI-first DevSecOps Engineer with 5 years of experience building and securing multi-account AWS, Terraform, and Kubernetes platforms.
DevSecOps Consultant at Opsnetic (Apr 2021 – Present, remote from India supporting US clients), combining Infrastructure as Code, CI/CD security automation, and cloud governance with modern AI tooling.
AWS Community Builder focused on shipping faster, eliminating operational toil, and strengthening cloud security posture.

## Verified Impact

- Terraformed **9+ AWS accounts**, **30+ AWS service types**, and **300+ resources** using AWS Config and tag-based discovery.
- Automated SAST across **100+ repositories/microservices** with a Jenkins Shared Library, replacing manual scans.
- Cut **EC2 compute spend by 30%** across accounts through AWS Compute Savings Plans.
- Automated monthly production patching for **30+ EC2 instances and EKS clusters** via AWS Systems Manager Quick Setup and maintenance windows.

## Certifications

- **Kubernetes:** CKS (Certified Kubernetes Security Specialist), CKA (Certified Kubernetes Administrator)
- **AWS:** AWS Solutions Architect Associate (SAA-C02)
- **Azure:** Azure Solutions Architect Expert (AZ-305), Azure AI Engineer Associate (AI-102), Azure Administrator Associate (AZ-104)
- **Community:** AWS Community Builder recognized for sharing cloud and DevSecOps expertise globally.

## Focus Areas

- **Multi-account AWS:** cloud governance, VPC migration, security architecture, and FinOps
- **Terraform / OpenTofu:** IaC migration, AWS Config discovery, and cloud security baselines
- **EKS & Karpenter:** Kubernetes cluster security, platform operations, and compute scaling
- **CI/CD security automation:** Jenkins, GitHub Actions, GitLab CI, SAST, and supply-chain hardening
- **Cloud security tooling:** Wiz, Prisma Cloud, Prowler, Trivy, TruffleHog, and Black Duck
- **AI & MCP security:** security tooling and hardening for MCP servers and AI agents

## Featured Open-Source Projects

| Project | Focus | Repository |
| --- | --- | --- |
| **mcp-guard** | Static & config security scanner for MCP servers and AI agent configs (15 rules, SARIF 2.1.0, GitHub Action) | [rajshah001/mcp-guard](https://github.com/rajshah001/mcp-guard) |
| **terraform-aws-devsecops-baseline** | Pure-HCL OpenTofu & Terraform AWS security baseline modules with repo-scoped GitHub Actions OIDC | [rajshah001/terraform-aws-devsecops-baseline](https://github.com/rajshah001/terraform-aws-devsecops-baseline) |
| **tfplan-guard** | Zero-dependency CI guardrail inspecting `terraform` / `tofu show -json` plans to block risky AWS changes before merge | [rajshah001/tfplan-guard](https://github.com/rajshah001/tfplan-guard) |
| **eks-pulse** | Offline EKS cluster security posture, RBAC, and operational health analyzer | [rajshah001/eks-pulse](https://github.com/rajshah001/eks-pulse) |

*(Additional cloud security utilities: [iam-trust-lens](https://github.com/rajshah001/iam-trust-lens) and [aws-config-to-opentofu-demo](https://github.com/rajshah001/aws-config-to-opentofu-demo).)*

## Open-Source Contributions

| Pull Request | Description | Status |
| --- | --- | --- |
| [prowler-cloud/prowler#13789](https://github.com/prowler-cloud/prowler/pull/13789) | Report Google Workspace hardware-key 2SV override failures as `FAIL` | Open |
| [prowler-cloud/prowler#13790](https://github.com/prowler-cloud/prowler/pull/13790) | Add AWS Bedrock AgentCore gateway policy engine `ENFORCE` mode check | Draft |
| [terraform-linters/tflint-ruleset-google#580](https://github.com/terraform-linters/tflint-ruleset-google/pull/580) | Add GCP N4A machine types to `validMachineTypes` | Open |
| [fabraix/playground#12](https://github.com/fabraix/playground/pull/12) | Run production container as non-root and add CI security workflow | Open |
| [fabraix/nyx#1](https://github.com/fabraix/nyx/pull/1) | Pin release Actions to commit SHAs with npm provenance and add CI workflow | Open |
| [AgentPhone-AI/agentphone-mcp#151](https://github.com/AgentPhone-AI/agentphone-mcp/pull/151) | Harden Dockerfile, pin CI Actions to commit SHAs, and add Dependabot | Open |
| [agenticfabriq/mnemiq#357](https://github.com/agenticfabriq/mnemiq/pull/357) | Pin GitHub Actions to commit SHAs, digest-pin Dockerfile, and add Dependabot | Open |

## Contact

- **LinkedIn:** [linkedin.com/in/rajshah001](https://www.linkedin.com/in/rajshah001)
- **GitHub:** [github.com/rajshah001](https://github.com/rajshah001)
- **Email:** [rajshah.comps@gmail.com](mailto:rajshah.comps@gmail.com)
