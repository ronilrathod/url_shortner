import secrets
import string

ALPHABET = string.digits + string.ascii_lowercase + string.ascii_uppercase

def random_code(length: int = 8) -> str:
    return ''.join(secrets.choice(ALPHABET) for _ in range(length))
    