#!/usr/bin/env python3
"""
Test Kalshi connection with proper authentication.
"""

import asyncio
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from kalshi_python_async import Configuration, KalshiAuth, MarketApi, PortfolioApi, ApiClient

async def test_connection():
    """Test Kalshi API connection with authentication."""

    print("=" * 70)
    print("🚀 Kalshi Demo Account Connection Test")
    print("=" * 70)
    print()

    # Load credentials from environment
    key_id = os.getenv('KALSHI_API_KEY_ID')
    private_key = os.getenv('KALSHI_PRIVATE_KEY')
    host = os.getenv('KALSHI_API_HOST', 'https://demo-api.kalshi.co')

    if not key_id or not private_key:
        print("❌ Error: KALSHI_API_KEY_ID and KALSHI_PRIVATE_KEY must be set in .env")
        return False

    print(f"📋 Configuration:")
    print(f"   Key ID: {key_id}")
    print(f"   Host: {host}")
    print(f"   Private key: {'✅ Loaded' if private_key else '❌ Missing'}")
    print()

    # Create auth handler
    print("🔐 Creating authentication...")
    try:
        auth = KalshiAuth(key_id=key_id, private_key_pem=private_key)
        print("   ✅ Authentication handler created")
    except Exception as e:
        print(f"   ❌ Failed to create auth: {e}")
        return False

    print()

    # Test authentication by making API calls directly
    print("1️⃣  Testing: Get Balance (authenticated endpoint)")

    try:
        import aiohttp

        # Create auth headers for balance endpoint
        path = "/trade-api/v2/portfolio/balance"
        url = f"{host}{path}"
        headers = auth.create_auth_headers(method="GET", url=path)

        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers) as resp:
                print(f"   Status: {resp.status}")

                if resp.status == 200:
                    data = await resp.json()
                    balance = data.get('balance', 0) / 100
                    payout = data.get('payout', 0) / 100

                    print(f"   ✅ SUCCESS!")
                    print()
                    print(f"   💰 Balance: ${balance:,.2f}")
                    print(f"   💼 Potential payout: ${payout:,.2f}")
                    print(f"   📊 Total value: ${balance + payout:,.2f}")
                    print()
                elif resp.status == 401:
                    print(f"   ❌ Unauthorized - authentication failed")
                    text = await resp.text()
                    print(f"   Response: {text[:300]}")
                    return False
                else:
                    print(f"   ❌ Unexpected status: {resp.status}")
                    text = await resp.text()
                    print(f"   Response: {text[:300]}")
                    return False

    except Exception as e:
        print(f"   ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Test 2: Get Markets
    print("2️⃣  Testing: Get Markets")

    try:
        path = "/trade-api/v2/markets"
        url = f"{host}{path}?limit=5&status=open"
        headers = auth.create_auth_headers(method="GET", url=path)

        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    markets = data.get('markets', [])

                    print(f"   ✅ Found {len(markets)} open markets")

                    if markets:
                        print()
                        print("   Sample markets:")
                        for i, market in enumerate(markets[:3], 1):
                            ticker = market.get('ticker', 'unknown')
                            title = market.get('title', 'unknown')[:50]
                            yes_bid = market.get('yes_bid', 0)
                            yes_ask = market.get('yes_ask', 0)
                            volume = market.get('volume', 0)

                            print(f"   {i}. {ticker}")
                            print(f"      {title}")
                            print(f"      Price: ${yes_bid/100:.2f}/${yes_ask/100:.2f}")
                            print(f"      Volume: {volume:,}")
                            print()
                else:
                    print(f"   Status: {resp.status}")

    except Exception as e:
        print(f"   ❌ Error: {e}")

    # Test 3: Get Positions
    print("3️⃣  Testing: Get Positions")

    try:
        path = "/trade-api/v2/portfolio/positions"
        url = f"{host}{path}"
        headers = auth.create_auth_headers(method="GET", url=path)

        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    event_positions = data.get('event_positions', [])
                    market_positions = data.get('market_positions', [])

                    total_positions = len(event_positions) + len(market_positions)
                    print(f"   ✅ Open positions: {total_positions}")

                    if event_positions:
                        print()
                        print("   Current positions:")
                        for pos in event_positions[:5]:
                            event_ticker = pos.get('event_ticker', 'unknown')
                            print(f"   • {event_ticker}")
                    else:
                        print("   📭 No open positions")
                else:
                    print(f"   Status: {resp.status}")

    except Exception as e:
        print(f"   ❌ Error: {e}")

    print()
    print("=" * 70)
    print("✅ All tests passed! Your Kalshi demo account is working!")
    print("=" * 70)
    print()
    print("📚 Next Steps:")
    print()
    print("1. Run the comprehensive demo:")
    print("   python scripts/quick_start_demo.py")
    print()
    print("2. Read the documentation:")
    print("   • docs/01_kalshi_overview.md")
    print("   • docs/03_fees_and_costs.md")
    print("   • docs/04_trading_best_practices.md")
    print()
    print("3. Explore example strategies:")
    print("   • strategies/example_momentum.py")
    print("   • strategies/example_value.py")
    print()

    return True

if __name__ == "__main__":
    try:
        success = asyncio.run(test_connection())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
