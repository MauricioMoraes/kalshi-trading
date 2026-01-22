#!/usr/bin/env python3
"""
Quick Start Demo - Kalshi Trading Infrastructure

This script demonstrates basic usage of the Kalshi trading system with your demo account.
It will:
1. Connect to Kalshi API
2. Get your account balance
3. Fetch open markets
4. Show liquid markets suitable for trading
5. Demonstrate position tracking
"""

import asyncio
import sys
import os
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from kalshi_trading import KalshiClient, Portfolio
from kalshi_trading.models import Market
from kalshi_trading.utils import setup_logging, Config
from kalshi_trading.data import MarketDataManager


async def main():
    """Run quick start demo."""
    print("\n" + "=" * 70)
    print("🚀 Kalshi Trading Infrastructure - Quick Start Demo")
    print("=" * 70 + "\n")

    # Setup
    setup_logging(level="INFO", log_to_file=False)
    config = Config("config/config.yaml")

    # Load API key
    key_path = config.get("api.key_path")
    with open(key_path, 'r') as f:
        api_key = f.read().strip()

    # Initialize client
    print("1️⃣  Initializing Kalshi API client...")
    client = KalshiClient(
        api_key=api_key,
        host=config.get("api.host"),
        requests_per_second=10
    )
    print("   ✅ Connected to Kalshi demo API\n")

    # Get account balance
    print("2️⃣  Fetching account balance...")
    balance_data = await client.get_balance()
    balance = balance_data.get("balance", 0) / 100
    payout = balance_data.get("payout", 0) / 100
    print(f"   💰 Available balance: ${balance:,.2f}")
    print(f"   💼 Potential payout: ${payout:,.2f}")
    print(f"   📊 Total value: ${balance + payout:,.2f}\n")

    # Initialize portfolio
    print("3️⃣  Initializing portfolio tracker...")
    portfolio = Portfolio(initial_capital=balance)
    print(f"   ✅ Portfolio created with ${balance:,.2f} capital\n")

    # Fetch markets
    print("4️⃣  Fetching open markets...")
    market_manager = MarketDataManager(client, cache_ttl_seconds=60)
    markets = await market_manager.get_markets(limit=50, status="open", use_cache=True)
    print(f"   ✅ Found {len(markets)} open markets\n")

    # Analyze liquidity
    print("5️⃣  Analyzing market liquidity...")
    liquid_markets = [m for m in markets if m.is_liquid(min_volume=5000, max_spread_pct=0.05)]
    medium_liquidity = [m for m in markets if m.is_liquid(min_volume=1000, max_spread_pct=0.10) and m not in liquid_markets]

    print(f"   🟢 High liquidity markets: {len(liquid_markets)}")
    print(f"   🟡 Medium liquidity markets: {len(medium_liquidity)}")
    print(f"   🔴 Low liquidity markets: {len(markets) - len(liquid_markets) - len(medium_liquidity)}\n")

    # Show top liquid markets
    if liquid_markets:
        print("6️⃣  Top liquid markets suitable for trading:\n")
        print("   " + "-" * 66)
        print(f"   {'Ticker':<25} {'Price':<10} {'Spread':<10} {'Volume':<15}")
        print("   " + "-" * 66)

        for market in liquid_markets[:10]:
            ticker_short = market.ticker[:24]
            price_str = f"${market.mid_price:.2f}"
            spread_str = f"{market.spread_pct:.1%}"
            volume_str = f"{market.volume:,}"

            print(f"   {ticker_short:<25} {price_str:<10} {spread_str:<10} {volume_str:<15}")

        print("   " + "-" * 66)
        print()

    # Show market categories
    print("7️⃣  Market categories distribution:\n")
    categories = {}
    for market in markets:
        category = market.category
        categories[category] = categories.get(category, 0) + 1

    for category, count in sorted(categories.items(), key=lambda x: x[1], reverse=True):
        bar = "█" * min(count // 2, 30)
        print(f"   {category:<20} {bar} ({count})")

    print()

    # Show example market details
    if liquid_markets:
        print("8️⃣  Example market details:\n")
        example = liquid_markets[0]
        print(f"   Ticker: {example.ticker}")
        print(f"   Title: {example.title}")
        print(f"   Category: {example.category}")
        print(f"   Status: {example.status}")
        print()
        print(f"   Pricing:")
        print(f"   • Bid: ${example.yes_bid / 100:.2f}")
        print(f"   • Ask: ${example.yes_ask / 100:.2f}")
        print(f"   • Mid: ${example.mid_price:.2f}")
        print(f"   • Spread: {example.spread_pct:.2%}")
        print(f"   • Implied probability: {example.implied_probability:.1%}")
        print()
        print(f"   Volume & Liquidity:")
        print(f"   • Volume: {example.volume:,} contracts")
        print(f"   • Open interest: {example.open_interest:,}")
        print(f"   • Last price: ${example.last_price / 100:.2f}")
        print()
        print(f"   Timing:")
        print(f"   • Close time: {example.close_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   • Expiration: {example.expiration_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print()

    # Check positions
    print("9️⃣  Checking your current positions...")
    positions_data = await client.get_positions()
    positions = positions_data.get("positions", [])

    if positions:
        print(f"   📈 You have {len(positions)} open position(s):\n")
        for pos in positions:
            ticker = pos.get("market_ticker")
            side = pos.get("side")
            quantity = pos.get("position")
            cost = pos.get("total_cost", 0) / 100
            print(f"   • {ticker}")
            print(f"     Side: {side.upper()}")
            print(f"     Quantity: {quantity} contracts")
            print(f"     Cost: ${cost:.2f}")
            print()
    else:
        print("   📭 No open positions\n")

    # Summary
    print("=" * 70)
    print("✅ Demo completed successfully!")
    print("=" * 70)
    print()
    print("📚 Next Steps:")
    print()
    print("1. Review documentation:")
    print("   • docs/01_kalshi_overview.md - Understanding Kalshi markets")
    print("   • docs/03_fees_and_costs.md - Cost structure and tax implications")
    print("   • docs/04_trading_best_practices.md - Risk management")
    print()
    print("2. Explore example strategies:")
    print("   • strategies/example_momentum.py - Momentum-based trading")
    print("   • strategies/example_value.py - Value/mispricing strategy")
    print()
    print("3. Build your own strategy:")
    print("   • Extend KalshiStrategy base class")
    print("   • Implement should_enter() and should_exit() methods")
    print("   • Add your probability estimation logic")
    print()
    print("4. Important reminders:")
    print("   ⚠️  This is a DEMO account - practice without risk")
    print("   ⚠️  Slippage is the dominant cost, not fees")
    print("   ⚠️  Always test thoroughly before using real money")
    print("   ⚠️  Review risk limits in config/config.yaml")
    print()

    # Cleanup
    await client.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
