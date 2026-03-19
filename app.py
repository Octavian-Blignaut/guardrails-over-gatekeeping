#!/usr/bin/env python3
"""
Guardrails-over-Gatekeeping — CDK App Entry Point

Bootstraps three stacks:
  - VpcStack       : shared networking layer
  - Ec2Stack       : compute resources
  - EksStack       : Kubernetes (EKS) cluster

The right path is the easiest path.
"""

import aws_cdk as cdk

from stacks.vpc_stack import VpcStack
from stacks.ec2_stack import Ec2Stack
from stacks.eks_stack import EksStack

app = cdk.App()

env = cdk.Environment(
    account=app.node.try_get_context("account"),
    region=app.node.try_get_context("region") or "us-east-1",
)

vpc_stack = VpcStack(app, "VpcStack", env=env)

ec2_stack = Ec2Stack(app, "Ec2Stack", vpc=vpc_stack.vpc, env=env)
ec2_stack.add_dependency(vpc_stack)

eks_stack = EksStack(app, "EksStack", vpc=vpc_stack.vpc, env=env)
eks_stack.add_dependency(vpc_stack)

app.synth()
