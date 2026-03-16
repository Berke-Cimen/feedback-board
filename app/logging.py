"""Logging helpers for application startup."""

import logging


def configure_logging(debug: bool) -> None:
    """Configure application-wide logging once at startup."""
    logging.basicConfig(
        level=logging.DEBUG if debug else logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
