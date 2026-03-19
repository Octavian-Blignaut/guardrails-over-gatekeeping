"""Unit tests for Ec2Stack."""

import aws_cdk as cdk
from aws_cdk.assertions import Template, Match

from stacks.vpc_stack import VpcStack
from stacks.ec2_stack import Ec2Stack


def _template() -> Template:
    app = cdk.App()
    vpc_stack = VpcStack(app, "TestVpcStack")
    ec2_stack = Ec2Stack(app, "TestEc2Stack", vpc=vpc_stack.vpc)
    return Template.from_stack(ec2_stack)


def test_launch_template_created():
    template = _template()
    template.resource_count_is("AWS::EC2::LaunchTemplate", 1)


def test_imdsv2_enforced():
    template = _template()
    template.has_resource_properties(
        "AWS::EC2::LaunchTemplate",
        {
            "LaunchTemplateData": {
                "MetadataOptions": {
                    "HttpTokens": "required",
                }
            }
        },
    )


def test_ebs_encrypted():
    template = _template()
    template.has_resource_properties(
        "AWS::EC2::LaunchTemplate",
        {
            "LaunchTemplateData": {
                "BlockDeviceMappings": [
                    {
                        "Ebs": {
                            "Encrypted": True,
                        }
                    }
                ]
            }
        },
    )


def test_ssm_policy_attached():
    template = _template()
    template.has_resource_properties(
        "AWS::IAM::Role",
        {
            "ManagedPolicyArns": [
                {
                    "Fn::Join": [
                        "",
                        [
                            "arn:",
                            {"Ref": "AWS::Partition"},
                            ":iam::aws:policy/AmazonSSMManagedInstanceCore",
                        ],
                    ]
                }
            ]
        },
    )


def test_security_group_no_inbound_rules():
    """Security group should have no ingress rules (SSM-only access)."""
    template = _template()
    template.has_resource_properties(
        "AWS::EC2::SecurityGroup",
        {
            "SecurityGroupIngress": Match.absent(),
        },
    )


def test_instance_id_output_exists():
    template = _template()
    template.has_output("InstanceId", {})
