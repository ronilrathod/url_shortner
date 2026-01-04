from aws_cdk import (
    Stack,
    Duration,
    RemovalPolicy,
    CfnOutput,
    aws_dynamodb as dynamodb,
    aws_lambda as _lambda,
    aws_apigatewayv2 as apigwv2,
    aws_apigatewayv2_integrations as integrations,
)
from constructs import Construct


class TinyUrlStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # DynamoDB table: short code -> long URL mapping
        table = dynamodb.Table(
            self,
            "UrlMappings",
            partition_key=dynamodb.Attribute(
                name="code",
                type=dynamodb.AttributeType.STRING,
            ),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,  # on-demand autoscaling
            time_to_live_attribute="expiresAt",                 # TTL attribute (epoch seconds)
            removal_policy=RemovalPolicy.DESTROY,               # deletes table on `cdk destroy`
        )

        # Environment variables shared by both Lambdas
        env = {
            "TABLE_NAME": table.table_name,
            "DEFAULT_TTL_DAYS": "365",
        }

        # Package all Lambda source in one asset (no Docker bundling required on Windows)
        lambda_code = _lambda.Code.from_asset("lambda_src")

        # ---- Lambda: Shorten ----
        shorten_fn = _lambda.Function(
            self,
            "ShortenFn",
            runtime=_lambda.Runtime.PYTHON_3_11,
            handler="shorten.handler.handler",
            code=lambda_code,
            environment=env,
            timeout=Duration.seconds(5),
            memory_size=256,
        )

        # ---- Lambda: Redirect ----
        redirect_fn = _lambda.Function(
            self,
            "RedirectFn",
            runtime=_lambda.Runtime.PYTHON_3_11,
            handler="redirect.handler.handler",
            code=lambda_code,
            environment=env,
            timeout=Duration.seconds(3),
            memory_size=256,
        )

        # Permissions: shorten needs read+write, redirect needs read
        table.grant_read_write_data(shorten_fn)
        table.grant_read_data(redirect_fn)

        # HTTP API Gateway (cheaper than REST API Gateway)
        api = apigwv2.HttpApi(self, "TinyUrlApi")

        # Route: POST /api/shorten
        api.add_routes(
            path="/api/shorten",
            methods=[apigwv2.HttpMethod.POST, apigwv2.HttpMethod.OPTIONS],
            integration=integrations.HttpLambdaIntegration("ShortenIntegration", shorten_fn),
        )

        # Route: GET /{code}
        api.add_routes(
            path="/{code}",
            methods=[apigwv2.HttpMethod.GET],
            integration=integrations.HttpLambdaIntegration("RedirectIntegration", redirect_fn),
        )

        # Output: API base URL
        CfnOutput(self, "ApiUrl", value=api.url)
