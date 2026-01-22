"""
Order data model.

Represents a Kalshi order with all tracking information.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from enum import Enum


class OrderStatus(Enum):
    """Order status enum."""
    PENDING = "pending"
    RESTING = "resting"
    FILLED = "filled"
    PARTIALLY_FILLED = "partially_filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"


class OrderType(Enum):
    """Order type enum."""
    MARKET = "market"
    LIMIT = "limit"


@dataclass
class Order:
    """Kalshi order."""

    order_id: str
    ticker: str
    action: str  # "buy" or "sell"
    side: str  # "yes" or "no"
    count: int
    order_type: OrderType
    status: OrderStatus

    # Pricing (in cents for limit orders)
    yes_price: Optional[int] = None
    no_price: Optional[int] = None

    # Fill tracking
    filled_count: int = 0
    remaining_count: Optional[int] = None

    # Timestamps
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    expiration_ts: Optional[datetime] = None

    # Internal tracking
    client_order_id: Optional[str] = None

    @property
    def is_buy(self) -> bool:
        """Check if order is a buy."""
        return self.action == "buy"

    @property
    def is_sell(self) -> bool:
        """Check if order is a sell."""
        return self.action == "sell"

    @property
    def is_market_order(self) -> bool:
        """Check if order is a market order."""
        return self.order_type == OrderType.MARKET

    @property
    def is_limit_order(self) -> bool:
        """Check if order is a limit order."""
        return self.order_type == OrderType.LIMIT

    @property
    def is_filled(self) -> bool:
        """Check if order is completely filled."""
        return self.status == OrderStatus.FILLED

    @property
    def is_active(self) -> bool:
        """Check if order is active (pending or resting)."""
        return self.status in [OrderStatus.PENDING, OrderStatus.RESTING, OrderStatus.PARTIALLY_FILLED]

    @property
    def fill_percentage(self) -> float:
        """Get fill percentage (0-1)."""
        if self.count == 0:
            return 0.0
        return self.filled_count / self.count

    @property
    def limit_price(self) -> Optional[float]:
        """Get limit price as decimal."""
        if self.side == "yes" and self.yes_price is not None:
            return self.yes_price / 100.0
        elif self.side == "no" and self.no_price is not None:
            return self.no_price / 100.0
        return None

    def update_status(self, new_status: str):
        """
        Update order status.

        Args:
            new_status: New status string
        """
        try:
            self.status = OrderStatus(new_status)
            self.updated_at = datetime.now()
        except ValueError:
            # Handle unknown status
            pass

    def update_fills(self, filled_count: int):
        """
        Update fill information.

        Args:
            filled_count: New filled count
        """
        self.filled_count = filled_count
        self.remaining_count = self.count - filled_count

        if self.filled_count >= self.count:
            self.status = OrderStatus.FILLED
        elif self.filled_count > 0:
            self.status = OrderStatus.PARTIALLY_FILLED

        self.updated_at = datetime.now()

    @classmethod
    def from_api_response(cls, data: dict) -> "Order":
        """
        Create Order instance from Kalshi API response.

        Args:
            data: Order data dict from API

        Returns:
            Order instance
        """
        # Parse timestamps
        created_at = None
        if "created_at" in data:
            try:
                created_at = datetime.fromisoformat(data["created_at"].replace("Z", "+00:00"))
            except (ValueError, AttributeError):
                pass

        updated_at = None
        if "updated_at" in data:
            try:
                updated_at = datetime.fromisoformat(data["updated_at"].replace("Z", "+00:00"))
            except (ValueError, AttributeError):
                pass

        expiration_ts = None
        if "expiration_ts" in data:
            try:
                expiration_ts = datetime.fromtimestamp(data["expiration_ts"])
            except (ValueError, TypeError):
                pass

        # Parse order type
        order_type_str = data.get("type", "market")
        try:
            order_type = OrderType(order_type_str)
        except ValueError:
            order_type = OrderType.MARKET

        # Parse status
        status_str = data.get("status", "pending")
        try:
            status = OrderStatus(status_str)
        except ValueError:
            status = OrderStatus.PENDING

        return cls(
            order_id=data["order_id"],
            ticker=data["ticker"],
            action=data["action"],
            side=data["side"],
            count=data["count"],
            order_type=order_type,
            status=status,
            yes_price=data.get("yes_price"),
            no_price=data.get("no_price"),
            filled_count=data.get("filled_count", 0),
            remaining_count=data.get("remaining_count"),
            created_at=created_at,
            updated_at=updated_at,
            expiration_ts=expiration_ts,
            client_order_id=data.get("client_order_id")
        )

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "order_id": self.order_id,
            "ticker": self.ticker,
            "action": self.action,
            "side": self.side,
            "count": self.count,
            "order_type": self.order_type.value,
            "status": self.status.value,
            "yes_price": self.yes_price,
            "no_price": self.no_price,
            "filled_count": self.filled_count,
            "remaining_count": self.remaining_count,
            "fill_percentage": self.fill_percentage,
            "limit_price": self.limit_price,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self) -> str:
        price_str = f"@{self.limit_price:.2f}" if self.limit_price else "@market"
        return (
            f"Order(id='{self.order_id[:8]}...', "
            f"ticker='{self.ticker}', "
            f"{self.action} {self.count}x {self.side} "
            f"{price_str}, "
            f"status={self.status.value}, "
            f"filled={self.filled_count}/{self.count})"
        )


@dataclass
class Fill:
    """Order fill information."""

    fill_id: str
    order_id: str
    ticker: str
    action: str  # "buy" or "sell"
    side: str  # "yes" or "no"
    count: int
    yes_price: int  # in cents
    no_price: int  # in cents
    created_at: datetime
    trade_id: Optional[str] = None

    @property
    def execution_price(self) -> float:
        """Get execution price as decimal."""
        if self.side == "yes":
            return self.yes_price / 100.0
        else:
            return self.no_price / 100.0

    @property
    def total_cost(self) -> float:
        """Calculate total cost/proceeds."""
        return self.execution_price * self.count

    @classmethod
    def from_api_response(cls, data: dict) -> "Fill":
        """Create Fill instance from API response."""
        created_at = datetime.now()
        if "created_at" in data:
            try:
                created_at = datetime.fromisoformat(data["created_at"].replace("Z", "+00:00"))
            except (ValueError, AttributeError):
                pass

        return cls(
            fill_id=data["fill_id"],
            order_id=data["order_id"],
            ticker=data["ticker"],
            action=data["action"],
            side=data["side"],
            count=data["count"],
            yes_price=data["yes_price"],
            no_price=data["no_price"],
            created_at=created_at,
            trade_id=data.get("trade_id")
        )

    def __repr__(self) -> str:
        return (
            f"Fill(id='{self.fill_id[:8]}...', "
            f"ticker='{self.ticker}', "
            f"{self.action} {self.count}x {self.side} "
            f"@{self.execution_price:.2f})"
        )
