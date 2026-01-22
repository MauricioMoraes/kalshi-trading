"""
Configuration management.

Load and manage configuration from YAML files and environment variables.
"""

import os
import yaml
from typing import Any, Optional
import logging


logger = logging.getLogger(__name__)


class Config:
    """Configuration manager for Kalshi trading system."""

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize configuration.

        Args:
            config_path: Path to YAML config file (optional)
        """
        self.config = {}

        # Load from file if provided
        if config_path and os.path.exists(config_path):
            self.load_from_file(config_path)

        # Override with environment variables
        self.load_from_env()

        logger.info("Configuration loaded")

    def load_from_file(self, filepath: str):
        """
        Load configuration from YAML file.

        Args:
            filepath: Path to YAML file
        """
        with open(filepath) as f:
            file_config = yaml.safe_load(f)
            self.config.update(file_config or {})

        logger.info(f"Loaded config from {filepath}")

    def load_from_env(self):
        """Load configuration from environment variables."""
        # API configuration
        if "KALSHI_API_KEY" in os.environ:
            self.config.setdefault("api", {})
            self.config["api"]["key"] = os.environ["KALSHI_API_KEY"]

        if "KALSHI_API_HOST" in os.environ:
            self.config.setdefault("api", {})
            self.config["api"]["host"] = os.environ["KALSHI_API_HOST"]

        # Database
        if "KALSHI_DB_PATH" in os.environ:
            self.config.setdefault("database", {})
            self.config["database"]["path"] = os.environ["KALSHI_DB_PATH"]

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value.

        Args:
            key: Configuration key (supports dot notation, e.g., "api.host")
            default: Default value if key not found

        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def set(self, key: str, value: Any):
        """
        Set configuration value.

        Args:
            key: Configuration key (supports dot notation)
            value: Value to set
        """
        keys = key.split('.')
        config = self.config

        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]

        config[keys[-1]] = value

    def __repr__(self) -> str:
        return f"Config(keys={list(self.config.keys())})"


# Default configuration
DEFAULT_CONFIG = {
    "api": {
        "host": "https://api.elections.kalshi.com",
        "rate_limit": 10,
        "timeout": 30
    },
    "trading": {
        "max_position_size_pct": 0.10,
        "max_total_exposure_pct": 0.80,
        "max_daily_loss_pct": 0.05,
        "position_sizing_method": "fixed_fraction"
    },
    "strategy": {
        "min_liquidity_volume": 5000,
        "max_spread_pct": 0.05,
        "kelly_fraction": 0.5
    },
    "logging": {
        "level": "INFO",
        "directory": "./logs"
    },
    "database": {
        "path": "kalshi_trading.db"
    }
}
