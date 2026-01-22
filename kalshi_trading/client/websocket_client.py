"""
WebSocket client for real-time Kalshi market data.

Handles:
- Connection management with auto-reconnect
- Heartbeat (ping/pong)
- Subscription management
- Message routing
"""

import asyncio
import json
import logging
from typing import Callable, Dict, List, Optional, Set
from datetime import datetime

try:
    import websockets
    from websockets.client import WebSocketClientProtocol
except ImportError:
    websockets = None
    WebSocketClientProtocol = None


logger = logging.getLogger(__name__)


class WebSocketClient:
    """
    WebSocket client for real-time Kalshi data streaming.

    Features:
    - Automatic reconnection with exponential backoff
    - Heartbeat management (ping/pong every 10s)
    - Channel subscription management
    - Message handlers
    """

    def __init__(
        self,
        api_key: str,
        host: str = "wss://api.elections.kalshi.com/trade-api/ws/v2",
        heartbeat_interval: int = 10,
        max_reconnect_delay: int = 60
    ):
        """
        Initialize WebSocket client.

        Args:
            api_key: Kalshi API key for authentication
            host: WebSocket host URL
            heartbeat_interval: Seconds between heartbeats (default: 10)
            max_reconnect_delay: Maximum reconnection delay (default: 60)
        """
        if websockets is None:
            raise ImportError(
                "websockets not installed. "
                "Install with: pip install websockets"
            )

        self.api_key = api_key
        self.host = host
        self.heartbeat_interval = heartbeat_interval
        self.max_reconnect_delay = max_reconnect_delay

        self.ws: Optional[WebSocketClientProtocol] = None
        self.is_authenticated = False
        self.is_running = False

        # Subscriptions
        self.subscriptions: Set[str] = set()

        # Message handlers: {message_type: [handler_functions]}
        self.handlers: Dict[str, List[Callable]] = {}

        # Tasks
        self.receive_task: Optional[asyncio.Task] = None
        self.heartbeat_task: Optional[asyncio.Task] = None
        self.reconnect_task: Optional[asyncio.Task] = None

        logger.info(f"Initialized WebSocket client for {host}")

    async def connect(self):
        """Establish WebSocket connection and authenticate."""
        try:
            logger.info("Connecting to WebSocket...")
            self.ws = await websockets.connect(self.host)

            # Authenticate
            await self._authenticate()

            # Start tasks
            self.is_running = True
            self.receive_task = asyncio.create_task(self._receive_loop())
            self.heartbeat_task = asyncio.create_task(self._heartbeat_loop())

            logger.info("WebSocket connected and authenticated")

        except Exception as e:
            logger.error(f"Failed to connect WebSocket: {e}")
            await self._schedule_reconnect()

    async def _authenticate(self):
        """Send authentication message."""
        auth_msg = {
            "type": "authenticate",
            "token": self.api_key
        }

        await self.ws.send(json.dumps(auth_msg))

        # Wait for authentication confirmation
        response = await asyncio.wait_for(self.ws.recv(), timeout=5.0)
        response_data = json.loads(response)

        if response_data.get("type") == "authenticated":
            self.is_authenticated = True
            logger.info("WebSocket authenticated successfully")
        else:
            raise Exception(f"Authentication failed: {response_data}")

    async def _receive_loop(self):
        """Main receive loop for WebSocket messages."""
        try:
            while self.is_running:
                message = await self.ws.recv()
                await self._handle_message(message)

        except websockets.exceptions.ConnectionClosed:
            logger.warning("WebSocket connection closed")
            await self._schedule_reconnect()

        except Exception as e:
            logger.error(f"Error in receive loop: {e}")
            await self._schedule_reconnect()

    async def _handle_message(self, message: str):
        """
        Parse and route incoming messages to handlers.

        Args:
            message: Raw JSON message string
        """
        try:
            data = json.loads(message)
            msg_type = data.get("type")

            # Handle pong responses
            if msg_type == "pong":
                logger.debug("Received pong")
                return

            # Route to registered handlers
            if msg_type in self.handlers:
                for handler in self.handlers[msg_type]:
                    try:
                        await handler(data)
                    except Exception as e:
                        logger.error(f"Error in handler for {msg_type}: {e}")

            # Log unhandled message types
            elif msg_type not in ["authenticated", "subscribed", "unsubscribed"]:
                logger.debug(f"Unhandled message type: {msg_type}")

        except json.JSONDecodeError as e:
            logger.error(f"Failed to decode message: {e}")
        except Exception as e:
            logger.error(f"Error handling message: {e}")

    async def _heartbeat_loop(self):
        """Send periodic ping messages to maintain connection."""
        try:
            while self.is_running:
                await asyncio.sleep(self.heartbeat_interval)

                if self.ws and not self.ws.closed:
                    ping_msg = {"type": "ping"}
                    await self.ws.send(json.dumps(ping_msg))
                    logger.debug("Sent ping")

        except Exception as e:
            logger.error(f"Error in heartbeat loop: {e}")

    async def _schedule_reconnect(self, delay: int = 1):
        """
        Schedule reconnection attempt with exponential backoff.

        Args:
            delay: Initial delay in seconds
        """
        if self.reconnect_task and not self.reconnect_task.done():
            return  # Reconnection already scheduled

        self.reconnect_task = asyncio.create_task(self._reconnect(delay))

    async def _reconnect(self, delay: int):
        """
        Attempt to reconnect with exponential backoff.

        Args:
            delay: Current delay in seconds
        """
        logger.info(f"Reconnecting in {delay}s...")
        await asyncio.sleep(delay)

        try:
            # Close existing connection
            if self.ws:
                await self.ws.close()

            # Reset state
            self.is_authenticated = False

            # Reconnect
            await self.connect()

            # Re-subscribe to channels
            if self.subscriptions:
                logger.info(f"Re-subscribing to {len(self.subscriptions)} channels")
                for subscription in self.subscriptions:
                    # Parse subscription back into channel and tickers
                    # (simplified - in production, store full subscription details)
                    await self._send_subscribe_message(subscription)

        except Exception as e:
            logger.error(f"Reconnection failed: {e}")
            # Exponential backoff
            next_delay = min(delay * 2, self.max_reconnect_delay)
            await self._schedule_reconnect(next_delay)

    async def _send_subscribe_message(self, subscription: str):
        """
        Send subscription message (simplified version).

        Args:
            subscription: Subscription identifier
        """
        # In production, maintain full subscription details
        # This is a simplified implementation
        pass

    async def subscribe(self, channel: str, tickers: Optional[List[str]] = None):
        """
        Subscribe to a channel.

        Args:
            channel: Channel name (ticker, orderbook_delta, trade, etc.)
            tickers: Optional list of ticker symbols to filter

        Available channels:
        - ticker: Price updates
        - orderbook_delta: Orderbook changes
        - orderbook_snapshot: Full orderbook
        - trade: Trade feed
        - fills: Your fills
        - orders: Your order updates
        """
        subscription_msg = {
            "type": "subscribe",
            "channels": [
                {
                    "name": channel,
                    "tickers": tickers or []
                }
            ]
        }

        await self.ws.send(json.dumps(subscription_msg))

        # Track subscription
        sub_key = f"{channel}:{','.join(tickers or [])}"
        self.subscriptions.add(sub_key)

        logger.info(f"Subscribed to {channel}" + (f" for {tickers}" if tickers else ""))

    async def unsubscribe(self, channel: str, tickers: Optional[List[str]] = None):
        """
        Unsubscribe from a channel.

        Args:
            channel: Channel name
            tickers: Optional list of ticker symbols
        """
        unsubscribe_msg = {
            "type": "unsubscribe",
            "channels": [
                {
                    "name": channel,
                    "tickers": tickers or []
                }
            ]
        }

        await self.ws.send(json.dumps(unsubscribe_msg))

        # Remove from tracked subscriptions
        sub_key = f"{channel}:{','.join(tickers or [])}"
        self.subscriptions.discard(sub_key)

        logger.info(f"Unsubscribed from {channel}" + (f" for {tickers}" if tickers else ""))

    def on(self, message_type: str, handler: Callable):
        """
        Register a message handler.

        Args:
            message_type: Type of message to handle (ticker, trade, fill, etc.)
            handler: Async function to call when message received

        Example:
            async def handle_ticker(data):
                print(f"Price update: {data}")

            ws_client.on("ticker", handle_ticker)
        """
        if message_type not in self.handlers:
            self.handlers[message_type] = []

        self.handlers[message_type].append(handler)
        logger.debug(f"Registered handler for {message_type}")

    def off(self, message_type: str, handler: Callable):
        """
        Unregister a message handler.

        Args:
            message_type: Type of message
            handler: Handler function to remove
        """
        if message_type in self.handlers:
            try:
                self.handlers[message_type].remove(handler)
                logger.debug(f"Unregistered handler for {message_type}")
            except ValueError:
                pass

    async def close(self):
        """Close WebSocket connection and cleanup."""
        logger.info("Closing WebSocket connection...")

        self.is_running = False

        # Cancel tasks
        if self.receive_task:
            self.receive_task.cancel()
        if self.heartbeat_task:
            self.heartbeat_task.cancel()
        if self.reconnect_task:
            self.reconnect_task.cancel()

        # Close connection
        if self.ws and not self.ws.closed:
            await self.ws.close()

        logger.info("WebSocket connection closed")

    def __repr__(self) -> str:
        status = "connected" if (self.ws and not self.ws.closed) else "disconnected"
        return f"WebSocketClient(host='{self.host}', status='{status}')"


# Example usage:
"""
async def main():
    ws_client = WebSocketClient(api_key="your-api-key")

    # Define handlers
    async def handle_ticker(data):
        print(f"Ticker update: {data['ticker']} @ {data['yes_bid']}/{data['yes_ask']}")

    async def handle_fill(data):
        print(f"Fill: {data}")

    # Register handlers
    ws_client.on("ticker", handle_ticker)
    ws_client.on("fill", handle_fill)

    # Connect
    await ws_client.connect()

    # Subscribe to channels
    await ws_client.subscribe("ticker", ["FEDRATE-23DEC20-T1"])
    await ws_client.subscribe("fills")

    # Keep running
    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        await ws_client.close()

if __name__ == "__main__":
    asyncio.run(main())
"""
