"""
Portfolio data model.

Tracks overall account state, positions, and performance metrics.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional
from collections import defaultdict

from kalshi_trading.models.position import Position


@dataclass
class Portfolio:
    """
    Portfolio tracking all positions and account state.

    Maintains cash balance, positions, and calculates aggregate metrics.
    """

    initial_capital: float
    cash_balance: float = field(default=None)

    # Positions: {ticker: Position}
    positions: Dict[str, Position] = field(default_factory=dict)

    # Realized P&L from closed positions
    realized_pnl: float = 0.0

    # Total costs incurred
    total_fees: float = 0.0
    total_slippage: float = 0.0
    total_withdrawals: float = 0.0

    # Tracking
    created_at: datetime = field(default_factory=datetime.now)
    last_updated: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        """Initialize cash balance if not set."""
        if self.cash_balance is None:
            self.cash_balance = self.initial_capital

    @property
    def positions_value(self) -> float:
        """Total value of open positions (entry cost)."""
        return sum(p.entry_cost for p in self.positions.values() if not p.is_closed)

    @property
    def unrealized_pnl(self) -> float:
        """Total unrealized P&L from open positions."""
        return sum(p.unrealized_pnl for p in self.positions.values() if not p.is_closed)

    @property
    def total_value(self) -> float:
        """Total portfolio value (cash + positions value + unrealized P&L)."""
        return self.cash_balance + self.positions_value + self.unrealized_pnl

    @property
    def total_pnl(self) -> float:
        """Total P&L (realized + unrealized)."""
        return self.realized_pnl + self.unrealized_pnl

    @property
    def total_return(self) -> float:
        """Total return as percentage."""
        if self.initial_capital == 0:
            return 0.0
        return (self.total_pnl / self.initial_capital) * 100

    @property
    def exposure(self) -> float:
        """Total capital deployed in positions."""
        return self.positions_value

    @property
    def exposure_pct(self) -> float:
        """Exposure as percentage of total value."""
        if self.total_value == 0:
            return 0.0
        return (self.exposure / self.total_value) * 100

    @property
    def cash_pct(self) -> float:
        """Cash as percentage of total value."""
        if self.total_value == 0:
            return 0.0
        return (self.cash_balance / self.total_value) * 100

    @property
    def num_positions(self) -> int:
        """Number of open positions."""
        return len([p for p in self.positions.values() if not p.is_closed])

    @property
    def net_exposure(self) -> float:
        """
        Net directional exposure.

        Positive = net long (more yes positions)
        Negative = net short (more no positions)
        """
        yes_exposure = sum(
            p.entry_cost for p in self.positions.values()
            if not p.is_closed and p.side == "yes"
        )
        no_exposure = sum(
            p.entry_cost for p in self.positions.values()
            if not p.is_closed and p.side == "no"
        )
        return yes_exposure - no_exposure

    def add_position(self, position: Position):
        """
        Add a position to the portfolio.

        Args:
            position: Position to add
        """
        self.positions[position.position_id] = position
        self.cash_balance -= position.entry_cost
        self.last_updated = datetime.now()

    def close_position(self, position_id: str, exit_price: float, exit_slippage: float = 0.0):
        """
        Close a position.

        Args:
            position_id: ID of position to close
            exit_price: Exit price per contract
            exit_slippage: Slippage incurred on exit
        """
        if position_id not in self.positions:
            raise ValueError(f"Position {position_id} not found")

        position = self.positions[position_id]

        # Close the position
        position.close(exit_price=exit_price, exit_slippage=exit_slippage)

        # Update portfolio
        self.cash_balance += position.exit_proceeds
        self.realized_pnl += position.realized_pnl
        self.total_slippage += position.entry_slippage + position.exit_slippage
        self.total_fees += position.fees

        self.last_updated = datetime.now()

    def get_position(self, ticker: str, side: str) -> Optional[Position]:
        """
        Get position by ticker and side.

        Args:
            ticker: Market ticker
            side: "yes" or "no"

        Returns:
            Position if exists, None otherwise
        """
        position_id = f"{ticker}_{side}"
        return self.positions.get(position_id)

    def has_position(self, ticker: str, side: Optional[str] = None) -> bool:
        """
        Check if portfolio has a position in a market.

        Args:
            ticker: Market ticker
            side: Optional side filter ("yes" or "no")

        Returns:
            True if position exists
        """
        for position_id, position in self.positions.items():
            if position.ticker == ticker and not position.is_closed:
                if side is None or position.side == side:
                    return True
        return False

    def get_market_exposure(self, ticker: str) -> float:
        """
        Get total exposure in a specific market.

        Args:
            ticker: Market ticker

        Returns:
            Total exposure (sum of yes and no positions)
        """
        exposure = 0.0
        for position in self.positions.values():
            if position.ticker == ticker and not position.is_closed:
                exposure += position.entry_cost
        return exposure

    def get_category_exposure(self, category: str) -> float:
        """
        Get total exposure in a category.

        Args:
            category: Market category

        Returns:
            Total exposure in category
        """
        exposure = 0.0
        for position in self.positions.values():
            if not position.is_closed and position.market:
                if position.market.category == category:
                    exposure += position.entry_cost
        return exposure

    def get_exposure_by_category(self) -> Dict[str, float]:
        """
        Get exposure breakdown by category.

        Returns:
            Dict mapping category to exposure
        """
        exposure_by_category = defaultdict(float)

        for position in self.positions.values():
            if not position.is_closed and position.market:
                category = position.market.category
                exposure_by_category[category] += position.entry_cost

        return dict(exposure_by_category)

    def update_positions_from_markets(self, markets: Dict[str, "Market"]):
        """
        Update all positions with current market data.

        Args:
            markets: Dict mapping ticker to Market
        """
        for position in self.positions.values():
            if not position.is_closed and position.ticker in markets:
                position.update_from_market(markets[position.ticker])

        self.last_updated = datetime.now()

    def record_fee(self, amount: float):
        """Record a fee payment."""
        self.total_fees += amount
        self.cash_balance -= amount

    def record_withdrawal(self, amount: float):
        """Record a withdrawal."""
        if amount > self.cash_balance:
            raise ValueError(f"Insufficient cash: {self.cash_balance} < {amount}")

        self.cash_balance -= amount
        self.total_withdrawals += amount
        self.last_updated = datetime.now()

    def record_deposit(self, amount: float):
        """Record a deposit."""
        self.cash_balance += amount
        self.last_updated = datetime.now()

    def get_performance_metrics(self) -> Dict:
        """
        Calculate comprehensive performance metrics.

        Returns:
            Dict of performance metrics
        """
        closed_positions = [p for p in self.positions.values() if p.is_closed]
        winning_positions = [p for p in closed_positions if p.realized_pnl > 0]
        losing_positions = [p for p in closed_positions if p.realized_pnl < 0]

        total_wins = sum(p.realized_pnl for p in winning_positions)
        total_losses = abs(sum(p.realized_pnl for p in losing_positions))

        return {
            # Portfolio metrics
            "total_value": self.total_value,
            "cash_balance": self.cash_balance,
            "positions_value": self.positions_value,
            "exposure_pct": self.exposure_pct,

            # P&L metrics
            "total_pnl": self.total_pnl,
            "realized_pnl": self.realized_pnl,
            "unrealized_pnl": self.unrealized_pnl,
            "total_return_pct": self.total_return,

            # Trading metrics
            "num_positions": self.num_positions,
            "total_trades": len(closed_positions),
            "winning_trades": len(winning_positions),
            "losing_trades": len(losing_positions),
            "win_rate": len(winning_positions) / len(closed_positions) if closed_positions else 0,

            # Win/Loss metrics
            "total_wins": total_wins,
            "total_losses": total_losses,
            "avg_win": total_wins / len(winning_positions) if winning_positions else 0,
            "avg_loss": total_losses / len(losing_positions) if losing_positions else 0,
            "profit_factor": total_wins / total_losses if total_losses > 0 else 0,

            # Cost metrics
            "total_fees": self.total_fees,
            "total_slippage": self.total_slippage,
            "total_costs": self.total_fees + self.total_slippage,
            "costs_pct_of_volume": (self.total_fees + self.total_slippage) / (
                sum(p.entry_cost for p in closed_positions) or 1
            ) * 100,

            # Exposure metrics
            "net_exposure": self.net_exposure,
            "exposure_by_category": self.get_exposure_by_category(),
        }

    def to_dict(self) -> Dict:
        """Convert portfolio to dictionary."""
        return {
            "initial_capital": self.initial_capital,
            "cash_balance": self.cash_balance,
            "total_value": self.total_value,
            "total_pnl": self.total_pnl,
            "total_return_pct": self.total_return,
            "num_positions": self.num_positions,
            "exposure": self.exposure,
            "exposure_pct": self.exposure_pct,
            "realized_pnl": self.realized_pnl,
            "unrealized_pnl": self.unrealized_pnl,
            "total_fees": self.total_fees,
            "total_slippage": self.total_slippage,
            "created_at": self.created_at.isoformat(),
            "last_updated": self.last_updated.isoformat()
        }

    def __repr__(self) -> str:
        return (
            f"Portfolio("
            f"value=${self.total_value:,.2f}, "
            f"cash=${self.cash_balance:,.2f}, "
            f"positions={self.num_positions}, "
            f"pnl=${self.total_pnl:+,.2f} ({self.total_return:+.2f}%)"
            f")"
        )
