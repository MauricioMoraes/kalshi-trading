"""
Order execution engine with slippage tracking.

Handles order placement and tracks execution quality.
"""

import asyncio
import logging
from typing import Optional, Dict
from dataclasses import dataclass
from datetime import datetime

from kalshi_trading.client.api_client import KalshiClient
from kalshi_trading.models.market import Market
from kalshi_trading.models.order import Order, Fill


logger = logging.getLogger(__name__)


@dataclass
class ExecutionResult:
    """Result of order execution."""

    order_id: str
    ticker: str
    action: str
    side: str
    quantity: int
    expected_price: float
    actual_price: float
    slippage: float
    total_cost: float
    fill_id: Optional[str] = None
    timestamp: datetime = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()

    @property
    def slippage_pct(self) -> float:
        """Slippage as percentage of expected price."""
        if self.expected_price == 0:
            return 0.0
        return (self.slippage / self.expected_price) * 100


class ExecutionEngine:
    """
    Handles order execution with cost tracking.

    Features:
    - Market and limit orders
    - Slippage tracking
    - Fill monitoring
    - Execution analytics
    """

    def __init__(self, client: KalshiClient):
        """
        Initialize execution engine.

        Args:
            client: Kalshi API client
        """
        self.client = client
        self.executions: list[ExecutionResult] = []

        logger.info("Initialized execution engine")

    async def execute_market_order(
        self,
        ticker: str,
        action: str,
        side: str,
        quantity: int,
        market: Optional[Market] = None
    ) -> ExecutionResult:
        """
        Execute market order with slippage tracking.

        Args:
            ticker: Market ticker
            action: "buy" or "sell"
            side: "yes" or "no"
            quantity: Number of contracts
            market: Optional pre-fetched market data

        Returns:
            ExecutionResult with details
        """
        # Get current market data if not provided
        if market is None:
            market_data = await self.client.get_market(ticker)
            market = Market.from_api_response(market_data)

        # Calculate expected price (mid-price)
        expected_price = market.mid_price if side == "yes" else (1 - market.mid_price)

        # Submit market order
        logger.info(f"Executing market order: {action} {quantity}x {ticker} {side}")

        order_response = await self.client.create_order(
            ticker=ticker,
            action=action,
            side=side,
            count=quantity,
            order_type="market"
        )

        order = Order.from_api_response(order_response["order"])

        # Wait for fill
        fill = await self._wait_for_fill(order.order_id, timeout=30)

        if fill is None:
            logger.warning(f"Order {order.order_id} did not fill within timeout")
            # Return with expected price as actual
            actual_price = market.estimate_execution_price(action, side, is_market_order=True)
        else:
            actual_price = fill.execution_price

        # Calculate slippage
        slippage = actual_price - expected_price if action == "buy" else expected_price - actual_price
        total_cost = actual_price * quantity

        result = ExecutionResult(
            order_id=order.order_id,
            ticker=ticker,
            action=action,
            side=side,
            quantity=quantity,
            expected_price=expected_price,
            actual_price=actual_price,
            slippage=slippage,
            total_cost=total_cost,
            fill_id=fill.fill_id if fill else None
        )

        self.executions.append(result)

        logger.info(
            f"Executed: {action} {quantity}x {ticker} {side} "
            f"@ ${actual_price:.3f} (slippage: ${slippage:.4f})"
        )

        return result

    async def execute_limit_order(
        self,
        ticker: str,
        action: str,
        side: str,
        quantity: int,
        limit_price: float,
        market: Optional[Market] = None,
        timeout: Optional[int] = None
    ) -> Optional[ExecutionResult]:
        """
        Execute limit order.

        Args:
            ticker: Market ticker
            action: "buy" or "sell"
            side: "yes" or "no"
            quantity: Number of contracts
            limit_price: Limit price as decimal (e.g., 0.65)
            market: Optional pre-fetched market data
            timeout: Optional timeout in seconds (None = no timeout)

        Returns:
            ExecutionResult if filled, None if not filled
        """
        # Get current market data if not provided
        if market is None:
            market_data = await self.client.get_market(ticker)
            market = Market.from_api_response(market_data)

        expected_price = limit_price

        # Convert to cents for API
        yes_price = int(limit_price * 100) if side == "yes" else None
        no_price = int((1 - limit_price) * 100) if side == "no" else None

        logger.info(f"Placing limit order: {action} {quantity}x {ticker} {side} @ ${limit_price:.3f}")

        # Submit limit order
        order_response = await self.client.create_order(
            ticker=ticker,
            action=action,
            side=side,
            count=quantity,
            order_type="limit",
            yes_price=yes_price,
            no_price=no_price
        )

        order = Order.from_api_response(order_response["order"])

        # Wait for fill (if timeout specified)
        if timeout is not None:
            fill = await self._wait_for_fill(order.order_id, timeout=timeout)

            if fill is None:
                logger.info(f"Limit order {order.order_id} not filled, cancelling")
                await self.client.cancel_order(order.order_id)
                return None

            actual_price = fill.execution_price
            slippage = actual_price - expected_price if action == "buy" else expected_price - actual_price
            total_cost = actual_price * quantity

            result = ExecutionResult(
                order_id=order.order_id,
                ticker=ticker,
                action=action,
                side=side,
                quantity=quantity,
                expected_price=expected_price,
                actual_price=actual_price,
                slippage=slippage,
                total_cost=total_cost,
                fill_id=fill.fill_id
            )

            self.executions.append(result)

            logger.info(f"Limit order filled: @ ${actual_price:.3f}")

            return result
        else:
            # No timeout - return immediately
            logger.info(f"Limit order placed: {order.order_id}")
            return None

    async def _wait_for_fill(self, order_id: str, timeout: int = 30) -> Optional[Fill]:
        """
        Wait for order to fill.

        Args:
            order_id: Order ID to monitor
            timeout: Timeout in seconds

        Returns:
            Fill object if filled, None if timeout
        """
        start_time = asyncio.get_event_loop().time()

        while True:
            # Check elapsed time
            elapsed = asyncio.get_event_loop().time() - start_time
            if elapsed > timeout:
                return None

            # Get order status
            orders_response = await self.client.get_orders()
            orders = [Order.from_api_response(o) for o in orders_response.get("orders", [])]

            # Find our order
            order = next((o for o in orders if o.order_id == order_id), None)

            if order and order.is_filled:
                # Get fill details
                fills_response = await self.client.get_fills()
                fills = [Fill.from_api_response(f) for f in fills_response.get("fills", [])]

                # Find fill for this order
                fill = next((f for f in fills if f.order_id == order_id), None)
                return fill

            # Wait before checking again
            await asyncio.sleep(1)

    def get_average_slippage(self, ticker: Optional[str] = None) -> float:
        """
        Get average slippage across executions.

        Args:
            ticker: Optional ticker filter

        Returns:
            Average slippage per contract
        """
        relevant_executions = [
            e for e in self.executions
            if ticker is None or e.ticker == ticker
        ]

        if not relevant_executions:
            return 0.0

        total_slippage = sum(abs(e.slippage) for e in relevant_executions)
        return total_slippage / len(relevant_executions)

    def get_execution_stats(self) -> Dict:
        """
        Get execution statistics.

        Returns:
            Dict of execution metrics
        """
        if not self.executions:
            return {
                "total_executions": 0,
                "avg_slippage": 0.0,
                "total_slippage": 0.0,
                "avg_slippage_pct": 0.0
            }

        total_slippage = sum(abs(e.slippage) * e.quantity for e in self.executions)
        avg_slippage = sum(abs(e.slippage) for e in self.executions) / len(self.executions)
        avg_slippage_pct = sum(e.slippage_pct for e in self.executions) / len(self.executions)

        return {
            "total_executions": len(self.executions),
            "avg_slippage": avg_slippage,
            "total_slippage": total_slippage,
            "avg_slippage_pct": avg_slippage_pct,
            "total_volume": sum(e.total_cost for e in self.executions)
        }

    def __repr__(self) -> str:
        return f"ExecutionEngine(executions={len(self.executions)})"
