"""
Market data model.

Represents a Kalshi prediction market with all relevant attributes.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Market:
    """Kalshi prediction market."""

    ticker: str
    title: str
    event_ticker: str
    status: str  # open, closed, settled
    close_time: datetime
    expiration_time: datetime
    category: str

    # Pricing
    last_price: int  # in cents (0-100)
    yes_bid: int  # in cents
    yes_ask: int  # in cents
    no_bid: int  # in cents
    no_ask: int  # in cents

    # Volume metrics
    volume: int  # total contracts traded
    open_interest: int  # open positions
    liquidity: Optional[int] = None  # liquidity measure

    # Metadata
    market_type: str = "binary"
    subtitle: Optional[str] = None
    yes_sub_title: Optional[str] = None
    no_sub_title: Optional[str] = None

    @property
    def spread_cents(self) -> int:
        """Bid-ask spread in cents."""
        return self.yes_ask - self.yes_bid

    @property
    def spread(self) -> float:
        """Bid-ask spread as decimal (e.g., 0.02 for 2 cents)."""
        return self.spread_cents / 100.0

    @property
    def spread_pct(self) -> float:
        """Spread as percentage of ask price."""
        if self.yes_ask == 0:
            return 0.0
        return self.spread_cents / self.yes_ask

    @property
    def mid_price(self) -> float:
        """Mid-price as decimal (average of bid and ask)."""
        return (self.yes_bid + self.yes_ask) / 200.0

    @property
    def implied_probability(self) -> float:
        """Implied probability from mid-price (0-1)."""
        return self.mid_price

    @property
    def is_open(self) -> bool:
        """Check if market is open for trading."""
        return self.status == "open"

    @property
    def is_settled(self) -> bool:
        """Check if market is settled."""
        return self.status == "settled"

    def is_liquid(
        self,
        min_volume: int = 5000,
        max_spread_pct: float = 0.05,
        min_open_interest: int = 1000
    ) -> bool:
        """
        Check if market meets liquidity criteria.

        Args:
            min_volume: Minimum daily volume
            max_spread_pct: Maximum acceptable spread (as % of ask)
            min_open_interest: Minimum open interest

        Returns:
            True if market is liquid enough for trading
        """
        return (
            self.volume >= min_volume and
            self.spread_pct <= max_spread_pct and
            self.open_interest >= min_open_interest
        )

    def estimate_execution_price(self, action: str, side: str, is_market_order: bool = True) -> float:
        """
        Estimate execution price for an order.

        Args:
            action: "buy" or "sell"
            side: "yes" or "no"
            is_market_order: If True, assumes immediate execution (market order)

        Returns:
            Estimated execution price as decimal
        """
        if action == "buy":
            if side == "yes":
                # Buy yes = pay the ask
                return self.yes_ask / 100.0 if is_market_order else self.mid_price
            else:
                # Buy no = pay the no ask (100 - yes_bid)
                return (100 - self.yes_bid) / 100.0 if is_market_order else (1 - self.mid_price)
        else:  # sell
            if side == "yes":
                # Sell yes = hit the bid
                return self.yes_bid / 100.0 if is_market_order else self.mid_price
            else:
                # Sell no = hit the no bid (100 - yes_ask)
                return (100 - self.yes_ask) / 100.0 if is_market_order else (1 - self.mid_price)

    def estimate_slippage(self, action: str, side: str) -> float:
        """
        Estimate slippage for market order (difference from mid-price).

        Args:
            action: "buy" or "sell"
            side: "yes" or "no"

        Returns:
            Estimated slippage per contract as decimal
        """
        execution_price = self.estimate_execution_price(action, side, is_market_order=True)
        mid = self.mid_price if side == "yes" else (1 - self.mid_price)
        return abs(execution_price - mid)

    @classmethod
    def from_api_response(cls, data: dict) -> "Market":
        """
        Create Market instance from Kalshi API response.

        Args:
            data: Market data dict from API

        Returns:
            Market instance
        """
        return cls(
            ticker=data["ticker"],
            title=data["title"],
            event_ticker=data.get("event_ticker", ""),
            status=data["status"],
            close_time=datetime.fromisoformat(data["close_time"].replace("Z", "+00:00")),
            expiration_time=datetime.fromisoformat(data["expiration_time"].replace("Z", "+00:00")),
            category=data.get("category", "unknown"),
            last_price=data.get("last_price", 0),
            yes_bid=data.get("yes_bid", 0),
            yes_ask=data.get("yes_ask", 100),
            no_bid=data.get("no_bid", 0),
            no_ask=data.get("no_ask", 100),
            volume=data.get("volume", 0),
            open_interest=data.get("open_interest", 0),
            liquidity=data.get("liquidity"),
            market_type=data.get("market_type", "binary"),
            subtitle=data.get("subtitle"),
            yes_sub_title=data.get("yes_sub_title"),
            no_sub_title=data.get("no_sub_title")
        )

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "ticker": self.ticker,
            "title": self.title,
            "event_ticker": self.event_ticker,
            "status": self.status,
            "close_time": self.close_time.isoformat(),
            "expiration_time": self.expiration_time.isoformat(),
            "category": self.category,
            "last_price": self.last_price,
            "yes_bid": self.yes_bid,
            "yes_ask": self.yes_ask,
            "no_bid": self.no_bid,
            "no_ask": self.no_ask,
            "volume": self.volume,
            "open_interest": self.open_interest,
            "liquidity": self.liquidity,
            "spread": self.spread,
            "mid_price": self.mid_price,
            "implied_probability": self.implied_probability
        }

    def __repr__(self) -> str:
        return (
            f"Market(ticker='{self.ticker}', "
            f"status='{self.status}', "
            f"mid_price={self.mid_price:.2f}, "
            f"spread={self.spread:.3f}, "
            f"volume={self.volume})"
        )
