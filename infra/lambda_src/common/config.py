import os

# DynamoDB table name is required at runtime
TABLE_NAME = os.environ["TABLE_NAME"]

# Default TTL (days) for newly created short URLs
DEFAULT_TTL_DAYS = int(os.environ.get("DEFAULT_TTL_DAYS", "365"))