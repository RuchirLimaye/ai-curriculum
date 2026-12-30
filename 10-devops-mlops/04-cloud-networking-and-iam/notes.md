# 04 - Cloud Networking & IAM — Notes

## 1. Problem Statement
Isolate AI services in private cloud networks and enforce least-privilege IAM without static long-lived secrets.

## 2. Prerequisites
[01-foundations/02-networking-fundamentals](../../01-foundations/02-networking-fundamentals/notes.md)

## 3. Intuitive Explanation
A VPC partitions cloud IP space into public subnets (load balancers/NAT) and private subnets (app servers, GPUs, DBs). IAM policies evaluate explicit Deny > Allow; OIDC federation replaces static access keys.

## 4. Formal Definition
- **CIDR host count:** $2^{32 - p} - 2$ (cloud reserves 5 IPs in AWS).
- **Policy evaluation:** Default Deny $\to$ Explicit Deny overrides any Allow.

## 5. Mathematical Derivation
A `/24` subnet has $2^{8} = 256$ total IPs; a `/16` VPC has $65{,}536$ IPs.

### Detailed Mechanics
1. **Private Subnets & NAT:** Model servers and DBs live in private subnets with no public IPs; outbound package pulls route through NAT Gateway or VPC endpoints.
2. **IAM Evaluation:** Explicit Deny always wins over Allow.

## 6. Worked Examples
LLM inference pods sit in private subnets, reachable only via an ALB in public subnets on port 443.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
VPC design, Security Groups, ALB/NLB routing, IAM role assumption, Workload Identity / OIDC.

## 9. Limitations & Failure Modes
Overly broad `0.0.0.0/0` ingress or `Action: "*"` IAM policies expose internal model weights and data.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
AWS VPC & IAM Best Practices; GCP VPC & Workload Identity Docs.
