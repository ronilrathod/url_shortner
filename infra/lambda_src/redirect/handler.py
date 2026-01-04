from common.db import get_mapping

def response(status: int, body: dict):
    return {
        "statusCode": status,
        "headers": {
            "content-type": "application/json",
            "access-control-allow-origin": "*",
        },
        "body": __import__("json").dumps(body),
    }

def handler(event, context):
    code = event["pathParameters"]["code"]

    item = get_mapping(code)
    if not item:
        return response(404, {"error": "Short URL not found"})

    return {
        "statusCode": 302,
        "headers": {
            "Location": item["long_url"],
            "Cache-Control": "no-store"
        },
        "body": "",
    }
