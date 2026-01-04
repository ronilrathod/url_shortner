import time 
import boto3
from boto3.dynamodb.conditions import Attr 
from .config import TABLE_NAME 

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)

def now_epoch() -> int:
    return int(time.time())

def put_mapping(code: str, long_url: str, expires_at: int | None):
    item = {
        "code": code,
        "long_url": long_url,
        "created_at": now_epoch(),
    }

    if expires_at is not None:
        item["expiresAt"] = expires_at

    table.put_item(
        Item=item,
        ConditionExpression=Attr("code").not_exists(),
    )

def get_mapping(code: str) -> dict | None:
    resp = table.get_item(Key={"code": code})
    return resp.get("Item")

