# System Architecture

## Overview

This document describes the architecture of the Kalshi trading infrastructure, including component design, data flow, and integration patterns.

## Architecture Principles

1. **Modularity**: Each component has a single responsibility
2. **Reusability**: Strategies built on common framework
3. **Testability**: Components can be tested in isolation
4. **Observability**: Comprehensive logging and monitoring
5. **Safety**: Multiple layers of risk management
6. **Cost Awareness**: Every trade tracked for costs

## System Components

```
┌─────────────────────────────────────────────────────────────┐
│                        User / Strategy                       │
└─────────────────────┬───────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────┐
│                    Trading Framework                         │
│  ┌────────────────┐  ┌────────────────┐  ┌───────────────┐ │
│  │ Strategy Base  │  │ Position Mgr   │  │ Risk Mgr      │ │
│  └────────────────┘  └────────────────┘  └───────────────┘ │
└─────────────────────┬───────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────┐
│                   Execution Layer                            │
│  ┌────────────────┐  ┌────────────────┐  ┌───────────────┐ │
│  │ Order Manager  │  │ Slippage Model │  │ Fee Calc      │ │
│  └────────────────┘  └────────────────┘  └───────────────┘ │
└─────────────────────┬───────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────┐
│                     API Client Layer                         │
│  ┌────────────────┐  ┌────────────────┐  ┌───────────────┐ │
│  │ REST Client    │  │ WebSocket      │  │ Rate Limiter  │ │
│  └────────────────┘  └────────────────┘  └───────────────┘ │
└─────────────────────┬───────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────┐
│                      Kalshi API                              │
└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│                     Data & Storage                           │
│  ┌────────────────┐  ┌────────────────┐  ┌───────────────┐  │
│  │ Market Data    │  │ Trade History  │  │ Tax Tracker   │  │
│  └────────────────┘  └────────────────┘  └───────────────┘  │
└──────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. API Client Layer (`kalshi_trading/client/`)

#### Purpose
Wrapper around official Kalshi SDK with enhanced features.

#### Components

**`api_client.py`**:
- Wraps `kalshi-python-async` SDK
- Adds retry logic with exponential backoff
- Tracks rate limits
- Connection pooling
- Request/response logging

```python
class KalshiClient:
    def __init__(self, api_key, host, max_retries=3):
        self.api = KalshiAPI(api_key=api_key, host=host)
        self.rate_limiter = RateLimiter()
        self.max_retries = max_retries

    async def get_markets(self, **kwargs):
        """Get markets with retry and rate limiting"""
        await self.rate_limiter.acquire()

        for attempt in range(self.max_retries):
            try:
                return await self.api.get_markets(**kwargs)
            except RetryableError as e:
                if attempt == self.max_retries - 1:
                    raise
                await asyncio.sleep(2 ** attempt)
```

**`websocket_client.py`**:
- WebSocket connection management
- Automatic reconnection with backoff
- Heartbeat (ping/pong) handling
- Subscription management
- Message routing to handlers

**`rate_limiter.py`**:
- Token bucket algorithm
- Per-endpoint limits (if different)
- Proactive throttling
- Rate limit header tracking

### 2. Models Layer (`kalshi_trading/models/`)

#### Purpose
Data structures for markets, orders, positions, portfolio.

#### Components

**`market.py`**:
```python
@dataclass
class Market:
    ticker: str
    title: str
    status: str  # open, closed, settled
    close_time: datetime
    expiration_time: datetime
    category: str
    volume: int
    open_interest: int
    last_price: int  # in cents
    yes_bid: int
    yes_ask: int
    no_bid: int
    no_ask: int

    @property
    def spread(self) -> float:
        """Calculate bid-ask spread"""
        return (self.yes_ask - self.yes_bid) / 100.0

    @property
    def mid_price(self) -> float:
        """Calculate mid-price"""
        return (self.yes_bid + self.yes_ask) / 200.0

    def is_liquid(self, min_volume=5000, max_spread_pct=0.05) -> bool:
        """Check if market meets liquidity criteria"""
        return (self.volume >= min_volume and
                self.spread / (self.yes_ask / 100.0) <= max_spread_pct)
```

**`order.py`**:
```python
@dataclass
class Order:
    order_id: str
    ticker: str
    action: str  # buy, sell
    side: str  # yes, no
    count: int
    order_type: str  # market, limit
    yes_price: Optional[int]
    no_price: Optional[int]
    status: str  # pending, resting, filled, cancelled
    filled_count: int
    created_at: datetime
    updated_at: datetime
```

**`position.py`**:
```python
@dataclass
class Position:
    position_id: str
    ticker: str
    side: str  # yes, no
    quantity: int
    entry_price: float
    entry_cost: float
    entry_time: datetime
    current_price: float
    unrealized_pnl: float
    market: Market

    def calculate_pnl(self, current_price: float) -> float:
        """Calculate current P&L"""
        if self.side == "yes":
            return (current_price - self.entry_price) * self.quantity
        else:
            return (self.entry_price - current_price) * self.quantity
```

**`portfolio.py`**:
```python
class Portfolio:
    def __init__(self, initial_capital: float):
        self.initial_capital = initial_capital
        self.cash_balance = initial_capital
        self.positions: Dict[str, Position] = {}
        self.realized_pnl = 0.0

    @property
    def total_value(self) -> float:
        """Total portfolio value"""
        unrealized = sum(p.unrealized_pnl for p in self.positions.values())
        return self.cash_balance + unrealized

    @property
    def total_return(self) -> float:
        """Total return percentage"""
        return (self.total_value - self.initial_capital) / self.initial_capital

    def get_exposure(self) -> float:
        """Total capital deployed"""
        return sum(p.entry_cost for p in self.positions.values())
```

### 3. Trading Layer (`kalshi_trading/trading/`)

#### Purpose
Core trading logic, strategy framework, position management.

#### Components

**`strategy_base.py`**:
```python
class KalshiStrategy(ABC):
    """Abstract base class for all strategies"""

    def __init__(self, client: KalshiClient, portfolio: Portfolio):
        self.client = client
        self.portfolio = portfolio
        self.position_manager = PositionManager(portfolio)
        self.risk_manager = RiskManager(portfolio)

    @abstractmethod
    async def on_market_data(self, market: Market):
        """Called when new market data arrives"""
        pass

    @abstractmethod
    def should_enter(self, market: Market) -> Tuple[bool, str, float]:
        """
        Determine if should enter position.

        Returns:
            (should_enter, side, signal_strength)
        """
        pass

    @abstractmethod
    def should_exit(self, position: Position) -> bool:
        """Determine if should exit position"""
        pass

    def calculate_position_size(self, signal_strength: float) -> int:
        """Calculate position size based on signal"""
        # Default implementation using fixed fraction
        max_risk = self.portfolio.cash_balance * 0.02
        return int(max_risk / signal_strength)

    async def execute_trade(self, ticker: str, side: str, quantity: int):
        """Execute trade with cost tracking"""
        # Implemented by execution module
        pass
```

**`execution.py`**:
```python
class ExecutionEngine:
    """Handles order execution with slippage tracking"""

    def __init__(self, client: KalshiClient, slippage_model: SlippageModel):
        self.client = client
        self.slippage_model = slippage_model

    async def execute_market_order(self, ticker: str, action: str,
                                    side: str, quantity: int) -> ExecutionResult:
        """Execute market order and track costs"""
        # Get current market price
        market = await self.client.get_market(ticker)
        expected_price = market.mid_price

        # Execute order
        order = await self.client.create_order(
            ticker=ticker,
            action=action,
            side=side,
            count=quantity,
            type="market"
        )

        # Wait for fill
        fill = await self.wait_for_fill(order.order_id)

        # Calculate slippage
        actual_price = fill.yes_price / 100.0
        slippage = actual_price - expected_price

        return ExecutionResult(
            order_id=order.order_id,
            fill_id=fill.fill_id,
            expected_price=expected_price,
            actual_price=actual_price,
            slippage=slippage,
            total_slippage=slippage * quantity
        )
```

**`position_manager.py`**:
```python
class PositionManager:
    """Manages open positions"""

    def __init__(self, portfolio: Portfolio):
        self.portfolio = portfolio

    def open_position(self, execution_result: ExecutionResult, market: Market):
        """Record new position"""
        position = Position(
            position_id=str(uuid.uuid4()),
            ticker=execution_result.ticker,
            side=execution_result.side,
            quantity=execution_result.quantity,
            entry_price=execution_result.actual_price,
            entry_cost=execution_result.actual_price * execution_result.quantity,
            entry_time=datetime.now(),
            current_price=execution_result.actual_price,
            unrealized_pnl=0.0,
            market=market
        )

        self.portfolio.positions[position.ticker] = position
        self.portfolio.cash_balance -= position.entry_cost

    def close_position(self, ticker: str, exit_price: float):
        """Close position and realize P&L"""
        position = self.portfolio.positions[ticker]
        pnl = position.calculate_pnl(exit_price)

        self.portfolio.cash_balance += position.entry_cost + pnl
        self.portfolio.realized_pnl += pnl

        del self.portfolio.positions[ticker]

    def update_positions(self, market_data: Dict[str, Market]):
        """Update all positions with current prices"""
        for ticker, position in self.portfolio.positions.items():
            if ticker in market_data:
                market = market_data[ticker]
                if position.side == "yes":
                    position.current_price = market.yes_bid / 100.0
                else:
                    position.current_price = market.no_bid / 100.0

                position.unrealized_pnl = position.calculate_pnl(
                    position.current_price
                )
```

### 4. Costs Layer (`kalshi_trading/costs/`)

#### Purpose
Track all trading costs: fees, slippage, taxes.

#### Components

**`fee_calculator.py`**:
```python
class FeeCalculator:
    """Calculate trading fees"""

    def __init__(self, maker_fee=0.0, taker_fee=0.0):
        # 2026 promotional: both 0
        self.maker_fee = maker_fee
        self.taker_fee = taker_fee

    def calculate_fee(self, quantity: int, is_maker: bool) -> float:
        """Calculate fee for trade"""
        fee_per_contract = self.maker_fee if is_maker else self.taker_fee
        return quantity * fee_per_contract
```

**`slippage_model.py`**:
```python
class SlippageModel:
    """Model and track slippage"""

    def estimate_slippage(self, market: Market, quantity: int,
                          action: str) -> float:
        """Estimate slippage for market order"""
        # Simple model: half spread for small orders
        if quantity < market.open_interest * 0.01:
            return market.spread / 2

        # Larger orders: walk through orderbook
        orderbook = self.get_orderbook(market.ticker)
        return self.calculate_orderbook_impact(orderbook, quantity, action)

    def record_slippage(self, expected: float, actual: float,
                        quantity: int) -> SlippageRecord:
        """Record actual slippage"""
        return SlippageRecord(
            expected_price=expected,
            actual_price=actual,
            slippage_per_contract=actual - expected,
            total_slippage=(actual - expected) * quantity,
            quantity=quantity,
            timestamp=datetime.now()
        )
```

**`tax_tracker.py`**:
```python
class TaxTracker:
    """Track trades for tax reporting"""

    def __init__(self):
        self.tax_lots: List[TaxLot] = []
        self.realized_gains: List[RealizedGain] = []

    def open_lot(self, ticker: str, quantity: int, cost_basis: float):
        """Record new tax lot (FIFO)"""
        lot = TaxLot(
            lot_id=str(uuid.uuid4()),
            ticker=ticker,
            quantity=quantity,
            cost_basis=cost_basis,
            open_date=datetime.now(),
            close_date=None
        )
        self.tax_lots.append(lot)

    def close_lots(self, ticker: str, quantity: int, proceeds: float):
        """Close lots FIFO and calculate gains"""
        remaining = quantity

        # FIFO: close oldest lots first
        for lot in [l for l in self.tax_lots if l.ticker == ticker and not l.close_date]:
            if remaining <= 0:
                break

            close_qty = min(lot.quantity, remaining)
            close_proceeds = (close_qty / quantity) * proceeds
            close_cost = (close_qty / lot.quantity) * lot.cost_basis

            gain = RealizedGain(
                ticker=ticker,
                quantity=close_qty,
                cost_basis=close_cost,
                proceeds=close_proceeds,
                gain=close_proceeds - close_cost,
                open_date=lot.open_date,
                close_date=datetime.now(),
                holding_period=(datetime.now() - lot.open_date).days
            )

            self.realized_gains.append(gain)

            lot.quantity -= close_qty
            remaining -= close_qty

    def generate_tax_report(self, year: int) -> TaxReport:
        """Generate annual tax report"""
        year_gains = [g for g in self.realized_gains
                      if g.close_date.year == year]

        short_term = [g for g in year_gains if g.holding_period < 365]
        long_term = [g for g in year_gains if g.holding_period >= 365]

        return TaxReport(
            year=year,
            short_term_gains=sum(g.gain for g in short_term if g.gain > 0),
            short_term_losses=sum(g.gain for g in short_term if g.gain < 0),
            long_term_gains=sum(g.gain for g in long_term if g.gain > 0),
            long_term_losses=sum(g.gain for g in long_term if g.gain < 0),
            total_trades=len(year_gains)
        )
```

### 5. Data Layer (`kalshi_trading/data/`)

#### Purpose
Data persistence, market data management.

#### Components

**`storage.py`**:
```python
class DatabaseManager:
    """SQLite database for persistence"""

    def __init__(self, db_path: str):
        self.engine = create_engine(f'sqlite:///{db_path}')
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def save_trade(self, trade: Trade):
        """Save trade to database"""
        session = self.Session()
        session.add(trade)
        session.commit()
        session.close()

    def get_trades(self, start_date: datetime, end_date: datetime) -> List[Trade]:
        """Retrieve trades in date range"""
        session = self.Session()
        trades = session.query(Trade).filter(
            Trade.timestamp.between(start_date, end_date)
        ).all()
        session.close()
        return trades
```

**Database Schema**:
```sql
-- Trades table
CREATE TABLE trades (
    trade_id TEXT PRIMARY KEY,
    timestamp DATETIME,
    ticker TEXT,
    action TEXT,
    side TEXT,
    quantity INTEGER,
    expected_price REAL,
    execution_price REAL,
    slippage REAL,
    fees REAL,
    total_cost REAL
);

-- Positions table
CREATE TABLE positions (
    position_id TEXT PRIMARY KEY,
    ticker TEXT,
    side TEXT,
    quantity INTEGER,
    entry_price REAL,
    entry_date DATETIME,
    exit_price REAL,
    exit_date DATETIME,
    realized_pnl REAL,
    holding_period_days INTEGER
);

-- Tax lots table
CREATE TABLE tax_lots (
    lot_id TEXT PRIMARY KEY,
    ticker TEXT,
    quantity INTEGER,
    cost_basis REAL,
    open_date DATETIME,
    close_date DATETIME
);

-- Portfolio snapshots table
CREATE TABLE portfolio_snapshots (
    snapshot_id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME,
    cash_balance REAL,
    positions_value REAL,
    total_value REAL,
    realized_pnl REAL,
    unrealized_pnl REAL
);
```

### 6. Utils Layer (`kalshi_trading/utils/`)

#### Purpose
Configuration, logging, validation.

#### Components

**`config.py`**:
```python
class Config:
    """Configuration management"""

    def __init__(self, config_path: str):
        with open(config_path) as f:
            self.config = yaml.safe_load(f)

    def get(self, key: str, default=None):
        """Get configuration value"""
        keys = key.split('.')
        value = self.config
        for k in keys:
            value = value.get(k)
            if value is None:
                return default
        return value
```

**`logging_config.py`**:
```python
def setup_logging(log_dir: str, level: str = "INFO"):
    """Configure logging"""
    logger.add(
        f"{log_dir}/trading_{{time}}.log",
        rotation="1 day",
        retention="30 days",
        level=level,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
    )

    logger.add(
        f"{log_dir}/errors_{{time}}.log",
        rotation="1 day",
        retention="90 days",
        level="ERROR"
    )
```

## Data Flow

### Trade Execution Flow

```
1. Strategy generates signal
   ↓
2. Position size calculated
   ↓
3. Risk manager checks limits
   ↓
4. Execution engine submits order
   ↓
5. API client sends to Kalshi
   ↓
6. Order filled
   ↓
7. Slippage calculated and recorded
   ↓
8. Position manager updates portfolio
   ↓
9. Tax tracker records lot
   ↓
10. Database persists trade
```

### Market Data Flow

```
WebSocket receives update
   ↓
Parse market data
   ↓
Update internal market cache
   ↓
Notify subscribed strategies
   ↓
Strategy processes data
   ↓
Generate signals if applicable
```

## Error Handling Strategy

### Layers of Protection

1. **Input Validation**: Check all inputs before processing
2. **API Error Handling**: Retry transient errors, fail fast on permanent errors
3. **Risk Limits**: Hard limits prevent oversized positions
4. **Circuit Breakers**: Stop trading after large losses
5. **Graceful Degradation**: Continue with reduced functionality if subsystems fail

### Example Circuit Breaker

```python
class CircuitBreaker:
    def __init__(self, max_daily_loss_pct: float):
        self.max_daily_loss_pct = max_daily_loss_pct
        self.daily_start_value = None
        self.is_open = False

    def check(self, current_value: float):
        """Check if circuit breaker should trip"""
        if self.daily_start_value is None:
            self.daily_start_value = current_value
            return False

        loss_pct = (self.daily_start_value - current_value) / self.daily_start_value

        if loss_pct >= self.max_daily_loss_pct:
            self.is_open = True
            logger.critical(f"Circuit breaker tripped: {loss_pct:.2%} daily loss")
            return True

        return False
```

## Deployment Considerations

### Environment Setup

**Development**:
- Use demo API
- Small position sizes
- Verbose logging

**Production**:
- Use production API
- Real capital
- Structured logging
- Monitoring alerts

### Configuration Management

```yaml
# config/config.yaml
environment: production

api:
  host: https://api.elections.kalshi.com
  rate_limit: 10
  timeout: 30

trading:
  max_position_size_pct: 0.10
  max_total_exposure_pct: 0.80
  max_daily_loss_pct: 0.05

strategy:
  min_liquidity_volume: 5000
  max_spread_pct: 0.05
  position_size_method: kelly
  kelly_fraction: 0.5

logging:
  level: INFO
  directory: ./logs
```

### Monitoring & Alerts

**Key Metrics to Monitor**:
- Portfolio value (real-time)
- Open positions count
- Daily P&L
- API error rate
- Execution latency
- Slippage (actual vs. expected)

**Alert Conditions**:
- Daily loss exceeds threshold
- API errors spike
- Position stuck (no fill)
- Unusual slippage
- WebSocket disconnection

## Testing Strategy

### Unit Tests
- Test each component in isolation
- Mock external dependencies
- Verify calculations (P&L, fees, slippage)

### Integration Tests
- Test component interactions
- Use demo API
- Verify end-to-end flows

### Simulation Tests
- Historical market data replay
- Strategy backtesting (limited by data availability)
- Cost impact analysis

## Security Considerations

1. **API Key Management**: Never commit keys, use environment variables
2. **Input Validation**: Sanitize all inputs
3. **Rate Limiting**: Respect API limits
4. **Error Information**: Don't expose sensitive data in error messages
5. **Logging**: Sanitize logs (no API keys, PII)

## Summary

The architecture provides:
- Clear separation of concerns
- Reusable components
- Comprehensive cost tracking
- Multiple risk management layers
- Observability and monitoring
- Extensibility for new strategies

**Next Steps**:
- Implement core infrastructure
- Create example strategies
- Test thoroughly before live trading
