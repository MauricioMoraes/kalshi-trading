# Trading Best Practices

## Overview

This document covers practical strategies and best practices for trading on Kalshi, focusing on risk management, execution, and common pitfalls.

## Market Selection

### Liquidity Assessment

**Key Metrics**:
1. **Volume**: Total contracts traded
2. **Open Interest**: Total open positions
3. **Bid-Ask Spread**: Difference between bid and ask prices
4. **Orderbook Depth**: Number of contracts at each price level

**Liquidity Tiers**:

**High Liquidity** (Best for algorithmic trading)
- Volume: >50,000 contracts/day
- Open interest: >20,000 contracts
- Spread: <2% of contract price
- Example: Major Fed rate decision markets

**Medium Liquidity** (Suitable with careful execution)
- Volume: 5,000-50,000 contracts/day
- Open interest: 2,000-20,000 contracts
- Spread: 2-5% of contract price
- Example: Popular election markets

**Low Liquidity** (Risky, avoid for algorithms)
- Volume: <5,000 contracts/day
- Open interest: <2,000 contracts
- Spread: >5% of contract price
- Example: Niche entertainment markets

**Illiquid** (Avoid or extreme caution)
- Volume: <500 contracts/day
- Open interest: <500 contracts
- Spread: >10% of contract price
- Example: Obscure weather markets

### Market Category Considerations

**Economic Events** (Generally Good)
- Predictable schedules
- High interest/liquidity
- Professional analysis available
- Risk: Surprises can be extreme

**Political Events** (Variable)
- High public interest
- Can be very liquid
- High volatility near elections
- Risk: Polling errors, unexpected events

**Weather** (Specialized Knowledge)
- Lower liquidity typically
- Requires meteorological knowledge
- Seasonal patterns
- Risk: Weather is inherently uncertain

**Sports/Entertainment** (Recreational)
- Variable liquidity
- Emotional/biased trading common
- Sharp bettors may dominate
- Risk: Information asymmetry

## Order Execution Strategies

### Order Types

#### Market Orders
**When to Use**:
- Need immediate execution
- Liquid market with tight spread
- Urgent position exit (risk management)

**Risks**:
- Pay the spread (worst price)
- Slippage on large orders
- No price protection

**Example**:
```python
# Good: Liquid market, small order
order = create_order(
    ticker="FEDRATE-DECISION",
    action="buy",
    side="yes",
    count=10,
    type="market"
)

# Bad: Illiquid market, large order
order = create_order(
    ticker="OBSCURE-MARKET",
    action="buy",
    side="yes",
    count=500,  # May walk through multiple levels
    type="market"
)
```

#### Limit Orders
**When to Use**:
- Can wait for better price
- Want to minimize slippage
- Trading illiquid markets
- Providing liquidity (maker fee advantage)

**Risks**:
- May not fill
- Miss opportunity while waiting
- Market may move away

**Example**:
```python
# Conservative: Inside the spread
current_bid = 0.60
current_ask = 0.62
order = create_order(
    ticker="MARKET-TICKER",
    action="buy",
    side="yes",
    count=50,
    type="limit",
    yes_price=61  # Between bid and ask
)

# Aggressive: Join the queue
order = create_order(
    ticker="MARKET-TICKER",
    action="buy",
    side="yes",
    count=50,
    type="limit",
    yes_price=62  # Match current ask
)
```

### Execution Patterns

#### Iceberg Orders (Manual Implementation)
Break large orders into smaller pieces:

```python
def iceberg_order(ticker, side, total_count, slice_size):
    """Execute large order in smaller slices"""
    remaining = total_count
    filled = 0

    while remaining > 0:
        current_slice = min(slice_size, remaining)

        order = create_order(
            ticker=ticker,
            action="buy",
            side=side,
            count=current_slice,
            type="limit",
            yes_price=get_current_ask(ticker)
        )

        # Wait for fill or timeout
        if wait_for_fill(order, timeout=30):
            filled += current_slice
            remaining -= current_slice
        else:
            # Adjust strategy if not filling
            break

    return filled
```

#### TWAP (Time-Weighted Average Price)
Spread order execution over time:

```python
def twap_order(ticker, side, total_count, duration_minutes):
    """Execute order evenly over time period"""
    num_slices = duration_minutes // 5  # Every 5 minutes
    slice_size = total_count // num_slices

    for i in range(num_slices):
        create_order(
            ticker=ticker,
            action="buy",
            side=side,
            count=slice_size,
            type="limit",
            yes_price=get_mid_price(ticker)
        )

        time.sleep(300)  # Wait 5 minutes

    return total_count
```

#### Opportunistic Execution
Place limit orders inside spread and wait:

```python
def opportunistic_order(ticker, side, count, patience_seconds):
    """Try to get filled at mid-price or better"""
    bid = get_current_bid(ticker)
    ask = get_current_ask(ticker)
    mid = (bid + ask) / 2

    # Place order at mid-price
    order = create_order(
        ticker=ticker,
        action="buy",
        side=side,
        count=count,
        type="limit",
        yes_price=int(mid * 100)  # Convert to cents
    )

    # Wait for fill
    if wait_for_fill(order, timeout=patience_seconds):
        return "filled"
    else:
        # If not filled, decide: cancel or adjust price
        cancel_order(order.order_id)
        return "cancelled"
```

## Risk Management

### Position Sizing

#### Fixed Fractional Method
Risk fixed percentage of capital per trade:

```python
def calculate_position_size(capital, risk_per_trade_pct, entry_price):
    """
    capital: Total account value
    risk_per_trade_pct: Percentage to risk (e.g., 0.02 = 2%)
    entry_price: Price per contract
    """
    max_risk = capital * risk_per_trade_pct
    position_size = max_risk / entry_price

    return int(position_size)

# Example
capital = 10000
position = calculate_position_size(
    capital=capital,
    risk_per_trade_pct=0.02,  # 2% risk
    entry_price=0.65
)
# Result: 307 contracts (max loss $200 if goes to $0)
```

#### Kelly Criterion
Optimal position size based on edge:

```python
def kelly_position_size(capital, win_prob, win_amount, loss_amount):
    """
    win_prob: Probability of winning (your estimate)
    win_amount: Potential gain per contract
    loss_amount: Potential loss per contract
    """
    edge = win_prob - (1 - win_prob) * (loss_amount / win_amount)

    if edge <= 0:
        return 0  # No edge, don't trade

    kelly_fraction = edge / (win_amount / loss_amount)

    # Use fractional Kelly (e.g., half Kelly) for safety
    position = capital * kelly_fraction * 0.5

    return int(position)

# Example: Market at $0.60, you think true probability is 70%
position = kelly_position_size(
    capital=10000,
    win_prob=0.70,
    win_amount=0.40,  # $1 - $0.60
    loss_amount=0.60  # $0.60 - $0
)
```

### Portfolio Limits

**Recommended Limits**:

```python
RISK_LIMITS = {
    "max_position_size": 0.10,      # 10% of capital per position
    "max_market_exposure": 0.30,    # 30% in any single market
    "max_category_exposure": 0.50,  # 50% in any category
    "max_total_exposure": 0.80,     # 80% total capital deployed
    "max_daily_loss": 0.05,         # 5% daily drawdown limit
    "max_weekly_loss": 0.10,        # 10% weekly drawdown limit
}
```

**Implementation**:
```python
def check_risk_limits(new_position, portfolio):
    """Verify new position doesn't violate limits"""

    # Check position size
    if new_position.cost > portfolio.capital * RISK_LIMITS["max_position_size"]:
        return False, "Exceeds max position size"

    # Check market exposure
    market_exposure = portfolio.get_market_exposure(new_position.ticker)
    if market_exposure > portfolio.capital * RISK_LIMITS["max_market_exposure"]:
        return False, "Exceeds max market exposure"

    # Check category exposure
    category = new_position.category
    category_exposure = portfolio.get_category_exposure(category)
    if category_exposure > portfolio.capital * RISK_LIMITS["max_category_exposure"]:
        return False, "Exceeds max category exposure"

    # Check total exposure
    total_exposure = portfolio.get_total_exposure()
    if total_exposure > portfolio.capital * RISK_LIMITS["max_total_exposure"]:
        return False, "Exceeds max total exposure"

    # Check daily loss
    if portfolio.daily_loss > portfolio.capital * RISK_LIMITS["max_daily_loss"]:
        return False, "Daily loss limit reached"

    return True, "OK"
```

### Stop-Loss Management

Kalshi doesn't support stop-loss orders natively, must implement:

```python
class StopLossManager:
    def __init__(self, position, stop_loss_pct):
        self.position = position
        self.entry_price = position.entry_price
        self.stop_price = entry_price * (1 - stop_loss_pct)

    def check_stop(self, current_price):
        """Check if stop-loss triggered"""
        if current_price <= self.stop_price:
            self.execute_stop()

    def execute_stop(self):
        """Exit position immediately"""
        create_order(
            ticker=self.position.ticker,
            action="sell",
            side=self.position.side,
            count=self.position.quantity,
            type="market"  # Immediate exit
        )

# Usage
stop_manager = StopLossManager(
    position=my_position,
    stop_loss_pct=0.20  # Exit if loses 20%
)

# In monitoring loop
current_price = get_current_price(my_position.ticker)
stop_manager.check_stop(current_price)
```

### Diversification

**By Market Category**:
- Don't concentrate in single category
- Spread across economic, political, weather, etc.
- Reduces category-specific risk

**By Time to Settlement**:
- Mix of short-term (<1 week) and medium-term (<1 month)
- Reduces capital lockup
- Provides regular feedback

**By Market Theme**:
- Avoid correlated markets
- Example: Don't go long multiple Fed rate markets
- Look for uncorrelated events

## Common Pitfalls & How to Avoid

### 1. Overtrading

**Problem**: Making too many trades, accumulating slippage costs

**Solution**:
- Set minimum edge threshold (e.g., 5% mispricing)
- Implement trade frequency limits
- Focus on quality over quantity

```python
def should_trade(signal_strength, min_edge=0.05):
    """Only trade if edge exceeds threshold"""
    return signal_strength >= min_edge
```

### 2. Chasing Prices

**Problem**: Buying after price already moved, selling after already dropped

**Solution**:
- Set price limits before seeing market
- Use limit orders with patience
- Accept missed opportunities

### 3. Ignoring Liquidity

**Problem**: Trading thin markets with wide spreads

**Solution**:
```python
def is_tradeable(market, min_volume=5000, max_spread_pct=0.05):
    """Check if market meets liquidity criteria"""
    if market.volume < min_volume:
        return False

    spread = (market.ask - market.bid) / market.ask
    if spread > max_spread_pct:
        return False

    return True
```

### 4. Position Size Errors

**Problem**: Risking too much on single trade

**Solution**:
- Always calculate position size programmatically
- Never override with "gut feeling"
- Respect risk limits strictly

### 5. Emotional Trading

**Problem**: Revenge trading after losses, over-confidence after wins

**Solution**:
- Implement cooling-off periods after large losses
- Reduce position sizes after losing streaks
- Automate decisions to remove emotion

```python
def adjust_risk_after_drawdown(base_risk, drawdown_pct):
    """Reduce risk after losses"""
    if drawdown_pct > 0.10:  # >10% drawdown
        return base_risk * 0.5  # Half size
    elif drawdown_pct > 0.05:  # >5% drawdown
        return base_risk * 0.75  # 75% size
    else:
        return base_risk
```

### 6. Not Tracking Costs

**Problem**: Profitability analysis ignores slippage and fees

**Solution**:
- Log execution price vs. expected price
- Calculate and track slippage per trade
- Include all costs in P&L calculations

### 7. Ignoring Settlement Risk

**Problem**: Holding positions through unclear settlement criteria

**Solution**:
- Read settlement source carefully
- Exit before ambiguous situations
- Don't rely on unclear market definitions

### 8. No Exit Plan

**Problem**: Entering positions without defined exit criteria

**Solution**:
```python
class Position:
    def __init__(self, entry_price, target_profit, stop_loss):
        self.entry_price = entry_price
        self.target_price = entry_price * (1 + target_profit)
        self.stop_price = entry_price * (1 - stop_loss)

    def should_exit(self, current_price):
        """Determine if should exit position"""
        if current_price >= self.target_price:
            return "take_profit"
        elif current_price <= self.stop_price:
            return "stop_loss"
        else:
            return "hold"
```

## Market-Specific Strategies

### Economic Data Releases

**Characteristics**:
- Scheduled releases
- High liquidity
- Sharp price movements on news

**Strategy**:
- Enter positions well before release
- Exit before release (avoid event risk)
- Or: Use options-like strategies (limited risk)

**Example**:
```python
def economic_release_strategy(market):
    """Strategy for economic data markets"""
    time_to_release = market.expiration_time - now()

    if time_to_release > timedelta(days=2):
        # Plenty of time, can enter
        if has_edge(market):
            enter_position(market)
    elif time_to_release < timedelta(hours=1):
        # Too close to release, exit positions
        exit_all_positions(market)
```

### Election Markets

**Characteristics**:
- High interest/liquidity
- Polling data available
- Volatile near election day

**Strategy**:
- Model-based approach (aggregate polls)
- Fade emotional/biased trading
- Increase caution near election (uncertainty)

### Weather Markets

**Characteristics**:
- Specialized knowledge required
- Moderate liquidity
- Forecast-driven

**Strategy**:
- Use ensemble weather models
- Compare to market price
- Update positions as forecasts change

## Performance Monitoring

### Key Metrics

**Trading Metrics**:
- Win rate: % of profitable trades
- Profit factor: Total wins / Total losses
- Average win vs. Average loss
- Largest win / Largest loss

**Efficiency Metrics**:
- Slippage per trade
- Fill rate (limit orders)
- Time to fill
- Cost as % of volume

**Risk Metrics**:
- Maximum drawdown
- Sharpe ratio
- Sortino ratio
- Volatility

### Implementation

```python
class PerformanceTracker:
    def __init__(self):
        self.trades = []

    def add_trade(self, trade):
        self.trades.append(trade)

    def calculate_metrics(self):
        wins = [t for t in self.trades if t.pnl > 0]
        losses = [t for t in self.trades if t.pnl < 0]

        return {
            "total_trades": len(self.trades),
            "win_rate": len(wins) / len(self.trades),
            "avg_win": sum(t.pnl for t in wins) / len(wins) if wins else 0,
            "avg_loss": sum(t.pnl for t in losses) / len(losses) if losses else 0,
            "profit_factor": sum(t.pnl for t in wins) / abs(sum(t.pnl for t in losses)),
            "total_pnl": sum(t.pnl for t in self.trades),
            "total_slippage": sum(t.slippage for t in self.trades),
        }
```

## Testing & Paper Trading

### Before Live Trading

1. **Paper Trade** (Demo Account):
   - Test strategy logic
   - Verify execution
   - No real money risk

2. **Start Small**:
   - Begin with minimum position sizes
   - Increase gradually as confidence grows
   - Learn market microstructure

3. **Track Everything**:
   - Every decision
   - Every execution
   - Every cost

4. **Review Regularly**:
   - Daily P&L review
   - Weekly strategy review
   - Monthly performance analysis

## Summary

**Key Principles**:
1. Trade only liquid markets
2. Use limit orders when possible
3. Size positions conservatively
4. Diversify across markets
5. Implement strict risk limits
6. Track all costs
7. Have exit plans
8. Monitor performance

**Risk Management > Strategy**:
- Good risk management with mediocre strategy → profitable
- Bad risk management with great strategy → blown account

**Next**: Review system architecture (docs/05_architecture.md)
