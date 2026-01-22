"""
Abstract base class for trading strategies.

Provides framework for building reusable Kalshi trading strategies.
"""

from abc import ABC, abstractmethod
from typing import Tuple, Optional, Dict
import logging

from kalshi_trading.client.api_client import KalshiClient
from kalshi_trading.models.market import Market
from kalshi_trading.models.position import Position
from kalshi_trading.models.portfolio import Portfolio


logger = logging.getLogger(__name__)


class KalshiStrategy(ABC):
    """
    Abstract base class for all Kalshi trading strategies.

    Subclasses must implement:
    - should_enter: Determine if should enter a position
    - should_exit: Determine if should exit a position
    - on_market_data: Handle incoming market data
    """

    def __init__(
        self,
        client: KalshiClient,
        portfolio: Portfolio,
        name: str = "Strategy"
    ):
        """
        Initialize strategy.

        Args:
            client: Kalshi API client
            portfolio: Portfolio instance
            name: Strategy name
        """
        self.client = client
        self.portfolio = portfolio
        self.name = name

        # Strategy state
        self.is_running = False
        self.markets_cache: Dict[str, Market] = {}

        logger.info(f"Initialized strategy: {self.name}")

    @abstractmethod
    async def should_enter(self, market: Market) -> Tuple[bool, Optional[str], float]:
        """
        Determine if should enter a position in this market.

        Args:
            market: Market to evaluate

        Returns:
            Tuple of (should_enter, side, signal_strength)
            - should_enter: True if strategy wants to enter
            - side: "yes" or "no" (None if should_enter=False)
            - signal_strength: Strength of signal (0-1), used for position sizing
        """
        pass

    @abstractmethod
    async def should_exit(self, position: Position, market: Market) -> bool:
        """
        Determine if should exit a position.

        Args:
            position: Position to evaluate
            market: Current market data

        Returns:
            True if should exit position
        """
        pass

    @abstractmethod
    async def on_market_data(self, market: Market):
        """
        Called when new market data arrives.

        Strategy should:
        1. Update internal state
        2. Check entry signals
        3. Check exit signals for existing positions

        Args:
            market: Updated market data
        """
        pass

    def calculate_position_size(
        self,
        signal_strength: float,
        market: Market,
        method: str = "fixed_fraction"
    ) -> int:
        """
        Calculate position size based on signal and method.

        Args:
            signal_strength: Signal strength (0-1)
            market: Market to trade
            method: Sizing method ("fixed_fraction", "kelly", "fixed_amount")

        Returns:
            Number of contracts to trade
        """
        if method == "fixed_fraction":
            # Risk fixed percentage of portfolio
            risk_pct = 0.02  # 2% per trade
            max_risk = self.portfolio.total_value * risk_pct
            # Adjust by signal strength
            actual_risk = max_risk * signal_strength
            # Calculate contracts
            price = market.mid_price
            if price == 0:
                return 0
            contracts = int(actual_risk / price)
            return contracts

        elif method == "kelly":
            # Simplified Kelly criterion
            edge = signal_strength  # Assuming signal_strength represents edge
            win_prob = 0.5 + edge  # Adjust probability by edge

            # Kelly fraction = (p * b - q) / b
            # Where p = win_prob, q = 1-win_prob, b = odds
            if market.mid_price == 0 or market.mid_price == 1:
                return 0

            b = (1 - market.mid_price) / market.mid_price  # Odds
            kelly_pct = (win_prob * b - (1 - win_prob)) / b

            # Use fractional Kelly (half Kelly) for safety
            kelly_pct = max(0, kelly_pct * 0.5)

            # Calculate contracts
            position_value = self.portfolio.total_value * kelly_pct
            contracts = int(position_value / market.mid_price)
            return contracts

        elif method == "fixed_amount":
            # Fixed dollar amount per trade
            fixed_amount = 100  # $100 per trade
            contracts = int(fixed_amount / market.mid_price)
            return contracts

        else:
            raise ValueError(f"Unknown sizing method: {method}")

    def check_risk_limits(
        self,
        market: Market,
        side: str,
        quantity: int
    ) -> Tuple[bool, str]:
        """
        Check if trade violates risk limits.

        Args:
            market: Market to trade
            side: "yes" or "no"
            quantity: Number of contracts

        Returns:
            (passes, reason) - passes=True if OK, reason explains failure
        """
        # Calculate trade cost
        price = market.estimate_execution_price("buy", side, is_market_order=True)
        trade_cost = price * quantity

        # Check if sufficient cash
        if trade_cost > self.portfolio.cash_balance:
            return False, f"Insufficient cash: need ${trade_cost:.2f}, have ${self.portfolio.cash_balance:.2f}"

        # Check max position size (10% of portfolio)
        max_position_size = self.portfolio.total_value * 0.10
        if trade_cost > max_position_size:
            return False, f"Trade exceeds max position size: ${trade_cost:.2f} > ${max_position_size:.2f}"

        # Check max market exposure (30% of portfolio)
        current_market_exposure = self.portfolio.get_market_exposure(market.ticker)
        total_market_exposure = current_market_exposure + trade_cost
        max_market_exposure = self.portfolio.total_value * 0.30
        if total_market_exposure > max_market_exposure:
            return False, f"Market exposure limit: ${total_market_exposure:.2f} > ${max_market_exposure:.2f}"

        # Check max total exposure (80% of portfolio)
        total_exposure = self.portfolio.exposure + trade_cost
        max_total_exposure = self.portfolio.total_value * 0.80
        if total_exposure > max_total_exposure:
            return False, f"Total exposure limit: ${total_exposure:.2f} > ${max_total_exposure:.2f}"

        return True, "OK"

    async def start(self):
        """Start the strategy."""
        self.is_running = True
        logger.info(f"Started strategy: {self.name}")

    async def stop(self):
        """Stop the strategy."""
        self.is_running = False
        logger.info(f"Stopped strategy: {self.name}")

    def __repr__(self) -> str:
        status = "running" if self.is_running else "stopped"
        return f"{self.name} (status={status}, positions={self.portfolio.num_positions})"
