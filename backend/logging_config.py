"""Centralized logging configuration for Smart Surveillance System Pro."""

import logging
import sys
from config import settings


def setup_logging() -> logging.Logger:
    """Configure root logger with consistent formatting and level."""
    log_level = getattr(logging, settings.log_level.upper(), logging.INFO)
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[logging.StreamHandler(sys.stdout)],
        force=True,
    )
    return logging.getLogger("smart_surveillance")


logger = setup_logging()
