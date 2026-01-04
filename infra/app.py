#!/usr/bin/env python3
import aws_cdk as cdk
from stacks.tinyurl_stack import TinyUrlStack

app = cdk.App()
TinyUrlStack(app, "TinyUrlStack")
app.synth()
