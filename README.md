# Guardrails over Gatekeeping

> **The right path is the easiest path.**

Self-service AWS platform that lets developers deploy secure infrastructure
autonomously with one command. Built in Python + AWS CDK to prove that
guardrails are more effective — and more developer-friendly — than gatekeeping.

---

## Architecture — New Way 🎉

```
        😊  (you)
         |
   Self-Service Portal
   (Flask web UI)
         |
   Python + AWS CDK
      /    |    \
    VPC   EC2   Kubernetes
    ✅    ✅     ✅ (EKS)
```

Each leaf stack ships with security guardrails enabled **by default** — no
security review bottleneck, no ticket queue.

---

## Project Structure

```
.
├── app.py                    # CDK app entry point (bootstraps all stacks)
├── cdk.json                  # CDK configuration
├── requirements.txt          # Runtime dependencies
├── requirements-dev.txt      # Dev / test dependencies
├── stacks/
│   ├── vpc_stack.py          # VPC with flow logs, public+private subnets
│   ├── ec2_stack.py          # EC2 with IMDSv2, encrypted EBS, SSM access
│   └── eks_stack.py          # EKS with private endpoint, secrets encryption
├── portal/
│   ├── app.py                # Flask self-service portal
│   ├── templates/index.html  # Dashboard with branching-tree UI
│   └── static/style.css      # Styles
└── tests/unit/               # CDK assertion tests for each stack
```

---

## Guardrail Defaults

| Resource | Guardrails baked in |
|----------|---------------------|
| **VPC**  | Flow logs, private subnets, NAT gateway, DNS enabled |
| **EC2**  | IMDSv2 required, EBS encrypted, SSM-only (no SSH), least-privilege IAM |
| **EKS**  | Private API endpoint, KMS secrets encryption, cluster audit logging, IRSA |

---

## Quick Start

### 1 — Install dependencies

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
```

### 2 — Run the Self-Service Portal

```bash
python portal/app.py
# -> http://localhost:5000
```

### 3 — Deploy all stacks

```bash
cdk bootstrap   # first time only
cdk deploy --all
```

Or deploy individual stacks:

```bash
cdk deploy VpcStack
cdk deploy Ec2Stack
cdk deploy EksStack
```

### 4 — Run tests

```bash
pytest
```

---

## Philosophy

Instead of blocking developers with approval gates and long security reviews,
this platform **encodes security as code**. The secure option is also the
default option — so teams ship faster _and_ safer.
