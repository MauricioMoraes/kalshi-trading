"""
Trading logic module.

Provides:
- Strategy base class framework
- Order execution with slippage tracking
- Position management
"""

from kalshi_trading.trading.strategy_base import KalshiStrategy
from kalshi_trading.trading.execution import ExecutionEngine, ExecutionResult
from kalshi_trading.trading.position_manager import PositionManager

__all__ = [
    "KalshiStrategy",
    "ExecutionEngine",
    "ExecutionResult",
    "PositionManager",
]
