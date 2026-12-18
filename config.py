"""Read operational settings from environment; no secrets are required."""
import os


def read_port(default=5000):
    raw = os.environ.get("PORT", str(default))
    try:
        port = int(raw)
    except ValueError as exc:
        raise ValueError("PORT must be an integer") from exc
    if not 1 <= port <= 65535:
        raise ValueError("PORT must be between 1 and 65535")
    return port


class Config:
    MAX_CONTENT_LENGTH = 32 * 1024
    DEBUG = False
    TESTING = False
