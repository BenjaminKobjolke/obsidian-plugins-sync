"""Central logger: the only place that talks to the logging module."""

import logging
import sys


class AppLogger:
    _logger = logging.getLogger("obsidian_plugins_sync")

    @classmethod
    def configure(cls, level: int = logging.INFO) -> None:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter("%(levelname)s %(message)s"))
        cls._logger.handlers = [handler]
        cls._logger.setLevel(level)

    @classmethod
    def info(cls, message: str) -> None:
        cls._logger.info(message)

    @classmethod
    def warning(cls, message: str) -> None:
        cls._logger.warning(message)

    @classmethod
    def error(cls, message: str) -> None:
        cls._logger.error(message)
