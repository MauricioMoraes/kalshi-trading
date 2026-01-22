"""
Position data model.

Represents an open or closed position in a Kalshi market.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from kalshi_trading.models.market import Market


@dataclass
class Position:
    """
    Trading position in a Kalshi market.

    Tracks entry, current state, and P&L.
    """

    position_id: str
    ticker: str
    side: str  # "yes" or "no"
    quantity: int
    entry_price: float  # as decimal (e.g., 0.65)
    entry_cost: float  # total cost to open position
    entry_time: datetime

    # Current state
    current_price: float = 0.0
    market: Optional[Market] = None

    # Exit tracking
    is_closed: bool = False
    exit_price: Optional[float] = None
    exit_time: Optional[datetime] = None
    exit_proceeds: Optional[float] = None

    # Cost tracking
    entry_slippage: float = 0.0
    exit_slippage: float = 0.0
    fees: float = 0.0

    @property
    def unrealized_pnl(self) -> float:
        """Calculate unrealized P&L."""
        if self.is_closed:
            return 0.0

        if self.side == "yes":
            value_per_contract = self.current_price
        else:
            value_per_contract = 1.0 - self.current_price

        current_value = value_per_contract * self.quantity
        return current_value - self.entry_cost

    @property
    def realized_pnl(self) -> float:
        """Calculate realized P&L (only for closed positions)."""
        if not self.is_closed or self.exit_proceeds is None:
            return 0.0

        gross_pnl = self.exit_proceeds - self.entry_cost
        net_pnl = gross_pnl - self.fees - self.entry_slippage - self.exit_slippage
        return net_pnl

    @property
    def total_pnl(self) -> float:
        """Total P&L (unrealized if open, realized if closed)."""
        return self.realized_pnl if self.is_closed else self.unrealized_pnl

    @property
    def pnl_percentage(self) -> float:
        """P&L as percentage of entry cost."""
        if self.entry_cost == 0:
            return 0.0
        return (self.total_pnl / self.entry_cost) * 100

    @property
    def holding_period_days(self) -> int:
        """Get holding period in days."""
        end_time = self.exit_time if self.is_closed else datetime.now()
        return (end_time - self.entry_time).days

    @property
    def holding_period_hours(self) -> float:
        """Get holding period in hours."""
        end_time = self.exit_time if self.is_closed else datetime.now()
        return (end_time - self.entry_time).total_seconds() / 3600

    def update_current_price(self, price: float):
        """
        Update current market price.

        Args:
            price: New current price
        """
        self.current_price = price

    def update_from_market(self, market: Market):
        """
        Update position from market data.

        Args:
            market: Market data
        """
        self.market = market

        # Update current price based on side (use bid for realistic exit)
        if self.side == "yes":
            self.current_price = market.yes_bid / 100.0
        else:
            self.current_price = market.no_bid / 100.0

    def close(
        self,
        exit_price: float,
        exit_slippage: float = 0.0,
        exit_fees: float = 0.0
    ):
        """
        Close the position.

        Args:
            exit_price: Exit price per contract
            exit_slippage: Slippage on exit
            exit_fees: Fees on exit
        """
        self.is_closed = True
        self.exit_price = exit_price
        self.exit_time = datetime.now()
        self.exit_proceeds = exit_price * self.quantity
        self.exit_slippage = exit_slippage
        self.fees += exit_fees

    def calculate_pnl_at_price(self, price: float) -> float:
        """
        Calculate what P&L would be at a given price.

        Args:
            price: Hypothetical exit price

        Returns:
            P&L at that price
        """
        if self.side == "yes":
            value = price * self.quantity
        else:
            value = (1.0 - price) * self.quantity

        return value - self.entry_cost - self.fees

    def should_take_profit(self, target_profit_pct: float) -> bool:
        """
        Check if position has reached profit target.

        Args:
            target_profit_pct: Target profit percentage (e.g., 0.20 for 20%)

        Returns:
            True if profit target reached
        """
        return self.pnl_percentage >= (target_profit_pct * 100)

    def should_stop_loss(self, stop_loss_pct: float) -> bool:
        """
        Check if position has hit stop loss.

        Args:
            stop_loss_pct: Stop loss percentage (e.g., 0.10 for 10%)

        Returns:
            True if stop loss hit
        """
        return self.pnl_percentage <= -(stop_loss_pct * 100)

    @classmethod
    def from_api_response(cls, data: dict, market: Optional[Market] = None) -> "Position":
        """
        Create Position from Kalshi API response.

        Args:
            data: Position data from API
            market: Optional market data

        Returns:
            Position instance
        """
        # API gives us: ticker, position (quantity), side, total_cost, resting_orders_count
        ticker = data["market_ticker"]
        quantity = data["position"]
        side = data["side"]
        total_cost = data["total_cost"] / 100.0  # Convert cents to dollars

        entry_price = total_cost / quantity if quantity > 0 else 0.0

        position = cls(
            position_id=f"{ticker}_{side}",
            ticker=ticker,
            side=side,
            quantity=quantity,
            entry_price=entry_price,
            entry_cost=total_cost,
            entry_time=datetime.now(),
            market=market
        )

        # Update current price from market if available
        if market:
            position.update_from_market(market)

        return position

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "position_id": self.position_id,
            "ticker": self.ticker,
            "side": self.side,
            "quantity": self.quantity,
            "entry_price": self.entry_price,
            "entry_cost": self.entry_cost,
            "entry_time": self.entry_time.isoformat(),
            "current_price": self.current_price,
            "is_closed": self.is_closed,
            "exit_price": self.exit_price,
            "exit_time": self.exit_time.isoformat() if self.exit_time else None,
            "unrealized_pnl": self.unrealized_pnl,
            "realized_pnl": self.realized_pnl,
            "total_pnl": self.total_pnl,
            "pnl_percentage": self.pnl_percentage,
            "holding_period_days": self.holding_period_days,
            "fees": self.fees,
            "entry_slippage": self.entry_slippage,
            "exit_slippage": self.exit_slippage
        }

    def __repr__(self) -> str:
        status = "closed" if self.is_closed else "open"
        pnl_str = f"{self.total_pnl:+.2f}" if self.total_pnl != 0 else "0.00"
        return (
            f"Position(ticker='{self.ticker}', "
            f"{self.quantity}x {self.side} "
            f"@{self.entry_price:.2f}, "
            f"current={self.current_price:.2f}, "
            f"pnl={pnl_str}, "
            f"status={status})"
        )
