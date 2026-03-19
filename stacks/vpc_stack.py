"""VPC Stack — shared networking layer with secure defaults."""

import aws_cdk as cdk
from aws_cdk import aws_ec2 as ec2
from constructs import Construct


class VpcStack(cdk.Stack):
    """Creates a VPC with public and private subnets across two AZs.

    Guardrail defaults:
    - Flow logs enabled (CloudWatch)
    - DNS resolution and hostnames enabled
    - Private subnets for workloads; public subnets for load balancers only
    - NAT Gateway for outbound traffic from private subnets
    """

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        self.vpc = ec2.Vpc(
            self,
            "Vpc",
            max_azs=2,
            nat_gateways=1,
            subnet_configuration=[
                ec2.SubnetConfiguration(
                    name="Public",
                    subnet_type=ec2.SubnetType.PUBLIC,
                    cidr_mask=24,
                ),
                ec2.SubnetConfiguration(
                    name="Private",
                    subnet_type=ec2.SubnetType.PRIVATE_WITH_EGRESS,
                    cidr_mask=24,
                ),
            ],
            enable_dns_hostnames=True,
            enable_dns_support=True,
        )

        # Guardrail: VPC flow logs for network visibility
        self.vpc.add_flow_log("FlowLog")

        cdk.CfnOutput(self, "VpcId", value=self.vpc.vpc_id, export_name="VpcId")
        cdk.CfnOutput(
            self,
            "PrivateSubnetIds",
            value=cdk.Fn.join(
                ",",
                [s.subnet_id for s in self.vpc.private_subnets],
            ),
            export_name="PrivateSubnetIds",
        )
