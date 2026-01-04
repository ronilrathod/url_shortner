import json
import time 
import re  
from botocore.exceptions import ClientError

from common.base62 import random_code
from common.db import put_mapping
from common.config import DEFAULT_TTL_DAYS

URL_RE = re.compile(r"^https?://", re.IGNORECASE)

def response(status: int, body: dict):
    return {
        "statusCode": status,
        "headers": {
            "content-type": "application/json",
            "access-control-allow-origin": "*",
            "access-control-allow-methods": "POST, OPTIONS",
            "access-control-allow-headers": "*",
        },
        "body": json.dumps(body),
    }

def handler(event, context):
    if event["requestContext"]["http"]["method"] == "OPTIONS":
        return response(200, {"ok" : True})

    data = json.loads(event.get("body") or "{}")
    long_url = (data.get("longUrl") or "").strip()
    ttl_days_raw = data.get("ttlDays", DEFAULT_TTL_DAYS)
    try:
        ttl_days = int(ttl_days_raw)
    except (TypeError, ValueError):
        return response(400, {"error": "ttlDays must be an integer"})

    if not long_url or not URL_RE.match(long_url):
        return response(400, {"error": "Invalid URL. Must start with http:// or https://"})

    expires_at = int(time.time()) + ttl_days * 24 * 60 * 60

    for _ in range(10):
        code = random_code()
        try: 
            put_mapping(code, long_url, expires_at)

            host = event["headers"].get("host","")
            short_url = f"https://{host}/{code}"

            return response(200, {
                "code": code,
                "shortUrl": short_url,
                "longUrl": long_url,
                "expiresAt": expires_at,
            })

        except ClientError as e:
            if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
                continue
            raise

    return response(500, {"error": "Failed to create short URL. Please try again."})
