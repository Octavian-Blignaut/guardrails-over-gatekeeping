"""EC2 Stack — compute resources with secure defaults."""

import aws_cdk as cdk
from aws_cdk import aws_ec2 as ec2, aws_iam as iam
from constructs import Construct


class Ec2Stack(cdk.Stack):
    """Creates an EC2 instance in a private subnet with secure defaults.

    Guardrail defaults:
    - IMDSv2 enforced (no IMDSv1)
    - Instance deployed in private subnet
    - SSM Session Manager access instead of open SSH port
    - Minimal IAM role following least-privilege principle
    - EBS volume encrypted by default
    """

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        vpc: ec2.Vpc,
        **kwargs,
    ) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Guardrail: SSM-only access — no SSH key pairs, no open port 22
        role = iam.Role(
            self,
            "InstanceRole",
            assumed_by=iam.ServicePrincipal("ec2.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name(
                    "AmazonSSMManagedInstanceCore"
                )
            ],
        )

        security_group = ec2.SecurityGroup(
            self,
            "InstanceSg",
            vpc=vpc,
            description="EC2 instance security group — no inbound SSH",
            allow_all_outbound=True,
        )

        # Guardrail: IMDSv2 enforced via launch template
        launch_template = ec2.LaunchTemplate(
            self,
            "LaunchTemplate",
            instance_type=ec2.InstanceType.of(
                ec2.InstanceClass.T3, ec2.InstanceSize.MICRO
            ),
            machine_image=ec2.MachineImage.latest_amazon_linux2(),
            security_group=security_group,
            role=role,
            require_imdsv2=True,
            block_devices=[
                ec2.BlockDevice(
                    device_name="/dev/xvda",
                    volume=ec2.BlockDeviceVolume.ebs(
                        20,
                        encrypted=True,
                    ),
                )
            ],
        )

        self.instance = ec2.CfnInstance(
            self,
            "Instance",
            launch_template=ec2.CfnInstance.LaunchTemplateSpecificationProperty(
                launch_template_id=launch_template.launch_template_id,
                version=launch_template.latest_version_number,
            ),
            subnet_id=vpc.private_subnets[0].subnet_id,
        )

        cdk.CfnOutput(
            self,
            "InstanceId",
            value=self.instance.ref,
            export_name="Ec2InstanceId",
        )
