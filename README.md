# Kalshi Trading Infrastructure

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub](https://img.shields.io/badge/GitHub-MauricioMoraes%2Fkalshi--trading-181717?logo=github)](https://github.com/MauricioMoraes/kalshi-trading)

A comprehensive, production-ready Python trading system for [Kalshi](https://kalshi.com) prediction markets with proper cost tracking (fees, slippage, taxes), reusable strategy framework, and robust infrastructure.

## 🎯 Features

### Core Infrastructure
- ✅ **Enhanced API Client**: Wraps official Kalshi SDK with retry logic, rate limiting, and connection pooling
- ✅ **Real-Time Data**: WebSocket client for live market data streaming with auto-reconnect
- ✅ **Data Models**: Structured representations of markets, orders, positions, and portfolio
- ✅ **Database Persistence**: SQLite storage for trades, positions, and portfolio snapshots

### 💰 Comprehensive Cost Tracking
- ✅ **Fee Calculator**: Tracks trading fees, withdrawal fees, deposit fees
- ✅ **Slippage Model**: Estimates and tracks bid-ask spread impact (the dominant cost)
- ✅ **Tax Tracker**: FIFO accounting with 2026 "One Big Beautiful Bill Act" modeling

### 📊 Trading Framework
- ✅ **Strategy Base Class**: Abstract framework for building reusable strategies
- ✅ **Position Management**: Automated position tracking with real-time P&L calculations
- ✅ **Risk Management**: Multiple layers of protection (position limits, exposure limits, circuit breakers)
- ✅ **Execution Engine**: Order execution with slippage tracking and quality analytics

### 📚 Comprehensive Documentation
- Platform overview and market mechanics
- Complete API reference with examples
- Detailed cost analysis with tax implications
- Trading best practices and risk management
- System architecture and design patterns

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone git@github.com:MauricioMoraes/kalshi-trading.git
cd kalshi-trading

# Install dependencies
pip install -r requirements.txt

# Configure credentials
cp .env.example .env
# Edit .env with your Kalshi API credentials

# Test connection
python scripts/test_connection_final.py
```

### Basic Usage

```python
import asyncio
from kalshi_trading import KalshiClient, Portfolio
from kalshi_trading.utils import setup_logging, Config
from strategies.example_momentum import MomentumStrategy

async def main():
    # Setup
    setup_logging(level="INFO")
    config = Config("config/config.yaml")

    # Initialize client
    import os
    key_id = os.getenv('KALSHI_API_KEY_ID')
    private_key = os.getenv('KALSHI_PRIVATE_KEY')

    client = KalshiClient(
        api_key=f"{key_id}:{private_key}",
        host=config.get("api.host")
    )

    # Create portfolio
    portfolio = Portfolio(initial_capital=10000)

    # Initialize strategy
    strategy = MomentumStrategy(
        client=client,
        portfolio=portfolio,
        momentum_threshold=0.05
    )

    # Run strategy...
    await strategy.start()

    # Cleanup
    await client.close()

asyncio.run(main())
```

## ✅ Verified API Testing

This infrastructure has been **successfully tested** on a Kalshi demo account (January 22, 2026):

### Test Results

| Endpoint | Status | Result |
|----------|--------|--------|
| **Authentication** | ✅ SUCCESS | Key ID + Private Key working |
| **GET /portfolio/balance** | ✅ 200 OK | Balance: $0.00, Payout: $0.00 |
| **GET /markets** | ✅ 200 OK | Found 5 open markets |
| **GET /portfolio/positions** | ✅ 200 OK | 0 open positions |

All authenticated endpoints working correctly with proper request signing.

[See full test results →](docs/06_getting_started.md#verified-api-functionality)

## 📁 Project Structure

```
kalshi-trading/
├── docs/                           # 📚 Comprehensive documentation
│   ├── 01_kalshi_overview.md      # Platform overview
│   ├── 02_api_reference.md        # API documentation
│   ├── 03_fees_and_costs.md       # Cost structure & tax
│   ├── 04_trading_best_practices.md # Risk management
│   ├── 05_architecture.md         # System design
│   └── 06_getting_started.md      # Quick start guide
├── kalshi_trading/                 # 🏗️ Core package
│   ├── client/                     # API client
│   │   ├── api_client.py          # Enhanced API wrapper
│   │   ├── rate_limiter.py        # Token bucket rate limiting
│   │   └── websocket_client.py    # Real-time streaming
│   ├── models/                     # Data models
│   │   ├── market.py              # Market data structures
│   │   ├── order.py               # Order & Fill models
│   │   ├── position.py            # Position tracking
│   │   └── portfolio.py           # Portfolio management
│   ├── trading/                    # Trading logic
│   │   ├── strategy_base.py       # Strategy framework
│   │   ├── execution.py           # Order execution
│   │   └── position_manager.py    # Position lifecycle
│   ├── costs/                      # Cost tracking
│   │   ├── fee_calculator.py      # Fee tracking
│   │   ├── slippage_model.py      # Slippage estimation
│   │   └── tax_tracker.py         # FIFO tax accounting
│   ├── data/                       # Data management
│   │   ├── storage.py             # SQLite persistence
│   │   └── market_data.py         # Data caching
│   └── utils/                      # Utilities
│       ├── config.py              # Configuration
│       ├── logging_config.py      # Logging setup
│       └── validation.py          # Input validation
├── strategies/                     # 📈 Example strategies
│   ├── example_momentum.py        # Momentum strategy
│   └── example_value.py           # Value strategy
├── scripts/                        # 🔧 Utility scripts
│   ├── test_connection_final.py   # Connection test
│   └── quick_start_demo.py        # Interactive demo
├── config/                         # ⚙️ Configuration
│   └── config.yaml.example        # Config template
├── .env.example                    # Environment template
├── requirements.txt                # Dependencies
└── README.md                       # This file
```

## 📖 Documentation

Comprehensive documentation is available in the `docs/` directory:

1. **[Getting Started](docs/06_getting_started.md)** - Installation and setup guide
2. **[Kalshi Overview](docs/01_kalshi_overview.md)** - Platform overview, market types, key concepts
3. **[API Reference](docs/02_api_reference.md)** - Complete API documentation with examples
4. **[Fees and Costs](docs/03_fees_and_costs.md)** - Trading fees, slippage, tax implications
5. **[Trading Best Practices](docs/04_trading_best_practices.md)** - Risk management and execution strategies
6. **[Architecture](docs/05_architecture.md)** - System design and component interactions

## 💡 Example Strategies

### 1. Momentum Strategy

Identifies markets with recent price movement and trades on momentum:

```python
from strategies.example_momentum import MomentumStrategy

strategy = MomentumStrategy(
    client=client,
    portfolio=portfolio,
    momentum_threshold=0.05,  # 5% price move
    profit_target_pct=0.10,   # 10% profit target
    stop_loss_pct=0.05        # 5% stop loss
)
```

### 2. Value Strategy

Compares market price to estimated fair value and trades mispricings:

```python
from strategies.example_value import ValueStrategy

strategy = ValueStrategy(
    client=client,
    portfolio=portfolio,
    min_edge=0.05  # Require 5% edge
)

# Set your probability estimates
strategy.set_fair_value("MARKET-TICKER", 0.65)  # 65% chance
```

### 3. Build Your Own

Extend the `KalshiStrategy` base class:

```python
from kalshi_trading.trading import KalshiStrategy

class MyStrategy(KalshiStrategy):
    async def should_enter(self, market):
        # Your entry logic
        return should_enter, side, signal_strength

    async def should_exit(self, position, market):
        # Your exit logic
        return should_exit

    async def on_market_data(self, market):
        # Handle new data
        pass
```

## ⚙️ Configuration

### Risk Limits (Configurable in `config/config.yaml`)

```yaml
trading:
  max_position_size_pct: 0.10      # Max 10% per position
  max_total_exposure_pct: 0.80     # Max 80% deployed
  max_market_exposure_pct: 0.30    # Max 30% per market
  max_daily_loss_pct: 0.05         # 5% daily loss limit
  max_weekly_loss_pct: 0.10        # 10% weekly loss limit
```

### Strategy Settings

```yaml
strategy:
  min_liquidity_volume: 5000       # Minimum volume to trade
  max_spread_pct: 0.05             # Max 5% spread
  kelly_fraction: 0.5              # Half-Kelly position sizing
```

## 💰 Cost Tracking

### Trading Fees (2026)
- **Maker fee**: $0.00 per contract (promotional)
- **Taker fee**: $0.00 per contract (promotional)
- **Withdrawal fee**: $2.00 per withdrawal

### Slippage (Dominant Cost!)
- **High liquidity**: 0.5-2% (tight spreads)
- **Medium liquidity**: 2-5%
- **Low liquidity**: 5-15%
- **Illiquid**: >15%

**Critical**: Slippage dominates costs, not fees. Strategy profitability must overcome bid-ask spreads.

### Tax Tracking (2026 Law)

The system tracks all trades with FIFO accounting and models the 2026 "One Big Beautiful Bill Act":

- **Caps gambling loss deductions at 90%** of gains
- **Unclear if Kalshi counts as gambling or financial derivatives**
- System tracks both scenarios for tax planning

**⚠️ Consult a tax professional** for your specific situation.

[Read detailed cost analysis →](docs/03_fees_and_costs.md)

## 🛡️ Risk Management

Multiple layers of protection:

### Position Limits
- Maximum position size (default: 10% of portfolio)
- Maximum market exposure (default: 30%)
- Maximum total exposure (default: 80%)

### Loss Limits
- Daily loss limits (default: 5%)
- Weekly loss limits (default: 10%)
- Automatic circuit breakers

### Trade-Level
- Stop-loss monitoring (manual implementation)
- Take-profit targets
- Position sizing (fixed fraction, Kelly criterion)

[Read best practices →](docs/04_trading_best_practices.md)

## 🔒 Security

**Critical**: Never commit API keys to version control!

✅ **Protected by `.gitignore`**:
- `.env` (your credentials)
- `config/config.yaml` (your settings)
- `*.key`, `*.pem` (private keys)
- Database files
- Log files

✅ **Security Best Practices**:
- Use environment variables for credentials
- Rotate API keys periodically
- Use read-only keys for monitoring
- Enable IP whitelisting (if available)
- Keep detailed audit logs

## 🧪 Testing

Run the test suite:

```bash
# Test connection
python scripts/test_connection_final.py

# Run comprehensive demo
python scripts/quick_start_demo.py

# Direct API test
python scripts/test_api_direct.py
```

## 📊 Demo vs Production

### Demo Account
- **Host**: `https://demo-api.kalshi.co`
- **Markets**: Test markets (e.g., "1+1=2")
- **Balance**: $0 (request demo funds from Kalshi)
- **Trading**: Simulated (no real money)

### Production Account
- **Host**: `https://api.elections.kalshi.com`
- **Markets**: Real prediction markets
- **Balance**: Your real funds
- **Trading**: Real money at risk

**Start with demo, thoroughly test, then graduate to production.**

## 🚧 Roadmap

- [ ] Backtesting framework (limited by data availability)
- [ ] Web dashboard for monitoring
- [ ] Advanced position sizing (volatility-based)
- [ ] Multi-strategy portfolio optimization
- [ ] Automated tax report generation (1099-compatible)
- [ ] Real-time performance analytics
- [ ] Telegram/Discord alerts
- [ ] Paper trading mode

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

**This software is for educational and research purposes only.**

- Trading prediction markets involves risk
- You can lose money trading
- Past performance does not guarantee future results
- Tax treatment is uncertain for 2026+
- This is NOT financial advice
- Consult professionals before trading with real money
- The authors assume NO liability for losses

## 📚 Resources

- **Kalshi Platform**: https://kalshi.com
- **API Documentation**: https://trading-api.readme.io
- **Python SDK**: https://github.com/Kalshi/kalshi-python
- **Community**: https://discord.gg/kalshi (unofficial)
- **Learn**: https://kalshi.com/learn

## 🙏 Acknowledgments

- [Kalshi](https://kalshi.com) for creating the first CFTC-regulated prediction market exchange
- Official `kalshi-python-async` SDK
- The prediction markets research community

## 📬 Support

- **Issues**: [GitHub Issues](https://github.com/MauricioMoraes/kalshi-trading/issues)
- **Documentation**: See `docs/` folder
- **Kalshi Support**: support@kalshi.com

---

**Built with ❤️ for the Kalshi trading community**

⭐ Star this repo if you find it helpful!

**Ready to trade?** [Get started →](docs/06_getting_started.md)
