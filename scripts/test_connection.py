#!/usr/bin/env python3
"""
Test connection to Kalshi API.

This script verifies that your API credentials work and you can connect to Kalshi.
"""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from kalshi_trading.utils import setup_logging, Config
from kalshi_trading import KalshiClient, Portfolio
from kalshi_trading.models import Market


async def test_connection():
    """Test connection to Kalshi API."""
    print("=" * 60)
    print("Kalshi API Connection Test")
    print("=" * 60)
    print()

    # Setup logging
    setup_logging(level="INFO", log_to_file=False)

    # Load configuration
    print("📋 Loading configuration...")
    config = Config("config/config.yaml")

    # Read private key
    key_path = config.get("api.key_path")
    if not os.path.exists(key_path):
        print(f"❌ Error: Private key file not found at {key_path}")
        return False

    with open(key_path, 'r') as f:
        api_key = f.read().strip()

    host = config.get("api.host")
    print(f"   Host: {host}")
    print(f"   Key file: {key_path}")
    print()

    # Initialize client
    print("🔌 Connecting to Kalshi API...")
    try:
        client = KalshiClient(
            api_key=api_key,
            host=host,
            requests_per_second=config.get("api.rate_limit", 10),
            timeout=config.get("api.timeout", 30)
        )
        print("   ✅ Client initialized")
    except Exception as e:
        print(f"   ❌ Failed to initialize client: {e}")
        return False

    print()

    # Test: Get account balance
    print("💰 Testing: Get account balance...")
    try:
        balance_data = await client.get_balance()
        balance = balance_data.get("balance", 0) / 100  # Convert cents to dollars
        payout = balance_data.get("payout", 0) / 100
        print(f"   ✅ Balance: ${balance:,.2f}")
        print(f"   💼 Potential payout: ${payout:,.2f}")
    except Exception as e:
        print(f"   ❌ Failed to get balance: {e}")
        await client.close()
        return False

    print()

    # Test: Get open markets
    print("📊 Testing: Get open markets...")
    try:
        markets_data = await client.get_markets(limit=5, status="open")
        markets = markets_data.get("markets", [])
        print(f"   ✅ Found {len(markets)} open markets")

        if markets:
            print()
            print("   Sample markets:")
            for i, market_data in enumerate(markets[:3], 1):
                market = Market.from_api_response(market_data)
                print(f"   {i}. {market.ticker}")
                print(f"      Title: {market.title}")
                print(f"      Price: ${market.mid_price:.2f} (spread: {market.spread:.3f})")
                print(f"      Volume: {market.volume:,} contracts")
                print()
    except Exception as e:
        print(f"   ❌ Failed to get markets: {e}")
        await client.close()
        return False

    # Test: Get positions
    print("📈 Testing: Get open positions...")
    try:
        positions_data = await client.get_positions()
        positions = positions_data.get("positions", [])
        print(f"   ✅ Open positions: {len(positions)}")

        if positions:
            print()
            print("   Current positions:")
            for pos in positions:
                ticker = pos.get("market_ticker")
                side = pos.get("side")
                quantity = pos.get("position")
                cost = pos.get("total_cost", 0) / 100
                print(f"   • {ticker}: {quantity}x {side} (cost: ${cost:.2f})")
    except Exception as e:
        print(f"   ❌ Failed to get positions: {e}")
        await client.close()
        return False

    print()

    # Close client
    await client.close()

    print("=" * 60)
    print("✅ All tests passed! Connection successful.")
    print("=" * 60)
    print()
    print("Next steps:")
    print("1. Review the documentation in docs/")
    print("2. Check out example strategies in strategies/")
    print("3. Start building your own strategies!")
    print()

    return True


if __name__ == "__main__":
    success = asyncio.run(test_connection())
    sys.exit(0 if success else 1)
