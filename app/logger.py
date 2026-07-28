"""Central logging configuration."""

import logging
from pathlib import Path


class Logger:
    """Configure and expose the calculator's file logger."""

    @staticmethod
    def configure(log_file: Path, encoding: str = "utf-8") -> logging.Logger:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        logger = logging.getLogger("calculator")
        logger.handlers.clear()
        logger.setLevel(logging.INFO)
        handler = logging.FileHandler(log_file, encoding=encoding)
        handler.setFormatter(
            logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
        )
        logger.addHandler(handler)
        logger.propagate = False
        return logger
