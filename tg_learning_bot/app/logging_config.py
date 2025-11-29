"""统一的日志配置。"""
from __future__ import annotations

import logging
from logging.config import dictConfig


LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "standard": {
            "format": "%(asctime)s [%(levelname)s] %(name)s - %(message)s",
        }
    },
    "handlers": {
        "default": {
            "level": "INFO",
            "formatter": "standard",
            "class": "logging.StreamHandler",
        }
    },
    "root": {
        "handlers": ["default"],
        "level": "INFO",
    },
}


def setup_logging() -> None:
    """应用启动时调用，初始化 logging 配置。"""

    dictConfig(LOGGING_CONFIG)
    logging.getLogger(__name__).info("Logging is configured")
