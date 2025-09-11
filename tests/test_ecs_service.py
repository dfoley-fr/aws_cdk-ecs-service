import pytest
from aws_cdk.assertions import Template, Match
from aws_cdk import App, Stack
from ecs_service_stack import ECSServiceStack

def test_ecs_service_stack_template(monkeypatch):
    # Patch Fn.import_value to return a dummy cluster ARN
    class DummyFn:
        @staticmethod
        def import_value(val):
            return "dummy-cluster-arn"
        @staticmethod
        def sub(template, mapping=None):
            return template.replace("${ECSStackName}", mapping["ECSStackName"])
    monkeypatch.setattr("aws_cdk.Fn", DummyFn)

    app = App()
    stack = Stack(app, "TestStack")
    ECSServiceStack(
        scope=stack,
        id="ECSService",
        ecs_stack_name="MyStack",
        desired_count=1,
        task_definition_arn="dummy-task-def-arn",
        health_check_grace_period_seconds=60,
        container_port=80,
        target_group_arn="dummy-tg-arn",
        containername="test-container",
        maximum_percent=200,
        minimum_healthy_percent=100
    )

    template = Template.from_stack(stack)

    # Assert ECS Service resource exists
    template.has_resource_properties("AWS::ECS::Service", {
        "Cluster": Match.any_value(),
        "DesiredCount": 1,
        "TaskDefinition": "dummy-task-def-arn",
        "HealthCheckGracePeriodSeconds": 60,
        "EnableExecuteCommand": True,
        "LoadBalancers": Match.array_with([
            Match.object_like({
                "ContainerName": "test-container",
                "ContainerPort": 80,
                "TargetGroupArn": "dummy-tg-arn"
            })
        ])
    })

    # Assert Outputs exist
    template.has_output("ECSServiceName", {
        "Export": Match.object_like({"Name": "MyStack-ECSServiceName"})
    })
    template.has_output("ECSServiceARN", {
        "Export": Match.object_like({"Name": "MyStack-ECSServiceARN"})
    })
    template.has_output("ECSServiceId", {
        "Export": Match.object_like({"Name": "MyStack-ECSServiceId"})
    })