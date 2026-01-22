# Getting Started with Kalshi Trading Infrastructure

## Quick Start Guide

This guide will get you up and running with the Kalshi trading infrastructure in under 10 minutes.

## Prerequisites

- Python 3.9 or higher
- Kalshi account (demo or production)
- API credentials from Kalshi

## Installation

### 1. Clone the Repository

```bash
git clone git@github.com:MauricioMoraes/kalshi-trading.git
cd kalshi-trading
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Credentials

#### Option A: Using Environment Variables (Recommended)

Copy the example file and edit it:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```bash
KALSHI_API_KEY_ID=your-key-id-here
KALSHI_PRIVATE_KEY="-----BEGIN RSA PRIVATE KEY-----
Your private key here
-----END RSA PRIVATE KEY-----"
KALSHI_API_HOST=https://demo-api.kalshi.co  # or production
```

#### Option B: Using Configuration File

```bash
cp config/config.yaml.example config/config.yaml
```

Edit `config/config.yaml` with your settings.

### 4. Test Connection

Run the connection test:

```bash
python scripts/test_connection_final.py
```

Expected output:
```
✅ SUCCESS!

💰 Balance: $X,XXX.XX
💼 Potential payout: $X,XXX.XX
📊 Total value: $X,XXX.XX
```

## Verified API Functionality

The infrastructure has been tested and verified on a Kalshi demo account:

### ✅ Successfully Tested Endpoints

1. **Authentication** ✅
   - Key ID + Private Key authentication working
   - Request signing implemented correctly

2. **Portfolio Balance** ✅
   - Endpoint: `GET /portfolio/balance`
   - Successfully retrieved account balance
   - Response: `{"balance": 0, "payout": 0}`

3. **Get Markets** ✅
   - Endpoint: `GET /markets`
   - Successfully retrieved open markets
   - Found 5 test markets on demo exchange

4. **Get Positions** ✅
   - Endpoint: `GET /portfolio/positions`
   - Successfully retrieved positions
   - Confirmed no open positions

### Demo Account Test Results

**Date Tested**: January 22, 2026

**Test Results**:
```
🚀 Kalshi Demo Account Connection Test
======================================================================

📋 Configuration:
   Key ID: 7e4b3a04-b91e-4b24-838d-bc16ac1a1dc3
   Host: https://demo-api.kalshi.co
   Private key: ✅ Loaded

🔐 Creating authentication...
   ✅ Authentication handler created

1️⃣  Testing: Get Balance (authenticated endpoint)
   Status: 200
   ✅ SUCCESS!

   💰 Balance: $0.00
   💼 Potential payout: $0.00
   📊 Total value: $0.00

2️⃣  Testing: Get Markets
   ✅ Found 5 open markets

   Sample markets:
   1. KXQUICKSETTLE-26JAN22H1400-3
      Will 1+1 equal 3 on Jan 22 at 14:00?
      Price: $0.00/$0.00
      Volume: 0

   2. KXQUICKSETTLE-26JAN22H1400-2
      Will 1+1 equal 2 on Jan 22 at 14:00?
      Price: $0.00/$0.00
      Volume: 0

3️⃣  Testing: Get Positions
   ✅ Open positions: 0
   📭 No open positions

======================================================================
✅ All tests passed! Your Kalshi demo account is working!
======================================================================
```

## First Steps After Installation

### 1. Run the Quick Start Demo

```bash
python scripts/quick_start_demo.py
```

This will:
- Connect to your Kalshi account
- Show your balance
- List available markets
- Analyze market liquidity
- Display your positions

### 2. Read the Documentation

Essential documentation:

1. **[Kalshi Overview](01_kalshi_overview.md)** - Understanding the platform
2. **[API Reference](02_api_reference.md)** - Complete API documentation
3. **[Fees and Costs](03_fees_and_costs.md)** - Cost structure and tax implications
4. **[Trading Best Practices](04_trading_best_practices.md)** - Risk management
5. **[Architecture](05_architecture.md)** - System design

### 3. Explore Example Strategies

Review the example strategies to understand the framework:

```python
# Momentum strategy
from strategies.example_momentum import MomentumStrategy

# Value strategy
from strategies.example_value import ValueStrategy
```

### 4. Build Your First Strategy

Create a new strategy by extending `KalshiStrategy`:

```python
from kalshi_trading.trading import KalshiStrategy
from kalshi_trading.models import Market, Position
from typing import Tuple, Optional

class MyFirstStrategy(KalshiStrategy):
    """My first trading strategy."""

    async def should_enter(self, market: Market) -> Tuple[bool, Optional[str], float]:
        """Determine if should enter position."""
        # Check liquidity
        if not market.is_liquid():
            return False, None, 0.0

        # Simple example: buy yes if price < 30%
        if market.mid_price < 0.30:
            return True, "yes", 0.5

        # Buy no if price > 70%
        if market.mid_price > 0.70:
            return True, "no", 0.5

        return False, None, 0.0

    async def should_exit(self, position: Position, market: Market) -> bool:
        """Determine if should exit position."""
        # Take profit at 15%
        if position.pnl_percentage >= 15:
            return True

        # Stop loss at 10%
        if position.pnl_percentage <= -10:
            return True

        return False

    async def on_market_data(self, market: Market):
        """Handle new market data."""
        # Check existing positions
        if self.portfolio.has_position(market.ticker):
            position = self.portfolio.get_position(market.ticker)
            if position and await self.should_exit(position, market):
                print(f"Exit signal: {market.ticker}")
        else:
            # Check entry signals
            should_enter, side, strength = await self.should_enter(market)
            if should_enter:
                print(f"Entry signal: {market.ticker} {side} (strength: {strength})")
```

## Usage Examples

### Basic Market Data Retrieval

```python
import asyncio
from kalshi_trading import KalshiClient
from kalshi_trading.utils import Config, setup_logging

async def get_markets():
    setup_logging()
    config = Config("config/config.yaml")

    # Load credentials from environment
    import os
    key_id = os.getenv('KALSHI_API_KEY_ID')
    private_key = os.getenv('KALSHI_PRIVATE_KEY')

    client = KalshiClient(
        api_key=f"{key_id}:{private_key}",
        host=config.get("api.host")
    )

    # Get markets
    markets_data = await client.get_markets(limit=10, status="open")
    print(f"Found {len(markets_data.get('markets', []))} markets")

    await client.close()

asyncio.run(get_markets())
```

### Running a Strategy

```python
import asyncio
from kalshi_trading import KalshiClient, Portfolio
from kalshi_trading.utils import Config, setup_logging
from strategies.example_momentum import MomentumStrategy

async def run_strategy():
    setup_logging()
    config = Config("config/config.yaml")

    # Load credentials
    import os
    key_id = os.getenv('KALSHI_API_KEY_ID')
    private_key = os.getenv('KALSHI_PRIVATE_KEY')

    # Initialize
    client = KalshiClient(
        api_key=f"{key_id}:{private_key}",
        host=config.get("api.host")
    )

    portfolio = Portfolio(initial_capital=10000)

    # Create strategy
    strategy = MomentumStrategy(
        client=client,
        portfolio=portfolio,
        momentum_threshold=0.05
    )

    await strategy.start()

    # Get markets and process
    markets_data = await client.get_markets(limit=50, status="open")

    for market_data in markets_data.get("markets", []):
        from kalshi_trading.models import Market
        market = Market.from_api_response(market_data)
        await strategy.on_market_data(market)

    await client.close()

asyncio.run(run_strategy())
```

## Configuration

### Environment Variables

The system uses these environment variables (set in `.env`):

- `KALSHI_API_KEY_ID` - Your API key ID
- `KALSHI_PRIVATE_KEY` - Your RSA private key (PEM format)
- `KALSHI_API_HOST` - API endpoint (demo or production)
- `LOG_LEVEL` - Logging level (DEBUG, INFO, WARNING, ERROR)
- `INITIAL_CAPITAL` - Starting portfolio capital

### Configuration File

The `config/config.yaml` file controls:

- **API settings**: Rate limiting, timeout
- **Trading parameters**: Position limits, exposure limits
- **Risk management**: Daily loss limits, circuit breakers
- **Strategy settings**: Liquidity thresholds, Kelly fraction
- **Logging**: Level, directory, format

### Risk Limits (Defaults)

```yaml
trading:
  max_position_size_pct: 0.10        # 10% max per position
  max_total_exposure_pct: 0.80       # 80% max deployed
  max_market_exposure_pct: 0.30      # 30% max per market
  max_daily_loss_pct: 0.05           # 5% daily loss limit
  max_weekly_loss_pct: 0.10          # 10% weekly loss limit
```

## Troubleshooting

### Connection Issues

**Problem**: `401 Unauthorized` error

**Solution**: Check your credentials:
```bash
# Verify key ID
echo $KALSHI_API_KEY_ID

# Verify private key is loaded
python -c "import os; print('✅' if os.getenv('KALSHI_PRIVATE_KEY') else '❌')"
```

### Import Errors

**Problem**: `ModuleNotFoundError`

**Solution**: Install dependencies:
```bash
pip install -r requirements.txt
```

### Rate Limiting

**Problem**: `429 Too Many Requests`

**Solution**: The client automatically handles rate limiting with retry logic. If you see this error repeatedly, increase the delay in your code:

```python
client = KalshiClient(
    api_key=api_key,
    host=host,
    requests_per_second=5  # Reduce from default 10
)
```

## Demo Account Limitations

The Kalshi demo account has some limitations:

1. **Limited Markets**: Demo has test markets (like "1+1=2") rather than real markets
2. **Zero Balance**: Demo accounts start with $0 (contact Kalshi to add demo funds)
3. **No Real Trading**: Trades don't execute with real money
4. **Rate Limits**: Same rate limits as production

**To Get Demo Funds**:
- Email: support@kalshi.com
- Request: "Please add demo funds to my demo account"
- Provide: Your demo account email/key ID

## Production Deployment

When ready to deploy to production:

1. **Get Production Credentials**:
   - Generate production API key at https://kalshi.com/account/api
   - Save private key securely

2. **Update Configuration**:
   ```bash
   # In .env
   KALSHI_API_HOST=https://api.elections.kalshi.com
   ```

3. **Test Thoroughly**:
   - Start with small position sizes
   - Monitor closely for first week
   - Verify cost tracking is accurate

4. **Security Checklist**:
   - [ ] API keys stored securely (not in code)
   - [ ] `.env` file in `.gitignore`
   - [ ] Logs sanitized (no sensitive data)
   - [ ] Risk limits configured appropriately
   - [ ] Circuit breakers enabled

## Next Steps

1. ✅ Installation complete
2. ✅ Connection tested
3. ✅ Documentation read
4. ⏭️ Build your first strategy
5. ⏭️ Backtest on demo account
6. ⏭️ Deploy to production (when ready)

## Support

- **Documentation**: See `docs/` folder
- **Examples**: See `strategies/` folder
- **Issues**: https://github.com/MauricioMoraes/kalshi-trading/issues
- **Kalshi Support**: support@kalshi.com

## Additional Resources

- **Kalshi Website**: https://kalshi.com
- **API Docs**: https://trading-api.readme.io
- **Python SDK**: https://github.com/Kalshi/kalshi-python
- **Learn Trading**: https://kalshi.com/learn

---

**You're all set!** Start building your trading strategies. 🚀
