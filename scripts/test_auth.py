#!/usr/bin/env python3
"""
Test Kalshi authentication with SDK.
"""

import asyncio
import sys
from kalshi_python_async import Configuration, KalshiAuth, MarketApi, PortfolioApi, ApiClient

async def test_kalshi_auth():
    """Test authentication and API calls."""

    print("=" * 70)
    print("Kalshi Authentication Test")
    print("=" * 70)
    print()

    # Load credentials
    key_id = "7e4b3a04-b91e-4b24-838d-bc16ac1a1dc3"
    key_path = "/home/mauricio/Downloads/demo-mint-pc.txt"

    print(f"📋 Loading credentials...")
    print(f"   Key ID: {key_id}")
    print(f"   Key file: {key_path}")

    with open(key_path, 'r') as f:
        private_key = f.read()

    print("   ✅ Private key loaded")
    print()

    # Create auth handler
    print("🔐 Creating authentication handler...")
    auth = KalshiAuth(key_id=key_id, private_key_pem=private_key)
    print("   ✅ Auth handler created")
    print()

    # Create configuration
    config = Configuration(
        host="https://demo-api.kalshi.co"
    )

    # Create API client
    print("🔌 Initializing API client...")
    api_client = ApiClient(configuration=config)
    print("   ✅ API client initialized")
    print()

    # Test 1: Get markets (public endpoint - no auth needed)
    print("1️⃣  Testing: Get markets (public)")
    market_api = MarketApi(api_client)

    try:
        response = await market_api.get_markets(limit=5, status="open")
        markets = response.markets if hasattr(response, 'markets') else []

        print(f"   ✅ Found {len(markets)} markets")

        if markets:
            print()
            print("   Sample markets:")
            for i, market in enumerate(markets[:3], 1):
                ticker = market.ticker
                yes_bid = market.yes_bid if hasattr(market, 'yes_bid') else 0
                yes_ask = market.yes_ask if hasattr(market, 'yes_ask') else 0
                volume = market.volume if hasattr(market, 'volume') else 0

                print(f"   {i}. {ticker}")
                print(f"      Bid/Ask: ${yes_bid/100:.2f}/${yes_ask/100:.2f}")
                print(f"      Volume: {volume:,}")
                print()
    except Exception as e:
        print(f"   ❌ Error: {e}")
        print(f"   Type: {type(e).__name__}")

    # Test 2: Get balance (authenticated endpoint)
    print("2️⃣  Testing: Get balance (authenticated)")

    # Need to add auth headers to requests
    # The SDK should handle this automatically if configured correctly
    portfolio_api = PortfolioApi(api_client)

    try:
        # Try to manually add auth headers
        method = "GET"
        path = "/trade-api/v2/portfolio/balance"
        url = f"{config.host}{path}"

        auth_headers = auth.create_auth_headers(method=method, url=path)

        print(f"   Auth headers created: {list(auth_headers.keys())}")

        # Make request with auth
        import aiohttp
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=auth_headers) as resp:
                print(f"   Status: {resp.status}")

                if resp.status == 200:
                    data = await resp.json()
                    balance = data.get('balance', 0) / 100
                    payout = data.get('payout', 0) / 100

                    print(f"   ✅ Balance: ${balance:,.2f}")
                    print(f"   💼 Potential payout: ${payout:,.2f}")
                    print(f"   📊 Total: ${balance + payout:,.2f}")
                elif resp.status == 401:
                    print(f"   ❌ Unauthorized - check credentials")
                    text = await resp.text()
                    print(f"   Response: {text[:200]}")
                else:
                    print(f"   ❌ Error status: {resp.status}")
                    text = await resp.text()
                    print(f"   Response: {text[:200]}")

    except Exception as e:
        print(f"   ❌ Error: {e}")
        print(f"   Type: {type(e).__name__}")
        import traceback
        traceback.print_exc()

    print()

    # Test 3: Get positions
    print("3️⃣  Testing: Get positions (authenticated)")

    try:
        path = "/trade-api/v2/portfolio/positions"
        url = f"{config.host}{path}"
        auth_headers = auth.create_auth_headers(method="GET", url=path)

        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=auth_headers) as resp:
                print(f"   Status: {resp.status}")

                if resp.status == 200:
                    data = await resp.json()
                    positions = data.get('event_positions', [])

                    print(f"   ✅ Open positions: {len(positions)}")

                    if positions:
                        print()
                        print("   Current positions:")
                        for pos in positions[:5]:
                            event_ticker = pos.get('event_ticker', 'unknown')
                            print(f"   • {event_ticker}")
                    else:
                        print("   📭 No open positions")
                elif resp.status == 401:
                    print(f"   ❌ Unauthorized")
                else:
                    print(f"   Status: {resp.status}")
                    text = await resp.text()
                    print(f"   Response: {text[:200]}")

    except Exception as e:
        print(f"   ❌ Error: {e}")

    print()
    print("=" * 70)
    print("✅ Authentication test complete!")
    print("=" * 70)

    # Close client
    await api_client.close()

if __name__ == "__main__":
    asyncio.run(test_kalshi_auth())
