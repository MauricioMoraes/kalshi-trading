"""
Logging configuration.

Setup structured logging for the trading system.
"""

import logging
import os
from datetime import datetime


def setup_logging(
    log_dir: str = "./logs",
    level: str = "INFO",
    log_to_console: bool = True,
    log_to_file: bool = True
):
    """
    Configure logging for the trading system.

    Args:
        log_dir: Directory for log files
        level: Logging level (DEBUG, INFO, WARNING, ERROR)
        log_to_console: If True, log to console
        log_to_file: If True, log to files
    """
    # Create log directory
    if log_to_file:
        os.makedirs(log_dir, exist_ok=True)

    # Get root logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, level.upper()))

    # Clear existing handlers
    logger.handlers.clear()

    # Format
    formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)-25s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Console handler
    if log_to_console:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    # File handlers
    if log_to_file:
        # Main log file
        main_log_path = os.path.join(log_dir, f"trading_{datetime.now():%Y%m%d}.log")
        file_handler = logging.FileHandler(main_log_path)
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        # Error log file
        error_log_path = os.path.join(log_dir, f"errors_{datetime.now():%Y%m%d}.log")
        error_handler = logging.FileHandler(error_log_path)
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(formatter)
        logger.addHandler(error_handler)

    logger.info(f"Logging initialized: level={level}, console={log_to_console}, file={log_to_file}")
