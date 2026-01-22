#!/usr/bin/env python3
"""
Test placing a trade on Kalshi demo account.
"""

import asyncio
import os
import json
from dotenv import load_dotenv
from kalshi_python_async import KalshiAuth

load_dotenv()

async def test_trade():
    """Attempt to place a trade on the demo account."""

    print("=" * 70)
    print("🔄 Kalshi Demo Account - Test Trade")
    print("=" * 70)
    print()

    # Load credentials
    key_id = os.getenv('KALSHI_API_KEY_ID')
    private_key = os.getenv('KALSHI_PRIVATE_KEY')
    host = os.getenv('KALSHI_API_HOST', 'https://demo-api.kalshi.co')

    if not key_id or not private_key:
        print("❌ Error: Credentials not found in .env")
        return

    print("📋 Credentials loaded")
    print(f"   Key ID: {key_id}")
    print(f"   Host: {host}")
    print()

    # Create auth
    auth = KalshiAuth(key_id=key_id, private_key_pem=private_key)

    import aiohttp

    # Step 1: Get markets to find a tradeable one
    print("1️⃣  Finding tradeable markets...")

    path = "/trade-api/v2/markets"
    url = f"{host}{path}?limit=10&status=open"
    headers = auth.create_auth_headers(method="GET", url=path)

    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers) as resp:
            if resp.status == 200:
                data = await resp.json()
                markets = data.get('markets', [])

                print(f"   ✅ Found {len(markets)} markets")

                if not markets:
                    print("   ⚠️  No markets available for trading")
                    return

                # Find a market with prices
                tradeable_market = None
                for market in markets:
                    yes_ask = market.get('yes_ask', 0)
                    yes_bid = market.get('yes_bid', 0)

                    if yes_ask > 0 and yes_bid > 0:
                        tradeable_market = market
                        break

                if not tradeable_market:
                    # Use first market even if prices are 0 (test market)
                    tradeable_market = markets[0]

                ticker = tradeable_market.get('ticker')
                title = tradeable_market.get('title', 'Unknown')
                yes_ask = tradeable_market.get('yes_ask', 0)
                yes_bid = tradeable_market.get('yes_bid', 0)

                print()
                print(f"   Selected market: {ticker}")
                print(f"   Title: {title[:60]}")
                print(f"   Bid/Ask: ${yes_bid/100:.2f}/${yes_ask/100:.2f}")
                print()

                # Step 2: Check balance
                print("2️⃣  Checking balance...")

                balance_path = "/trade-api/v2/portfolio/balance"
                balance_url = f"{host}{balance_path}"
                balance_headers = auth.create_auth_headers(method="GET", url=balance_path)

                async with session.get(balance_url, headers=balance_headers) as resp:
                    if resp.status == 200:
                        balance_data = await resp.json()
                        balance = balance_data.get('balance', 0) / 100
                        print(f"   ✅ Balance: ${balance:,.2f}")

                        if balance == 0:
                            print()
                            print("   ⚠️  Demo account has $0 balance")
                            print("   ℹ️  To trade, you need to request demo funds from Kalshi support")
                            print("   📧 Email: support@kalshi.com")
                            print("   📝 Subject: 'Request demo funds for API testing'")
                            print()

                # Step 3: Attempt to place a small order
                print("3️⃣  Attempting to place test order...")
                print()

                # Create order payload
                order_payload = {
                    "ticker": ticker,
                    "client_order_id": f"test-{int(asyncio.get_event_loop().time())}",
                    "side": "yes",
                    "action": "buy",
                    "count": 1,  # Just 1 contract for testing
                    "type": "limit",
                    "yes_price": max(1, yes_ask) if yes_ask > 0 else 50,  # At ask or 50 cents
                }

                print(f"   Order details:")
                print(f"   • Market: {ticker}")
                print(f"   • Action: BUY YES")
                print(f"   • Quantity: 1 contract")
                print(f"   • Type: LIMIT")
                print(f"   • Price: ${order_payload['yes_price']/100:.2f}")
                print()

                order_path = "/trade-api/v2/portfolio/orders"
                order_url = f"{host}{order_path}"
                order_headers = auth.create_auth_headers(method="POST", url=order_path)
                order_headers['Content-Type'] = 'application/json'

                async with session.post(
                    order_url,
                    headers=order_headers,
                    json=order_payload
                ) as resp:
                    status = resp.status
                    text = await resp.text()

                    print(f"   Response Status: {status}")

                    if status == 201:
                        # Order created successfully
                        order_data = json.loads(text)
                        order = order_data.get('order', {})

                        print()
                        print("   🎉 ORDER PLACED SUCCESSFULLY!")
                        print()
                        print(f"   Order ID: {order.get('order_id')}")
                        print(f"   Status: {order.get('status')}")
                        print(f"   Side: {order.get('side').upper()}")
                        print(f"   Quantity: {order.get('count')} contracts")
                        print(f"   Price: ${order.get('yes_price', 0)/100:.2f}")
                        print()

                        # Check if filled
                        if order.get('status') == 'filled':
                            print("   ✅ Order filled immediately!")
                        elif order.get('status') == 'resting':
                            print("   ⏳ Order resting in orderbook (waiting for fill)")

                        print()
                        print("   Step 4: Checking positions...")

                        # Get positions
                        pos_path = "/trade-api/v2/portfolio/positions"
                        pos_url = f"{host}{pos_path}"
                        pos_headers = auth.create_auth_headers(method="GET", url=pos_path)

                        async with session.get(pos_url, headers=pos_headers) as resp:
                            if resp.status == 200:
                                pos_data = await resp.json()
                                event_positions = pos_data.get('event_positions', [])
                                market_positions = pos_data.get('market_positions', [])

                                if event_positions or market_positions:
                                    print("   ✅ Position opened!")

                                    for pos in market_positions[:5]:
                                        market_ticker = pos.get('market_ticker', 'unknown')
                                        side = pos.get('side', 'unknown')
                                        position = pos.get('position', 0)
                                        print(f"   • {market_ticker}: {position}x {side.upper()}")
                                else:
                                    print("   ℹ️  No positions yet (order may be resting)")

                    elif status == 400:
                        print()
                        print("   ❌ Bad Request - Order rejected")
                        print(f"   Reason: {text[:200]}")
                        print()
                        print("   Possible reasons:")
                        print("   • Insufficient balance ($0 in demo account)")
                        print("   • Invalid order parameters")
                        print("   • Market not accepting orders")

                    elif status == 403:
                        print()
                        print("   ❌ Forbidden - Not allowed to trade")
                        print(f"   Reason: {text[:200]}")

                    elif status == 422:
                        print()
                        print("   ❌ Unprocessable Entity")
                        try:
                            error_data = json.loads(text)
                            print(f"   Error: {error_data}")
                        except:
                            print(f"   Response: {text[:300]}")

                    else:
                        print()
                        print(f"   ❌ Unexpected status: {status}")
                        print(f"   Response: {text[:300]}")

            else:
                print(f"   ❌ Failed to get markets: {resp.status}")

    print()
    print("=" * 70)
    print("Trade test completed")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(test_trade())
