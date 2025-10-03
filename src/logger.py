"""Structured logging utility"""
import logging
from pathlib import Path
from typing import Optional

from src.config import Config


class BotLogger:
    """Structured logger for trading bot"""

    def __init__(self, log_file: Optional[str] = None, level: Optional[str] = None):
        log_file = log_file or Config.LOG_FILE
        level_name = (level or Config.LOG_LEVEL).upper()
        level_val = getattr(logging, level_name, logging.INFO)

        self.logger = logging.getLogger('BinanceFuturesBot')
        self.logger.setLevel(level_val)
        self.logger.propagate = False

        if not self.logger.handlers:
            # Ensure directory exists
            log_path = Path(log_file)
            if log_path.parent and str(log_path.parent) != '.':
                log_path.parent.mkdir(parents=True, exist_ok=True)

            # File handler
            fh = logging.FileHandler(log_file)
            fh.setLevel(level_val)

            # Console handler
            ch = logging.StreamHandler()
            ch.setLevel(level_val)

            fmt = logging.Formatter(
                '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            fh.setFormatter(fmt)
            ch.setFormatter(fmt)

            self.logger.addHandler(fh)
            self.logger.addHandler(ch)

    def info(self, message: str):
        self.logger.info(message)

    def warning(self, message: str):
        self.logger.warning(message)

    def error(self, message: str):
        self.logger.error(message)
