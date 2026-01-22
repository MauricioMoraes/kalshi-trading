"""
Slippage estimation and tracking.

Models and tracks bid-ask spread impact on execution.
"""

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

from kalshi_trading.models.market import Market


logger = logging.getLogger(__name__)


@dataclass
class SlippageRecord:
    """Record of slippage on a trade."""
    ticker: str
    action: str
    side: str
    quantity: int
    expected_price: float
    actual_price: float
    slippage: float
    timestamp: datetime


class SlippageModel:
    """
    Model and track slippage.

    Estimates slippage based on market conditions and tracks actual slippage.
    """

    def __init__(self):
        """Initialize slippage model."""
        self.slippage_records: List[SlippageRecord] = []
        logger.info("Initialized slippage model")

    def estimate_slippage(
        self,
        market: Market,
        quantity: int,
        action: str,
        side: str
    ) -> float:
        """
        Estimate slippage for a market order.

        Args:
            market: Market data
            quantity: Number of contracts
            action: "buy" or "sell"
            side: "yes" or "no"

        Returns:
            Estimated slippage per contract
        """
        # Simple model: half the spread for small orders
        # (assumes order is small relative to orderbook depth)

        # For small orders (<1% of open interest), use half spread
        if market.open_interest > 0 and quantity < market.open_interest * 0.01:
            return market.spread / 2

        # For larger orders, estimate walking through orderbook
        # Simplified: assume linear price impact proportional to size
        size_factor = min(quantity / (market.open_interest or 1000), 1.0)
        estimated_slippage = market.spread * (0.5 + size_factor * 0.5)

        return estimated_slippage

    def record_slippage(
        self,
        ticker: str,
        action: str,
        side: str,
        quantity: int,
        expected_price: float,
        actual_price: float
    ):
        """
        Record actual slippage.

        Args:
            ticker: Market ticker
            action: "buy" or "sell"
            side: "yes" or "no"
            quantity: Number of contracts
            expected_price: Expected price (usually mid-price)
            actual_price: Actual execution price
        """
        slippage = actual_price - expected_price if action == "buy" else expected_price - actual_price

        record = SlippageRecord(
            ticker=ticker,
            action=action,
            side=side,
            quantity=quantity,
            expected_price=expected_price,
            actual_price=actual_price,
            slippage=slippage,
            timestamp=datetime.now()
        )

        self.slippage_records.append(record)

        logger.debug(
            f"Recorded slippage: {ticker} {action} {side} "
            f"slippage=${slippage:.4f} ({slippage/expected_price*100:.2f}%)"
        )

    def get_average_slippage(self, ticker: Optional[str] = None) -> float:
        """
        Get average slippage.

        Args:
            ticker: Optional ticker filter

        Returns:
            Average slippage per contract
        """
        relevant_records = [
            r for r in self.slippage_records
            if ticker is None or r.ticker == ticker
        ]

        if not relevant_records:
            return 0.0

        total_slippage = sum(abs(r.slippage) for r in relevant_records)
        return total_slippage / len(relevant_records)

    def get_total_slippage(self, ticker: Optional[str] = None) -> float:
        """
        Get total slippage cost.

        Args:
            ticker: Optional ticker filter

        Returns:
            Total slippage (sum of slippage * quantity)
        """
        relevant_records = [
            r for r in self.slippage_records
            if ticker is None or r.ticker == ticker
        ]

        return sum(abs(r.slippage) * r.quantity for r in relevant_records)

    def get_slippage_stats(self) -> dict:
        """
        Get slippage statistics.

        Returns:
            Dict of slippage metrics
        """
        if not self.slippage_records:
            return {
                "total_trades": 0,
                "avg_slippage": 0.0,
                "total_slippage": 0.0,
                "max_slippage": 0.0,
                "min_slippage": 0.0
            }

        slippages = [abs(r.slippage) for r in self.slippage_records]

        return {
            "total_trades": len(self.slippage_records),
            "avg_slippage": sum(slippages) / len(slippages),
            "total_slippage": self.get_total_slippage(),
            "max_slippage": max(slippages),
            "min_slippage": min(slippages)
        }

    def __repr__(self) -> str:
        total = self.get_total_slippage()
        return f"SlippageModel(records={len(self.slippage_records)}, total=${total:.2f})"
