"""
Position management.

Handles opening, closing, and tracking positions.
"""

import logging
from typing import Optional, List, Dict
from datetime import datetime
import uuid

from kalshi_trading.models.position import Position
from kalshi_trading.models.portfolio import Portfolio
from kalshi_trading.models.market import Market
from kalshi_trading.trading.execution import ExecutionResult


logger = logging.getLogger(__name__)


class PositionManager:
    """
    Manages trading positions within a portfolio.

    Handles:
    - Opening positions from execution results
    - Closing positions
    - Position updates from market data
    - Position monitoring
    """

    def __init__(self, portfolio: Portfolio):
        """
        Initialize position manager.

        Args:
            portfolio: Portfolio instance to manage
        """
        self.portfolio = portfolio
        logger.info("Initialized position manager")

    def open_position(
        self,
        execution: ExecutionResult,
        market: Market,
        entry_slippage: float = 0.0
    ) -> Position:
        """
        Open a new position from execution result.

        Args:
            execution: Execution result
            market: Market data
            entry_slippage: Slippage on entry

        Returns:
            Created Position
        """
        position_id = f"{execution.ticker}_{execution.side}_{uuid.uuid4().hex[:8]}"

        position = Position(
            position_id=position_id,
            ticker=execution.ticker,
            side=execution.side,
            quantity=execution.quantity,
            entry_price=execution.actual_price,
            entry_cost=execution.total_cost,
            entry_time=execution.timestamp,
            current_price=execution.actual_price,
            market=market,
            entry_slippage=entry_slippage
        )

        self.portfolio.add_position(position)

        logger.info(
            f"Opened position: {position.ticker} "
            f"{position.quantity}x {position.side} @ ${position.entry_price:.3f}"
        )

        return position

    def close_position(
        self,
        position_id: str,
        execution: ExecutionResult,
        exit_slippage: float = 0.0
    ):
        """
        Close a position.

        Args:
            position_id: Position ID to close
            execution: Execution result for exit
            exit_slippage: Slippage on exit
        """
        self.portfolio.close_position(
            position_id=position_id,
            exit_price=execution.actual_price,
            exit_slippage=exit_slippage
        )

        position = self.portfolio.positions[position_id]

        logger.info(
            f"Closed position: {position.ticker} "
            f"{position.quantity}x {position.side} "
            f"@ ${position.exit_price:.3f}, "
            f"P&L: ${position.realized_pnl:+.2f}"
        )

    def update_positions(self, markets: Dict[str, Market]):
        """
        Update all open positions with current market data.

        Args:
            markets: Dict mapping ticker to Market
        """
        self.portfolio.update_positions_from_markets(markets)

        logger.debug(f"Updated {self.portfolio.num_positions} positions")

    def get_position_by_ticker(self, ticker: str, side: Optional[str] = None) -> Optional[Position]:
        """
        Get position for a ticker.

        Args:
            ticker: Market ticker
            side: Optional side filter

        Returns:
            Position if found, None otherwise
        """
        return self.portfolio.get_position(ticker, side)

    def has_position(self, ticker: str, side: Optional[str] = None) -> bool:
        """
        Check if has position in market.

        Args:
            ticker: Market ticker
            side: Optional side filter

        Returns:
            True if position exists
        """
        return self.portfolio.has_position(ticker, side)

    def get_open_positions(self) -> List[Position]:
        """
        Get all open positions.

        Returns:
            List of open positions
        """
        return [
            p for p in self.portfolio.positions.values()
            if not p.is_closed
        ]

    def get_positions_needing_exit(
        self,
        take_profit_pct: float = 0.20,
        stop_loss_pct: float = 0.10
    ) -> List[Position]:
        """
        Get positions that meet exit criteria.

        Args:
            take_profit_pct: Take profit threshold (e.g., 0.20 = 20%)
            stop_loss_pct: Stop loss threshold (e.g., 0.10 = 10%)

        Returns:
            List of positions to exit
        """
        positions_to_exit = []

        for position in self.get_open_positions():
            if position.should_take_profit(take_profit_pct):
                logger.info(
                    f"Position {position.ticker} hit take profit: "
                    f"{position.pnl_percentage:.2f}%"
                )
                positions_to_exit.append(position)
            elif position.should_stop_loss(stop_loss_pct):
                logger.warning(
                    f"Position {position.ticker} hit stop loss: "
                    f"{position.pnl_percentage:.2f}%"
                )
                positions_to_exit.append(position)

        return positions_to_exit

    def get_portfolio_summary(self) -> Dict:
        """
        Get portfolio summary.

        Returns:
            Dict with portfolio metrics
        """
        return {
            "total_value": self.portfolio.total_value,
            "cash_balance": self.portfolio.cash_balance,
            "num_positions": self.portfolio.num_positions,
            "exposure": self.portfolio.exposure,
            "total_pnl": self.portfolio.total_pnl,
            "unrealized_pnl": self.portfolio.unrealized_pnl,
            "realized_pnl": self.portfolio.realized_pnl
        }

    def __repr__(self) -> str:
        return (
            f"PositionManager("
            f"positions={self.portfolio.num_positions}, "
            f"value=${self.portfolio.total_value:,.2f}"
            f")"
        )
