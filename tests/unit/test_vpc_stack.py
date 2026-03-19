"""Unit tests for VpcStack."""

import aws_cdk as cdk
from aws_cdk.assertions import Template

from stacks.vpc_stack import VpcStack


def _template() -> Template:
    app = cdk.App()
    stack = VpcStack(app, "TestVpcStack")
    return Template.from_stack(stack)


def test_vpc_created():
    template = _template()
    template.resource_count_is("AWS::EC2::VPC", 1)


def test_vpc_has_dns_enabled():
    template = _template()
    template.has_resource_properties(
        "AWS::EC2::VPC",
        {
            "EnableDnsHostnames": True,
            "EnableDnsSupport": True,
        },
    )


def test_flow_log_created():
    template = _template()
    template.resource_count_is("AWS::EC2::FlowLog", 1)


def test_public_and_private_subnets_created():
    template = _template()
    # 2 AZs × 2 subnet types = 4 subnets
    template.resource_count_is("AWS::EC2::Subnet", 4)


def test_nat_gateway_created():
    template = _template()
    # 1 NAT gateway for private-subnet egress
    template.resource_count_is("AWS::EC2::NatGateway", 1)


def test_vpc_id_output_exists():
    template = _template()
    template.has_output("VpcId", {})
