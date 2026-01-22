"""
Kalshi Trading Infrastructure

A comprehensive trading system for Kalshi prediction markets with:
- Production-ready API client
- Cost tracking (fees, slippage, taxes)
- Reusable strategy framework
- Risk management
- Data persistence
"""

__version__ = "0.1.0"
__author__ = "Kalshi Trading Infrastructure"

from kalshi_trading.client.api_client import KalshiClient
from kalshi_trading.models.market import Market
from kalshi_trading.models.order import Order
from kalshi_trading.models.position import Position
from kalshi_trading.models.portfolio import Portfolio

__all__ = [
    "KalshiClient",
    "Market",
    "Order",
    "Position",
    "Portfolio",
]
