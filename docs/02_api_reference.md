# Kalshi API Reference

## Overview

Kalshi provides a REST API and WebSocket API for programmatic trading. This document covers the essential endpoints and usage patterns for building trading systems.

## Base Information

- **Production API**: `https://api.elections.kalshi.com/trade-api/v2/`
- **Demo API**: `https://demo-api.kalshi.co/trade-api/v2/`
- **API Documentation**: https://trading-api.readme.io/reference/getting-started
- **Official Python SDK**: `kalshi-python-async` (v3.4.0, January 2026)

## Authentication

### API Keys

1. **Generate Keys**:
   - Log into Kalshi account
   - Navigate to Settings → API
   - Create new API key (save securely, shown only once)

2. **Key Types**:
   - **Trading Keys**: Full access (place orders, manage positions)
   - **Read-Only Keys**: View-only access (recommended for monitoring)

3. **Authentication Method**:
   - HTTP header: `Authorization: Bearer <api_key>`
   - All requests must include this header

### Security Best Practices

- Never commit API keys to version control
- Use environment variables or secure config files
- Rotate keys periodically
- Use read-only keys when possible
- Consider IP whitelisting (if available)

## Rate Limiting

### Limits by Tier

| Tier | Requests/Second | Requests/Day |
|------|----------------|--------------|
| Standard | 10 | 100,000 |
| Enhanced | 50 | 500,000 |
| Professional | 100+ | Custom |

### Rate Limit Headers

Response includes:
```
X-RateLimit-Limit: 10
X-RateLimit-Remaining: 8
X-RateLimit-Reset: 1609459200
```

### Handling Rate Limits

**Response Code**: `429 Too Many Requests`

**Best Practices**:
- Implement exponential backoff
- Track rate limit headers
- Queue requests when approaching limit
- Use batch endpoints when available
- Cache responses appropriately

## Core REST API Endpoints

### Market Data

#### Get All Markets
```http
GET /markets
```

**Parameters**:
- `limit`: Number of results (default: 100, max: 200)
- `cursor`: Pagination cursor
- `event_ticker`: Filter by event
- `series_ticker`: Filter by series
- `status`: Filter by status (open, closed, settled)

**Response**:
```json
{
  "markets": [
    {
      "ticker": "FEDRATE-23DEC20-T1",
      "event_ticker": "FEDRATE-23DEC20",
      "market_type": "binary",
      "title": "Will the Fed raise rates by 25bps?",
      "subtitle": "Federal Reserve Decision",
      "yes_sub_title": "Rates rise 25bps",
      "no_sub_title": "Rates don't rise 25bps",
      "status": "open",
      "close_time": "2023-12-20T19:00:00Z",
      "expiration_time": "2023-12-20T20:00:00Z",
      "volume": 125000,
      "open_interest": 45000,
      "liquidity": 8500,
      "last_price": 65,
      "yes_bid": 64,
      "yes_ask": 66,
      "no_bid": 34,
      "no_ask": 36
    }
  ],
  "cursor": "next_page_token"
}
```

#### Get Market Details
```http
GET /markets/{ticker}
```

**Response**: Single market object with full details

#### Get Market Orderbook
```http
GET /markets/{ticker}/orderbook
```

**Response**:
```json
{
  "yes": [
    {"price": 66, "quantity": 1000},
    {"price": 65, "quantity": 2500},
    {"price": 64, "quantity": 1500}
  ],
  "no": [
    {"price": 34, "quantity": 1200},
    {"price": 35, "quantity": 2000},
    {"price": 36, "quantity": 800}
  ]
}
```

#### Get Market Trades
```http
GET /markets/{ticker}/trades
```

**Response**: Recent trade history with price, quantity, timestamp

### Trading

#### Get Portfolio
```http
GET /portfolio/balance
```

**Response**:
```json
{
  "balance": 10000,
  "payout": 2500
}
```
- `balance`: Available cash
- `payout`: Value of open positions if all settle favorably

#### Get Positions
```http
GET /portfolio/positions
```

**Response**:
```json
{
  "positions": [
    {
      "market_ticker": "FEDRATE-23DEC20-T1",
      "position": 100,
      "side": "yes",
      "total_cost": 6500,
      "resting_orders_count": 2
    }
  ]
}
```

#### Create Order
```http
POST /portfolio/orders
```

**Request Body**:
```json
{
  "ticker": "FEDRATE-23DEC20-T1",
  "action": "buy",
  "side": "yes",
  "count": 10,
  "type": "market",
  "yes_price": 65,
  "no_price": 35,
  "expiration_ts": 1609459200
}
```

**Fields**:
- `action`: "buy" or "sell"
- `side`: "yes" or "no"
- `count`: Number of contracts
- `type`: "market" or "limit"
- `yes_price`: Limit price for yes side (cents)
- `no_price`: Limit price for no side (cents)
- `expiration_ts`: Optional expiration (unix timestamp)

**Response**:
```json
{
  "order": {
    "order_id": "550e8400-e29b-41d4-a716-446655440000",
    "ticker": "FEDRATE-23DEC20-T1",
    "status": "resting",
    "yes_price": 65,
    "no_price": 35,
    "action": "buy",
    "side": "yes",
    "count": 10,
    "remaining_count": 10,
    "created_at": "2023-12-15T10:30:00Z"
  }
}
```

#### Batch Create Orders
```http
POST /portfolio/orders/batched
```

**Request Body**:
```json
{
  "orders": [
    {
      "ticker": "MARKET1",
      "action": "buy",
      "side": "yes",
      "count": 10,
      "type": "limit",
      "yes_price": 60
    },
    {
      "ticker": "MARKET2",
      "action": "sell",
      "side": "no",
      "count": 5,
      "type": "market"
    }
  ]
}
```

**Limits**: Maximum 20 orders per batch request

#### Get Orders
```http
GET /portfolio/orders
```

**Parameters**:
- `ticker`: Filter by market
- `status`: Filter by status (resting, filled, cancelled)

**Response**: List of orders with details

#### Cancel Order
```http
DELETE /portfolio/orders/{order_id}
```

**Response**: Confirmation of cancellation

#### Cancel All Orders
```http
DELETE /portfolio/orders
```

**Parameters**:
- `ticker`: Optional, cancel only orders for specific market

#### Amend Order
```http
PATCH /portfolio/orders/{order_id}
```

**Request Body**:
```json
{
  "yes_price": 68,
  "no_price": 32
}
```

**Note**: Can only amend price, not quantity or side

### Account Management

#### Get Fills
```http
GET /portfolio/fills
```

**Parameters**:
- `ticker`: Filter by market
- `min_ts`: Minimum timestamp
- `max_ts`: Maximum timestamp

**Response**:
```json
{
  "fills": [
    {
      "fill_id": "123e4567-e89b-12d3-a456-426614174000",
      "order_id": "550e8400-e29b-41d4-a716-446655440000",
      "ticker": "FEDRATE-23DEC20-T1",
      "side": "yes",
      "action": "buy",
      "count": 10,
      "yes_price": 65,
      "no_price": 35,
      "created_at": "2023-12-15T10:31:00Z",
      "trade_id": "abcd1234"
    }
  ]
}
```

#### Get Settlements
```http
GET /portfolio/settlements
```

**Response**: History of settled positions with P&L

## WebSocket API

### Connection

**Endpoint**: `wss://api.elections.kalshi.com/trade-api/ws/v2`

**Authentication**: Send API key in initial message

```python
import asyncio
import websockets
import json

async def connect():
    uri = "wss://api.elections.kalshi.com/trade-api/ws/v2"

    async with websockets.connect(uri) as websocket:
        # Authenticate
        auth_msg = {
            "type": "authenticate",
            "token": "your-api-key"
        }
        await websocket.send(json.dumps(auth_msg))

        # Receive confirmation
        response = await websocket.recv()
        print(f"Auth response: {response}")

        # Subscribe to channels
        # ... continue
```

### Channels

#### Market Updates
```json
{
  "type": "subscribe",
  "channels": [
    {"name": "ticker", "tickers": ["FEDRATE-23DEC20-T1"]},
    {"name": "orderbook_delta", "tickers": ["FEDRATE-23DEC20-T1"]}
  ]
}
```

**Available Channels**:
- `ticker`: Price updates, volume, last trade
- `orderbook_delta`: Orderbook changes
- `orderbook_snapshot`: Full orderbook snapshots
- `trade`: Real-time trade feed
- `fills`: Your fills
- `orders`: Your order updates

#### Ticker Updates
```json
{
  "type": "ticker",
  "ticker": "FEDRATE-23DEC20-T1",
  "yes_bid": 64,
  "yes_ask": 66,
  "no_bid": 34,
  "no_ask": 36,
  "last_price": 65,
  "volume": 125500,
  "timestamp": "2023-12-15T10:35:00Z"
}
```

#### Orderbook Delta
```json
{
  "type": "orderbook_delta",
  "ticker": "FEDRATE-23DEC20-T1",
  "yes": [
    {"price": 66, "delta": 500},
    {"price": 65, "delta": -200}
  ],
  "no": [
    {"price": 34, "delta": 300}
  ],
  "timestamp": "2023-12-15T10:35:01Z"
}
```

#### Fill Updates
```json
{
  "type": "fill",
  "fill_id": "123e4567-e89b-12d3-a456-426614174000",
  "order_id": "550e8400-e29b-41d4-a716-446655440000",
  "ticker": "FEDRATE-23DEC20-T1",
  "side": "yes",
  "action": "buy",
  "count": 10,
  "yes_price": 65,
  "timestamp": "2023-12-15T10:35:02Z"
}
```

### Heartbeat

**Requirement**: Ping/pong every 10 seconds to maintain connection

```python
# Client sends ping
await websocket.send(json.dumps({"type": "ping"}))

# Server responds with pong
# {"type": "pong", "timestamp": "2023-12-15T10:35:00Z"}
```

**Connection Timeout**: 30 seconds without heartbeat

### Reconnection Strategy

**Best Practices**:
1. Detect disconnection
2. Wait 1 second before reconnecting
3. Use exponential backoff (2s, 4s, 8s, max 60s)
4. Re-authenticate on reconnect
5. Re-subscribe to channels
6. Request snapshot to sync state

## Error Handling

### Common Error Codes

| Code | Meaning | Action |
|------|---------|--------|
| 400 | Bad Request | Check request format |
| 401 | Unauthorized | Verify API key |
| 403 | Forbidden | Check permissions |
| 404 | Not Found | Check ticker/resource exists |
| 429 | Rate Limited | Implement backoff |
| 500 | Server Error | Retry with backoff |
| 503 | Service Unavailable | Wait and retry |

### Error Response Format

```json
{
  "error": {
    "code": "INVALID_TICKER",
    "message": "Market ticker not found",
    "details": {
      "ticker": "INVALID-MARKET"
    }
  }
}
```

### Retry Strategy

**Retryable Errors**: 429, 500, 503, network errors

**Exponential Backoff**:
```python
import time

def retry_with_backoff(func, max_retries=5):
    for attempt in range(max_retries):
        try:
            return func()
        except RetryableError as e:
            if attempt == max_retries - 1:
                raise
            wait_time = 2 ** attempt  # 1s, 2s, 4s, 8s, 16s
            time.sleep(wait_time)
```

## SDK Usage (kalshi-python-async)

### Installation

```bash
pip install kalshi-python-async
```

### Basic Usage

```python
import asyncio
from kalshi_python.api import KalshiAPI

async def main():
    # Initialize client
    api = KalshiAPI(
        api_key="your-api-key",
        host="https://api.elections.kalshi.com"
    )

    # Get markets
    markets = await api.get_markets(limit=10, status="open")

    # Get specific market
    market = await api.get_market(ticker="FEDRATE-23DEC20-T1")

    # Place order
    order = await api.create_order(
        ticker="FEDRATE-23DEC20-T1",
        action="buy",
        side="yes",
        count=10,
        order_type="limit",
        yes_price=65
    )

    # Get positions
    positions = await api.get_positions()

    # Close connection
    await api.close()

if __name__ == "__main__":
    asyncio.run(main())
```

## API Best Practices

1. **Use Batch Operations**: Submit up to 20 orders at once
2. **Cache Market Data**: Don't repeatedly fetch static data
3. **WebSocket for Real-Time**: Use WS for active monitoring, REST for queries
4. **Implement Idempotency**: Store order IDs to handle retries
5. **Monitor Rate Limits**: Track headers and throttle proactively
6. **Graceful Degradation**: Handle API downtime scenarios
7. **Log All Requests**: Keep audit trail for debugging
8. **Validate Inputs**: Check tickers, prices, quantities before API call

## Pagination

**Cursor-Based Pagination**:
```python
async def get_all_markets(api):
    all_markets = []
    cursor = None

    while True:
        response = await api.get_markets(cursor=cursor, limit=200)
        all_markets.extend(response['markets'])

        cursor = response.get('cursor')
        if not cursor:
            break

    return all_markets
```

## Summary

The Kalshi API provides comprehensive access to market data and trading functionality. Key considerations:

- Use official SDK for Python (`kalshi-python-async`)
- Implement proper error handling and retries
- Respect rate limits with throttling and backoff
- Use WebSocket for real-time data
- Batch operations when possible
- Secure API keys properly

**Next**: Review fees and costs (docs/03_fees_and_costs.md)
