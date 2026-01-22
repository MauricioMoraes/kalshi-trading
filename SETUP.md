# Setup Guide - Kalshi Trading Infrastructure

## Quick Setup (Demo Account)

Your demo account is already configured! Follow these steps to get started.

### 1. Install Dependencies

```bash
cd /home/mauricio/quant/kalshi

# Install Python dependencies
pip install -r requirements.txt
```

### 2. Verify Configuration

Your configuration files are already set up:

✅ **API Credentials**: `/home/mauricio/Downloads/demo-mint-pc.txt`
✅ **Environment**: `.env` configured for demo account
✅ **Config**: `config/config.yaml` configured for demo trading

### 3. Test Connection

Run the connection test to verify everything works:

```bash
python scripts/test_connection.py
```

This will:
- Connect to Kalshi demo API
- Get your account balance
- Fetch open markets
- Display your current positions

### 4. Run Quick Start Demo

Get familiar with the system:

```bash
python scripts/quick_start_demo.py
```

This comprehensive demo will:
- Show your account balance
- List all open markets
- Analyze market liquidity
- Display market categories
- Show example market details
- Check your positions

## What's Configured

### Environment Variables (`.env`)
```
KALSHI_API_KEY_PATH=/home/mauricio/Downloads/demo-mint-pc.txt
KALSHI_API_HOST=https://demo-api.kalshi.co
KALSHI_DB_PATH=kalshi_trading.db
LOG_LEVEL=INFO
INITIAL_CAPITAL=10000
```

### Configuration (`config/config.yaml`)
- **Environment**: Development (demo)
- **API Host**: Demo API endpoint
- **Risk Limits**: Conservative defaults
- **Position Sizing**: Fixed fraction method
- **Logging**: INFO level, console + file

### Risk Limits (defaults)
- Max position size: 10% of portfolio
- Max total exposure: 80% of portfolio
- Max daily loss: 5% of portfolio
- Circuit breaker: 10% portfolio loss

## Directory Structure

```
kalshi/
├── docs/                    # 📚 Comprehensive documentation
├── kalshi_trading/          # 🏗️ Core package
│   ├── client/             # API client with retry & rate limiting
│   ├── models/             # Market, Order, Position, Portfolio
│   ├── trading/            # Strategy framework & execution
│   ├── costs/              # Fee, slippage, tax tracking
│   ├── data/               # Database & caching
│   └── utils/              # Config, logging, validation
├── strategies/             # 📈 Example strategies
│   ├── example_momentum.py # Momentum-based strategy
│   └── example_value.py    # Value/mispricing strategy
├── scripts/                # 🔧 Utility scripts
│   ├── test_connection.py  # Test API connection
│   └── quick_start_demo.py # Interactive demo
├── config/                 # ⚙️ Configuration files
│   └── config.yaml        # Main config (already set up!)
├── .env                   # 🔐 Environment vars (already set up!)
└── logs/                  # 📝 Log files (created automatically)
```

## Next Steps

### 1. Read the Documentation

Start here to understand Kalshi and the system:

```bash
# Essential reading
docs/01_kalshi_overview.md          # What is Kalshi?
docs/03_fees_and_costs.md           # Cost structure
docs/04_trading_best_practices.md   # Risk management

# Technical details
docs/02_api_reference.md            # API documentation
docs/05_architecture.md             # System design
```

### 2. Explore Example Strategies

Review the example strategies to understand the framework:

- **`strategies/example_momentum.py`**: Momentum-based trading
- **`strategies/example_value.py`**: Value/mispricing strategy

### 3. Build Your Own Strategy

Create a new strategy by extending `KalshiStrategy`:

```python
from kalshi_trading.trading import KalshiStrategy
from kalshi_trading.models import Market, Position
from typing import Tuple, Optional

class MyStrategy(KalshiStrategy):
    """Your custom strategy."""

    async def should_enter(self, market: Market) -> Tuple[bool, Optional[str], float]:
        """Determine if should enter position."""
        # Your entry logic here
        should_enter = False
        side = None  # "yes" or "no"
        signal_strength = 0.0  # 0 to 1

        # Example: Simple threshold
        if market.is_liquid() and market.mid_price < 0.30:
            should_enter = True
            side = "yes"
            signal_strength = 0.5

        return should_enter, side, signal_strength

    async def should_exit(self, position: Position, market: Market) -> bool:
        """Determine if should exit position."""
        # Your exit logic here
        # Check profit target
        if position.pnl_percentage > 10:  # 10% profit
            return True

        # Check stop loss
        if position.pnl_percentage < -5:  # 5% loss
            return True

        return False

    async def on_market_data(self, market: Market):
        """Handle new market data."""
        # Check for entry/exit signals
        if self.portfolio.has_position(market.ticker):
            position = self.portfolio.get_position(market.ticker)
            if await self.should_exit(position, market):
                print(f"Exit signal for {market.ticker}")
        else:
            should_enter, side, strength = await self.should_enter(market)
            if should_enter:
                print(f"Entry signal: {market.ticker} {side} (strength: {strength})")
```

### 4. Run Your Strategy

```python
import asyncio
from kalshi_trading import KalshiClient, Portfolio
from kalshi_trading.utils import Config, setup_logging
from your_strategy import MyStrategy

async def main():
    # Setup
    setup_logging()
    config = Config("config/config.yaml")

    # Load API key
    with open(config.get("api.key_path"), 'r') as f:
        api_key = f.read().strip()

    # Initialize
    client = KalshiClient(api_key=api_key, host=config.get("api.host"))
    portfolio = Portfolio(initial_capital=10000)
    strategy = MyStrategy(client, portfolio)

    # Run strategy
    await strategy.start()

    # ... your trading loop ...

    await client.close()

asyncio.run(main())
```

## Important Reminders

### ✅ This is a Demo Account
- Practice without risk
- Virtual money only
- Perfect for testing strategies

### ⚠️ Before Live Trading
1. **Test thoroughly** on demo account
2. **Review all documentation** especially fees and costs
3. **Understand tax implications** (2026 law changes)
4. **Start small** when going live
5. **Monitor closely** for first few weeks

### 🔐 Security
- Your private key is in `/home/mauricio/Downloads/demo-mint-pc.txt`
- This is a demo key (safe to use)
- **NEVER** commit real API keys to git
- `.gitignore` is configured to protect credentials

### 💰 Cost Awareness
- **Trading fees**: 0% (2026 promotional)
- **Slippage**: 1-10% (dominant cost!)
- **Withdrawal fee**: $2 per withdrawal
- **Tax tracking**: Automatic FIFO accounting

### 📊 Risk Management
All risk limits are configurable in `config/config.yaml`:
- Position limits
- Exposure limits
- Daily loss limits
- Circuit breakers

## Troubleshooting

### Connection Issues

If you get connection errors:

```bash
# Check API key file exists
ls -l /home/mauricio/Downloads/demo-mint-pc.txt

# Check config is correct
cat config/config.yaml | grep -A 3 "api:"

# Test with verbose logging
python scripts/test_connection.py
```

### Import Errors

If you get import errors:

```bash
# Make sure you're in the right directory
cd /home/mauricio/quant/kalshi

# Install dependencies
pip install -r requirements.txt

# Or install as package
pip install -e .
```

### Permission Errors

If you get permission errors:

```bash
# Make scripts executable
chmod +x scripts/*.py

# Check file permissions
ls -l /home/mauricio/Downloads/demo-mint-pc.txt
```

## Resources

- **Kalshi Website**: https://kalshi.com
- **API Docs**: https://trading-api.readme.io
- **Python SDK**: https://github.com/Kalshi/kalshi-python
- **Local Docs**: `docs/` directory

## Support

For issues with this infrastructure:
1. Check documentation in `docs/`
2. Review example strategies
3. Check logs in `logs/` directory
4. Open GitHub issue (if applicable)

For Kalshi platform issues:
- Visit https://kalshi.com/support
- Email support@kalshi.com

---

**Happy Trading! 🚀**

Remember: This is a learning tool. Test thoroughly before using real money.
