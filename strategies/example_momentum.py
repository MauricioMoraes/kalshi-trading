"""
Example momentum strategy for Kalshi markets.

Strategy logic:
- Identifies markets with recent price movement
- Enters position when momentum is strong
- Exits on reversal or profit target

This is a demonstration strategy - use for educational purposes only.
"""

import logging
from typing import Tuple, Optional
from datetime import datetime, timedelta

from kalshi_trading.trading.strategy_base import KalshiStrategy
from kalshi_trading.models.market import Market
from kalshi_trading.models.position import Position
from kalshi_trading.client.api_client import KalshiClient
from kalshi_trading.models.portfolio import Portfolio


logger = logging.getLogger(__name__)


class MomentumStrategy(KalshiStrategy):
    """
    Simple momentum strategy.

    Buys when price moving up quickly, sells when reversing.
    """

    def __init__(
        self,
        client: KalshiClient,
        portfolio: Portfolio,
        momentum_threshold: float = 0.05,  # 5% move to trigger
        profit_target_pct: float = 0.10,  # 10% profit target
        stop_loss_pct: float = 0.05  # 5% stop loss
    ):
        """
        Initialize momentum strategy.

        Args:
            client: Kalshi API client
            portfolio: Portfolio instance
            momentum_threshold: Minimum price change to trigger entry (e.g., 0.05 = 5%)
            profit_target_pct: Profit target percentage
            stop_loss_pct: Stop loss percentage
        """
        super().__init__(client, portfolio, name="MomentumStrategy")

        self.momentum_threshold = momentum_threshold
        self.profit_target_pct = profit_target_pct
        self.stop_loss_pct = stop_loss_pct

        # Track price history: {ticker: [(price, timestamp), ...]}
        self.price_history = {}
        self.lookback_minutes = 30

        logger.info(
            f"Initialized {self.name}: "
            f"momentum_threshold={momentum_threshold:.2%}, "
            f"profit_target={profit_target_pct:.2%}, "
            f"stop_loss={stop_loss_pct:.2%}"
        )

    async def should_enter(self, market: Market) -> Tuple[bool, Optional[str], float]:
        """
        Check if should enter position based on momentum.

        Logic:
        - Calculate price change over lookback period
        - If price moved up > threshold, buy yes
        - If price moved down > threshold, buy no
        - Only trade liquid markets
        """
        # Check liquidity first
        if not market.is_liquid(
            min_volume=self.get_liquidity_threshold(),
            max_spread_pct=0.05
        ):
            return False, None, 0.0

        # Update price history
        self._update_price_history(market)

        # Calculate momentum
        momentum = self._calculate_momentum(market.ticker)

        if momentum is None:
            return False, None, 0.0

        # Check if momentum exceeds threshold
        if momentum > self.momentum_threshold:
            # Strong upward momentum - buy yes
            signal_strength = min(abs(momentum) / 0.10, 1.0)  # Cap at 10% momentum = full signal
            return True, "yes", signal_strength

        elif momentum < -self.momentum_threshold:
            # Strong downward momentum - buy no
            signal_strength = min(abs(momentum) / 0.10, 1.0)
            return True, "no", signal_strength

        return False, None, 0.0

    async def should_exit(self, position: Position, market: Market) -> bool:
        """
        Check if should exit position.

        Exit conditions:
        - Profit target reached
        - Stop loss hit
        - Momentum reversed
        """
        # Check profit target
        if position.should_take_profit(self.profit_target_pct):
            logger.info(f"Profit target reached for {position.ticker}: {position.pnl_percentage:.2f}%")
            return True

        # Check stop loss
        if position.should_stop_loss(self.stop_loss_pct):
            logger.warning(f"Stop loss hit for {position.ticker}: {position.pnl_percentage:.2f}%")
            return True

        # Check momentum reversal
        momentum = self._calculate_momentum(market.ticker)

        if momentum is not None:
            # If long (yes) and momentum turns negative, exit
            if position.side == "yes" and momentum < 0:
                logger.info(f"Momentum reversed for {position.ticker}: {momentum:.2%}")
                return True

            # If short (no) and momentum turns positive, exit
            if position.side == "no" and momentum > 0:
                logger.info(f"Momentum reversed for {position.ticker}: {momentum:.2%}")
                return True

        return False

    async def on_market_data(self, market: Market):
        """
        Process new market data.

        Updates price history and checks for signals.
        """
        # Update price history
        self._update_price_history(market)

        # Check if already have position
        if self.portfolio.has_position(market.ticker):
            # Check exit signal
            position = self.portfolio.get_position(market.ticker)
            if position and await self.should_exit(position, market):
                logger.info(f"Exit signal for {market.ticker}")
                # Note: Actual execution would be handled by trading engine
        else:
            # Check entry signal
            should_enter, side, signal_strength = await self.should_enter(market)

            if should_enter:
                logger.info(
                    f"Entry signal for {market.ticker}: "
                    f"side={side}, strength={signal_strength:.2f}"
                )
                # Note: Actual execution would be handled by trading engine

    def _update_price_history(self, market: Market):
        """Update price history for a market."""
        ticker = market.ticker
        current_price = market.mid_price
        timestamp = datetime.now()

        if ticker not in self.price_history:
            self.price_history[ticker] = []

        # Add current price
        self.price_history[ticker].append((current_price, timestamp))

        # Remove old data (beyond lookback period)
        cutoff_time = timestamp - timedelta(minutes=self.lookback_minutes)
        self.price_history[ticker] = [
            (price, ts) for price, ts in self.price_history[ticker]
            if ts > cutoff_time
        ]

    def _calculate_momentum(self, ticker: str) -> Optional[float]:
        """
        Calculate price momentum.

        Returns:
            Momentum as percentage change, or None if insufficient data
        """
        if ticker not in self.price_history or len(self.price_history[ticker]) < 2:
            return None

        history = self.price_history[ticker]
        oldest_price, _ = history[0]
        newest_price, _ = history[-1]

        if oldest_price == 0:
            return None

        momentum = (newest_price - oldest_price) / oldest_price
        return momentum

    def get_liquidity_threshold(self) -> int:
        """Get minimum liquidity threshold for trading."""
        return 5000  # Minimum 5000 volume

    def __repr__(self) -> str:
        return f"{self.name}(positions={self.portfolio.num_positions}, markets_tracked={len(self.price_history)})"
