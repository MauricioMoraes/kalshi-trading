# Kalshi Trading Infrastructure

A comprehensive, production-ready Python trading system for [Kalshi](https://kalshi.com) prediction markets with proper cost tracking (fees, slippage, taxes), reusable strategy framework, and robust infrastructure.

## Features

### 🎯 Core Infrastructure
- **Enhanced API Client**: Wraps official Kalshi SDK with retry logic, rate limiting, and connection pooling
- **Real-Time Data**: WebSocket client for live market data streaming
- **Data Models**: Structured representations of markets, orders, positions, and portfolio
- **Database Persistence**: SQLite storage for trades, positions, and portfolio snapshots

### 💰 Comprehensive Cost Tracking
- **Fee Calculator**: Tracks trading fees, withdrawal fees, deposit fees
- **Slippage Model**: Estimates and tracks bid-ask spread impact
- **Tax Tracker**: FIFO accounting, short/long-term gains, 2026 tax law modeling

### 📊 Trading Framework
- **Strategy Base Class**: Abstract framework for building reusable strategies
- **Position Management**: Automated position tracking with P&L calculations
- **Risk Management**: Multiple layers of risk limits and circuit breakers
- **Execution Engine**: Order execution with slippage tracking and quality analytics

### 📚 Documentation
- **Platform Overview**: Understanding Kalshi markets and mechanics
- **API Reference**: Complete API endpoint documentation
- **Fees & Costs**: Detailed breakdown of all trading costs
- **Trading Best Practices**: Risk management and execution strategies
- **Architecture**: System design and component interactions

## Quick Start

### Installation

```bash
# Clone repository
git clone <repository-url>
cd kalshi

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Or install as package
pip install -e .
```

### Configuration

1. **Copy configuration templates:**
```bash
cp config/config.yaml.example config/config.yaml
cp .env.example .env
```

2. **Get Kalshi API key:**
   - Log into [Kalshi](https://kalshi.com)
   - Navigate to Settings → API
   - Create new API key (save securely - shown only once!)

3. **Update config files:**
   - Edit `.env` with your API key
   - Edit `config/config.yaml` with your settings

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
    client = KalshiClient(
        api_key=config.get("api.key"),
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

    # Get markets
    markets = await client.get_markets(limit=10, status="open")

    for market_data in markets.get("markets", []):
        from kalshi_trading.models import Market
        market = Market.from_api_response(market_data)

        # Process market data
        await strategy.on_market_data(market)

    # Cleanup
    await client.close()

if __name__ == "__main__":
    asyncio.run(main())
```

## Project Structure

```
kalshi/
├── docs/                           # Documentation
│   ├── 01_kalshi_overview.md
│   ├── 02_api_reference.md
│   ├── 03_fees_and_costs.md
│   ├── 04_trading_best_practices.md
│   └── 05_architecture.md
├── kalshi_trading/                 # Main package
│   ├── client/                     # API client
│   ├── models/                     # Data models
│   ├── trading/                    # Trading logic
│   ├── costs/                      # Cost tracking
│   ├── data/                       # Data management
│   └── utils/                      # Utilities
├── strategies/                     # Example strategies
│   ├── example_momentum.py
│   └── example_value.py
├── config/                         # Configuration
│   └── config.yaml.example
├── requirements.txt                # Dependencies
└── README.md                       # This file
```

## Documentation

Comprehensive documentation is available in the `docs/` directory:

1. **[Kalshi Overview](docs/01_kalshi_overview.md)**: Platform overview, market types, key concepts
2. **[API Reference](docs/02_api_reference.md)**: API endpoints, authentication, rate limits
3. **[Fees and Costs](docs/03_fees_and_costs.md)**: Trading fees, slippage, tax implications
4. **[Trading Best Practices](docs/04_trading_best_practices.md)**: Risk management, execution strategies
5. **[Architecture](docs/05_architecture.md)**: System design, component interactions

## Key Concepts

### Cost Tracking

All costs are tracked automatically:
- **Trading Fees**: Currently 0% promotional (2026)
- **Slippage**: Bid-ask spread impact (dominant cost)
- **Withdrawal Fees**: $2 per withdrawal
- **Tax Implications**: FIFO accounting with 2026 tax law modeling

### Risk Management

Multiple layers of protection:
- Max position size (default: 10% of portfolio)
- Max total exposure (default: 80% of portfolio)
- Max market exposure (default: 30% of portfolio)
- Daily loss limits (default: 5% of portfolio)
- Circuit breakers (automatic stop after large losses)

### Strategy Framework

Build strategies by extending `KalshiStrategy`:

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
        # Handle new market data
        pass
```

## Example Strategies

### 1. Momentum Strategy (`strategies/example_momentum.py`)
- Identifies markets with recent price movement
- Enters when momentum is strong
- Exits on reversal or profit target

### 2. Value Strategy (`strategies/example_value.py`)
- Compares market price to estimated fair value
- Enters when market is mispriced
- Exits when price converges to fair value

## Critical Considerations

### 2026 Tax Law Changes

The "One Big Beautiful Bill Act" (2026) caps gambling loss deductions at 90% of gains. **It's unclear if Kalshi counts as gambling or financial derivatives**:

- **Financial Derivative Treatment** (best case): Full loss deductions
- **Gambling Treatment** (worst case): Only 90% of losses deductible

**⚠️ Consult a tax professional** for your specific situation.

### Cost Impact

**Slippage dominates trading costs**, not fees:
- Trading fees: 0% (2026 promotional)
- Slippage: 1-10%+ depending on market liquidity

Strategy profitability must overcome bid-ask spreads.

### Liquidity

Many Kalshi markets have limited liquidity:
- Wide spreads (5-15%)
- Thin orderbooks
- Large orders create significant slippage

**Filter for liquid markets** (volume > 5000, spread < 5%).

## Testing

```bash
# Run tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=kalshi_trading --cov-report=html

# Run specific test
pytest tests/test_client/test_api_client.py -v
```

## Security Best Practices

🔒 **Never commit API keys to version control**

- Use `.env` files (in `.gitignore`)
- Use environment variables
- Rotate keys periodically
- Use read-only keys when possible

## Development

### Code Style

```bash
# Format code
black kalshi_trading/

# Lint
flake8 kalshi_trading/

# Type check
mypy kalshi_trading/
```

### Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## Deployment Considerations

### Environment Stages

**Development**:
- Use demo API (`https://demo-api.kalshi.co`)
- Small position sizes
- Verbose logging

**Production**:
- Use production API (`https://api.elections.kalshi.com`)
- Real capital
- Structured logging
- Monitoring alerts

### Monitoring

Key metrics to monitor:
- Portfolio value (real-time)
- Daily P&L
- API error rate
- Execution slippage
- Open positions count

## Roadmap

- [ ] Backtesting framework (limited by data availability)
- [ ] Web dashboard for monitoring
- [ ] Advanced position sizing (volatility-based)
- [ ] Multi-strategy portfolio optimization
- [ ] Automated tax report generation
- [ ] Real-time performance analytics

## Resources

- **Kalshi**: https://kalshi.com
- **API Documentation**: https://trading-api.readme.io
- **Python SDK**: https://github.com/Kalshi/kalshi-python
- **Community**: https://discord.gg/kalshi (unofficial)

## Disclaimer

**⚠️ This software is for educational and research purposes only.**

- Trading prediction markets involves risk
- Past performance does not guarantee future results
- You can lose money trading
- Tax treatment is uncertain for 2026+
- Consult professionals before trading with real money
- This is NOT financial advice
- The authors assume NO liability for losses

## License

MIT License - see LICENSE file for details.

## Support

For questions, issues, or feature requests:
- Open an issue on GitHub
- Check documentation in `docs/`
- Review example strategies

## Acknowledgments

- [Kalshi](https://kalshi.com) for creating a CFTC-regulated prediction market exchange
- Official `kalshi-python-async` SDK
- The prediction markets research community

---

**Built with ❤️ for the Kalshi trading community**

Happy trading! 🚀
