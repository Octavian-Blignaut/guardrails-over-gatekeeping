"""Unit tests for EksStack."""

import aws_cdk as cdk
from aws_cdk.assertions import Template, Match

from stacks.vpc_stack import VpcStack
from stacks.eks_stack import EksStack

# CDK synthesises EKS clusters as a custom resource backed by a Lambda
_EKS_CLUSTER_TYPE = "Custom::AWSCDK-EKS-Cluster"


def _template() -> Template:
    app = cdk.App()
    vpc_stack = VpcStack(app, "TestVpcStack")
    eks_stack = EksStack(app, "TestEksStack", vpc=vpc_stack.vpc)
    return Template.from_stack(eks_stack)


def test_eks_cluster_created():
    template = _template()
    template.resource_count_is(_EKS_CLUSTER_TYPE, 1)


def test_cluster_logging_enabled():
    template = _template()
    template.has_resource_properties(
        _EKS_CLUSTER_TYPE,
        {
            "Config": Match.object_like(
                {
                    "logging": {
                        "clusterLogging": Match.array_with(
                            [
                                {
                                    "enabled": True,
                                    "types": Match.array_with(["api", "audit"]),
                                }
                            ]
                        )
                    }
                }
            )
        },
    )


def test_secrets_encryption_key_created():
    """KMS key should exist for envelope encryption of Kubernetes secrets."""
    template = _template()
    template.has_resource_properties(
        "AWS::KMS::Key",
        {"EnableKeyRotation": True},
    )


def test_private_endpoint_access():
    template = _template()
    template.has_resource_properties(
        _EKS_CLUSTER_TYPE,
        {
            "Config": Match.object_like(
                {
                    "resourcesVpcConfig": {
                        "endpointPrivateAccess": True,
                        "endpointPublicAccess": False,
                    }
                }
            )
        },
    )


def test_managed_node_group_created():
    template = _template()
    template.resource_count_is("AWS::EKS::Nodegroup", 1)


def test_cluster_outputs_exist():
    template = _template()
    template.has_output("ClusterName", {})
    template.has_output("ClusterArn", {})
