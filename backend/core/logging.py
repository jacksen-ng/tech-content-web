"""Logging setup with helpers for masking secrets in log lines."""

import logging
import sys


def setup_logging(level: str = "INFO") -> None:
    """Configure the root logger to emit structured lines on stdout."""

    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        stream=sys.stdout,
    )


def mask_secret(value: str | None) -> str:
    """Return a redacted form of value safe to print in logs."""

    if not value:
        return "<empty>"
    if len(value) <= 8:
        return "***"
    return f"{'*' * (len(value) - 4)}{value[-4:]}"
