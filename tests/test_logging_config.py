from __future__ import annotations

import logging

from tg_learning_bot.app.logging_config import setup_logging


def test_setup_logging() -> None:
    setup_logging()
    root_logger = logging.getLogger()
    assert any(isinstance(handler, logging.StreamHandler) for handler in root_logger.handlers)
