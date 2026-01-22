"""
Enhanced Kalshi API client.

Wraps the official kalshi-python-async SDK with additional features:
- Automatic retry with exponential backoff
- Rate limiting
- Request/response logging
- Error handling
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

try:
    from kalshi_python_async import KalshiClient as KalshiSDK
except ImportError:
    # For development/testing without SDK installed
    KalshiSDK = None

from kalshi_trading.client.rate_limiter import RateLimiter


logger = logging.getLogger(__name__)


class RetryableError(Exception):
    """Exception for errors that should trigger a retry."""
    pass


class KalshiClient:
    """
    Enhanced Kalshi API client with retry logic and rate limiting.

    Wraps the official kalshi-python-async SDK with production-ready features.
    """

    def __init__(
        self,
        api_key: str,
        host: str = "https://api.elections.kalshi.com",
        max_retries: int = 3,
        requests_per_second: float = 10.0,
        timeout: int = 30
    ):
        """
        Initialize Kalshi client.

        Args:
            api_key: Kalshi API key
            host: API host URL (production or demo)
            max_retries: Maximum number of retries for failed requests
            requests_per_second: Rate limit (requests per second)
            timeout: Request timeout in seconds
        """
        if KalshiSDK is None:
            raise ImportError(
                "kalshi-python-async not installed. "
                "Install with: pip install kalshi-python-async"
            )

        self.api_key = api_key
        self.host = host
        self.max_retries = max_retries
        self.timeout = timeout

        # Initialize rate limiter
        self.rate_limiter = RateLimiter(requests_per_second=requests_per_second)

        # Initialize official SDK
        self.api = KalshiSDK(api_key=api_key, host=host)

        logger.info(f"Initialized Kalshi client for {host}")

    async def _execute_with_retry(self, func, *args, **kwargs) -> Any:
        """
        Execute API call with retry logic and rate limiting.

        Args:
            func: Async function to execute
            *args, **kwargs: Arguments to pass to function

        Returns:
            Function result

        Raises:
            Exception after max retries exceeded
        """
        # Apply rate limiting
        await self.rate_limiter.acquire()

        for attempt in range(self.max_retries):
            try:
                result = await func(*args, **kwargs)
                logger.debug(f"API call successful: {func.__name__}")
                return result

            except Exception as e:
                error_msg = str(e)

                # Determine if error is retryable
                is_retryable = self._is_retryable_error(e, error_msg)

                if not is_retryable or attempt == self.max_retries - 1:
                    logger.error(
                        f"API call failed: {func.__name__}, "
                        f"error: {error_msg}, attempt: {attempt + 1}"
                    )
                    raise

                # Exponential backoff
                wait_time = 2 ** attempt
                logger.warning(
                    f"API call failed: {func.__name__}, "
                    f"error: {error_msg}, "
                    f"retrying in {wait_time}s (attempt {attempt + 1}/{self.max_retries})"
                )
                await asyncio.sleep(wait_time)

    def _is_retryable_error(self, exception: Exception, error_msg: str) -> bool:
        """
        Determine if an error should trigger a retry.

        Args:
            exception: The exception that occurred
            error_msg: Error message string

        Returns:
            True if error is retryable, False otherwise
        """
        # Network errors - always retry
        if "connection" in error_msg.lower() or "timeout" in error_msg.lower():
            return True

        # Rate limit - retry after backoff
        if "429" in error_msg or "rate limit" in error_msg.lower():
            return True

        # Server errors - retry
        if "500" in error_msg or "502" in error_msg or "503" in error_msg:
            return True

        # Service unavailable - retry
        if "unavailable" in error_msg.lower():
            return True

        # Client errors (4xx except 429) - don't retry
        if any(code in error_msg for code in ["400", "401", "403", "404"]):
            return False

        # Default: retry for unknown errors
        return True

    # ========== Market Data Methods ==========

    async def get_markets(
        self,
        limit: int = 100,
        cursor: Optional[str] = None,
        status: Optional[str] = None,
        event_ticker: Optional[str] = None,
        series_ticker: Optional[str] = None
    ) -> Dict:
        """
        Get list of markets.

        Args:
            limit: Number of results (max: 200)
            cursor: Pagination cursor
            status: Filter by status (open, closed, settled)
            event_ticker: Filter by event ticker
            series_ticker: Filter by series ticker

        Returns:
            Dict with 'markets' list and optional 'cursor'
        """
        params = {"limit": limit}
        if cursor:
            params["cursor"] = cursor
        if status:
            params["status"] = status
        if event_ticker:
            params["event_ticker"] = event_ticker
        if series_ticker:
            params["series_ticker"] = series_ticker

        return await self._execute_with_retry(self.api.get_markets, **params)

    async def get_market(self, ticker: str) -> Dict:
        """
        Get details for a specific market.

        Args:
            ticker: Market ticker symbol

        Returns:
            Market details dict
        """
        return await self._execute_with_retry(self.api.get_market, ticker=ticker)

    async def get_orderbook(self, ticker: str, depth: int = 5) -> Dict:
        """
        Get market orderbook.

        Args:
            ticker: Market ticker symbol
            depth: Depth of orderbook (default: 5)

        Returns:
            Orderbook with yes/no sides
        """
        return await self._execute_with_retry(
            self.api.get_market_orderbook,
            ticker=ticker,
            depth=depth
        )

    async def get_trades(self, ticker: str, limit: int = 100) -> Dict:
        """
        Get recent trades for a market.

        Args:
            ticker: Market ticker symbol
            limit: Number of trades to return

        Returns:
            Dict with 'trades' list
        """
        return await self._execute_with_retry(
            self.api.get_market_trades,
            ticker=ticker,
            limit=limit
        )

    # ========== Portfolio Methods ==========

    async def get_balance(self) -> Dict:
        """
        Get account balance.

        Returns:
            Dict with 'balance' (cash) and 'payout' (positions value)
        """
        return await self._execute_with_retry(self.api.get_balance)

    async def get_positions(self) -> Dict:
        """
        Get all open positions.

        Returns:
            Dict with 'positions' list
        """
        return await self._execute_with_retry(self.api.get_positions)

    async def get_fills(
        self,
        ticker: Optional[str] = None,
        min_ts: Optional[int] = None,
        max_ts: Optional[int] = None,
        limit: int = 100
    ) -> Dict:
        """
        Get fill history.

        Args:
            ticker: Filter by market ticker
            min_ts: Minimum timestamp (unix)
            max_ts: Maximum timestamp (unix)
            limit: Number of results

        Returns:
            Dict with 'fills' list
        """
        params = {"limit": limit}
        if ticker:
            params["ticker"] = ticker
        if min_ts:
            params["min_ts"] = min_ts
        if max_ts:
            params["max_ts"] = max_ts

        return await self._execute_with_retry(self.api.get_fills, **params)

    # ========== Trading Methods ==========

    async def create_order(
        self,
        ticker: str,
        action: str,  # "buy" or "sell"
        side: str,  # "yes" or "no"
        count: int,
        order_type: str = "market",  # "market" or "limit"
        yes_price: Optional[int] = None,  # in cents
        no_price: Optional[int] = None,  # in cents
        expiration_ts: Optional[int] = None
    ) -> Dict:
        """
        Create a new order.

        Args:
            ticker: Market ticker symbol
            action: "buy" or "sell"
            side: "yes" or "no"
            count: Number of contracts
            order_type: "market" or "limit"
            yes_price: Limit price for yes side (cents)
            no_price: Limit price for no side (cents)
            expiration_ts: Optional expiration timestamp

        Returns:
            Dict with 'order' details
        """
        order_params = {
            "ticker": ticker,
            "action": action,
            "side": side,
            "count": count,
            "type": order_type
        }

        if yes_price is not None:
            order_params["yes_price"] = yes_price
        if no_price is not None:
            order_params["no_price"] = no_price
        if expiration_ts is not None:
            order_params["expiration_ts"] = expiration_ts

        logger.info(
            f"Creating order: {action} {count}x {ticker} {side} "
            f"@ {yes_price if yes_price else 'market'}"
        )

        return await self._execute_with_retry(self.api.create_order, **order_params)

    async def create_batch_orders(self, orders: List[Dict]) -> Dict:
        """
        Create multiple orders in a batch (max 20).

        Args:
            orders: List of order dicts (same format as create_order)

        Returns:
            Dict with batch results
        """
        if len(orders) > 20:
            raise ValueError("Maximum 20 orders per batch")

        logger.info(f"Creating batch of {len(orders)} orders")

        return await self._execute_with_retry(
            self.api.create_batch_orders,
            orders=orders
        )

    async def get_orders(
        self,
        ticker: Optional[str] = None,
        status: Optional[str] = None
    ) -> Dict:
        """
        Get orders.

        Args:
            ticker: Filter by market ticker
            status: Filter by status (resting, filled, cancelled)

        Returns:
            Dict with 'orders' list
        """
        params = {}
        if ticker:
            params["ticker"] = ticker
        if status:
            params["status"] = status

        return await self._execute_with_retry(self.api.get_orders, **params)

    async def cancel_order(self, order_id: str) -> Dict:
        """
        Cancel a specific order.

        Args:
            order_id: Order ID to cancel

        Returns:
            Cancellation confirmation
        """
        logger.info(f"Cancelling order: {order_id}")
        return await self._execute_with_retry(self.api.cancel_order, order_id=order_id)

    async def cancel_all_orders(self, ticker: Optional[str] = None) -> Dict:
        """
        Cancel all orders, optionally filtered by ticker.

        Args:
            ticker: Optional ticker to filter cancellations

        Returns:
            Cancellation confirmation
        """
        logger.info(f"Cancelling all orders{f' for {ticker}' if ticker else ''}")
        params = {}
        if ticker:
            params["ticker"] = ticker
        return await self._execute_with_retry(self.api.cancel_all_orders, **params)

    async def amend_order(
        self,
        order_id: str,
        yes_price: Optional[int] = None,
        no_price: Optional[int] = None
    ) -> Dict:
        """
        Amend an existing order's price.

        Args:
            order_id: Order ID to amend
            yes_price: New yes price (cents)
            no_price: New no price (cents)

        Returns:
            Amended order details
        """
        params = {"order_id": order_id}
        if yes_price is not None:
            params["yes_price"] = yes_price
        if no_price is not None:
            params["no_price"] = no_price

        logger.info(f"Amending order {order_id}")
        return await self._execute_with_retry(self.api.amend_order, **params)

    # ========== Utility Methods ==========

    async def close(self):
        """Close the API client connection."""
        if hasattr(self.api, 'close'):
            await self.api.close()
        logger.info("Kalshi client closed")

    def __repr__(self) -> str:
        return f"KalshiClient(host='{self.host}')"
