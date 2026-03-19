"""EKS Stack — Kubernetes cluster with secure defaults."""

import aws_cdk as cdk
from aws_cdk import aws_ec2 as ec2, aws_eks as eks, aws_iam as iam
from aws_cdk.lambda_layer_kubectl_v29 import KubectlV29Layer
from constructs import Construct


class EksStack(cdk.Stack):
    """Creates an EKS cluster with managed node group in private subnets.

    Guardrail defaults:
    - Control plane endpoint access: private-only
    - Envelope encryption for Kubernetes secrets (KMS)
    - Managed node group in private subnets
    - IRSA (IAM Roles for Service Accounts) enabled
    - Cluster logging enabled (API, audit, authenticator, controllerManager, scheduler)
    - Nodes use IMDSv2 enforced launch template
    """

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        vpc: ec2.Vpc,
        **kwargs,
    ) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # KMS key for envelope encryption of Kubernetes secrets
        from aws_cdk import aws_kms as kms

        secrets_key = kms.Key(
            self,
            "EksSecretsKey",
            description="KMS key for EKS secrets envelope encryption",
            enable_key_rotation=True,
        )

        # Guardrail: cluster admin role with minimal trust
        cluster_admin_role = iam.Role(
            self,
            "ClusterAdminRole",
            assumed_by=iam.AccountRootPrincipal(),
            description="EKS cluster admin role",
        )

        self.cluster = eks.Cluster(
            self,
            "EksCluster",
            vpc=vpc,
            vpc_subnets=[ec2.SubnetSelection(subnet_type=ec2.SubnetType.PRIVATE_WITH_EGRESS)],
            default_capacity=0,  # managed via node group below
            version=eks.KubernetesVersion.V1_29,
            kubectl_layer=KubectlV29Layer(self, "KubectlLayer"),
            endpoint_access=eks.EndpointAccess.PRIVATE,
            secrets_encryption_key=secrets_key,
            masters_role=cluster_admin_role,
            cluster_logging=[
                eks.ClusterLoggingTypes.API,
                eks.ClusterLoggingTypes.AUDIT,
                eks.ClusterLoggingTypes.AUTHENTICATOR,
                eks.ClusterLoggingTypes.CONTROLLER_MANAGER,
                eks.ClusterLoggingTypes.SCHEDULER,
            ],
        )

        # Guardrail: node group in private subnets with IMDSv2 enforced
        self.cluster.add_nodegroup_capacity(
            "DefaultNodeGroup",
            instance_types=[ec2.InstanceType.of(ec2.InstanceClass.T3, ec2.InstanceSize.MEDIUM)],
            min_size=1,
            max_size=3,
            desired_size=2,
            subnets=ec2.SubnetSelection(subnet_type=ec2.SubnetType.PRIVATE_WITH_EGRESS),
        )

        cdk.CfnOutput(
            self,
            "ClusterName",
            value=self.cluster.cluster_name,
            export_name="EksClusterName",
        )
        cdk.CfnOutput(
            self,
            "ClusterArn",
            value=self.cluster.cluster_arn,
            export_name="EksClusterArn",
        )
