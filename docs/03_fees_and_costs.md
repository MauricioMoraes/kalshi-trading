# Fees and Costs

## Overview

Understanding all costs is critical for profitable trading. This document covers Kalshi's fee structure, hidden costs (slippage), and 2026 tax implications.

## Trading Fees

### Current Fee Structure (2026)

**Promotional Period**: 0% trading fees (as of January 2026)

**Historical Fees** (for future reference):
- Maker fee: $0.01 per contract (0.01¢ per $1)
- Taker fee: $0.02 per contract (0.02¢ per $1)

### Fee Definitions

**Maker**: Adds liquidity to orderbook (limit order that rests)
- Place limit order below current ask (buy) or above current bid (sell)
- Order sits in orderbook waiting for match
- Example: Bid is $0.60, you place buy limit at $0.61 → maker (if it rests)

**Taker**: Removes liquidity from orderbook (immediately executes)
- Market order
- Limit order that crosses spread
- Example: Ask is $0.65, you place buy market order → taker

### Fee Calculation Examples

**Example 1: Limit Order (Maker)**
- Buy 100 contracts at $0.65 (limit order, rests in book)
- Cost: 100 × $0.65 = $65.00
- Maker fee (historical): 100 × $0.01 = $1.00
- Total cost: $65.00 + $1.00 = $66.00
- **Current (2026)**: $65.00 (no fee)

**Example 2: Market Order (Taker)**
- Buy 100 contracts at $0.65 (market order)
- Cost: 100 × $0.65 = $65.00
- Taker fee (historical): 100 × $0.02 = $2.00
- Total cost: $65.00 + $2.00 = $67.00
- **Current (2026)**: $65.00 (no fee)

**Example 3: Round Trip**
- Buy 100 at $0.60 (maker): $60.00 + $1.00 fee = $61.00
- Sell 100 at $0.70 (maker): $70.00 - $1.00 fee = $69.00
- Gross profit: $10.00
- Fees: $2.00
- Net profit: $8.00
- **Current (2026)**: $10.00 net profit (no fees)

## Deposit & Withdrawal Fees

### Deposit Fees

| Method | Fee | Speed |
|--------|-----|-------|
| ACH Transfer | $0 | 1-3 business days |
| Wire Transfer | $0 | Same day |
| Debit Card | 2.9% + $0.30 | Instant |

**Recommendations**:
- Use ACH for regular deposits (free)
- Wire for urgent large deposits (free, fast)
- Avoid debit card (expensive for frequent use)

**Examples**:
- Deposit $1,000 via ACH: $0 fee → $1,000 available in 1-3 days
- Deposit $1,000 via debit: $29.30 fee → $970.70 available instantly
- Deposit $10,000 via wire: $0 fee → $10,000 available same day

### Withdrawal Fees

| Method | Fee | Speed | Minimum |
|--------|-----|-------|---------|
| ACH | $2 | 1-3 business days | $20 |

**Important Notes**:
- $2 flat fee regardless of withdrawal amount
- Minimize withdrawals to reduce fee impact
- Consider keeping working capital in account

**Examples**:
- Withdraw $100: $2 fee = 2% cost
- Withdraw $1,000: $2 fee = 0.2% cost
- Withdraw $10,000: $2 fee = 0.02% cost

**Strategy**: Withdraw larger amounts less frequently to minimize percentage cost.

## Slippage

### What is Slippage?

Slippage is the difference between expected price and actual execution price. It's the hidden cost of trading.

### Bid-Ask Spread

The primary source of slippage in Kalshi:

**Example Orderbook**:
```
Best Ask: $0.65 (500 contracts)
Best Bid: $0.62 (500 contracts)
Spread: $0.03 (3 cents)
Mid-price: $0.635
```

**Market Order Impact**:
- Buy market order: Executes at $0.65 (pay the ask)
- Sell market order: Executes at $0.62 (hit the bid)
- Round-trip cost: $0.03 per contract (4.7% on $0.65 position)

### Factors Affecting Slippage

1. **Liquidity**
   - High volume markets: Tighter spreads (0.5-2%)
   - Low volume markets: Wider spreads (5-15%)
   - Very thin markets: Extreme spreads (>20%)

2. **Order Size**
   - Small orders: Usually execute at best price
   - Large orders: May walk through multiple price levels

3. **Market Conditions**
   - Normal conditions: Stable spreads
   - News events: Spreads widen dramatically
   - Near settlement: Spreads may tighten or widen

4. **Time of Day**
   - Active hours: Better liquidity
   - Off-hours: Wider spreads

### Slippage Examples

**Example 1: Liquid Market**
- Orderbook: Bid $0.60, Ask $0.61, Spread $0.01
- Buy 50 contracts market order
- Expected price: ~$0.61
- Actual execution: $0.61 (all at best ask)
- Slippage: $0 (executed as expected)

**Example 2: Illiquid Market**
- Orderbook:
  - Ask: $0.65 (100 contracts)
  - Ask: $0.67 (50 contracts)
  - Ask: $0.70 (50 contracts)
- Buy 150 contracts market order
- Expected price: ~$0.65
- Actual execution:
  - 100 @ $0.65 = $65.00
  - 50 @ $0.67 = $33.50
  - Average: $0.6567
- Slippage: $0.0067 per contract × 150 = $1.00

**Example 3: Wide Spread Market**
- Orderbook: Bid $0.50, Ask $0.60, Spread $0.10
- Mid-price: $0.55 (theoretical "fair" price)
- Buy at $0.60: Immediate 9% slippage vs. mid
- Sell at $0.50: Immediate 9% slippage vs. mid
- Round trip: 18% cost

### Minimizing Slippage

1. **Use Limit Orders**
   - Set maximum price willing to pay
   - May not fill immediately or at all
   - Requires patience

2. **Trade Liquid Markets**
   - Check volume and open interest
   - Filter for markets with tight spreads
   - Avoid very thin markets

3. **Split Large Orders**
   - Don't place single large market order
   - Use multiple smaller orders
   - Space out over time

4. **Monitor Orderbook Depth**
   - Check how many contracts at each level
   - Estimate execution price before submitting
   - Adjust order size accordingly

5. **Time Orders Carefully**
   - Avoid trading during illiquid periods
   - Consider market volatility
   - Wait for favorable conditions

## Tax Implications (2026)

### "One Big Beautiful Bill Act" - 2026 Tax Law

**Critical Changes**:
- Caps gambling loss deductions at 90% of gambling gains
- Example: $10,000 gains + $10,000 losses = $1,000 taxable income
- **Big Question**: Does Kalshi count as gambling or financial derivatives?

### Legal Ambiguity

**Arguments for "Financial Derivatives" Treatment**:
- CFTC-regulated (like futures, options)
- Designated Contract Market (DCM) status
- Event contracts vs. games of chance
- Used for hedging real-world risks

**Arguments for "Gambling" Treatment**:
- Binary outcomes (yes/no, all or nothing)
- Event-based (sports, entertainment)
- Similar user experience to sports betting
- Marketing as "prediction markets"

**Current Status** (January 2026):
- No definitive IRS guidance yet
- Tax professionals disagree on treatment
- May depend on individual circumstances
- Court cases may clarify in future

### Tax Scenarios

**Scenario 1: Treated as Financial Derivatives (Best Case)**
- Full loss deductions allowed
- Offset gains with losses completely
- Example: $10k gains + $10k losses = $0 taxable income

**Scenario 2: Treated as Gambling (Worst Case)**
- Only 90% of losses deductible
- Example: $10k gains + $10k losses = $1k taxable income
- Tax on $1k at marginal rate (e.g., 24%) = $240 owed

**Scenario 3: Break-Even Trading**
- Financial treatment: $0 tax
- Gambling treatment: $0 tax (no net gains)

**Scenario 4: Losing Year**
- Financial treatment: Can carry losses forward
- Gambling treatment: Cannot deduct net losses

### Kalshi's Tax Reporting

**1099 Forms**:
- Kalshi sends 1099 to users and IRS
- Reports gross proceeds
- Does not distinguish short-term vs. long-term

**Accounting Method**:
- FIFO (First In, First Out) required
- Cannot choose specific lots
- May create tax inefficiency

**What's Reported**:
- All trades
- Realized gains/losses
- Settlement proceeds
- Does not include fees (you must track)

### Record Keeping Requirements

**Critical Data to Track**:
1. Every trade: date, time, ticker, side, quantity, price
2. All fees: trading fees, withdrawal fees, deposit fees
3. Entry and exit prices for each position
4. Holding period for each position
5. Settlement dates and amounts
6. Total P&L by year

**Why Comprehensive Records?**:
- Dispute resolution with IRS
- Accurate tax filing
- Strategy performance analysis
- Audit protection

### Tax Planning Strategies

**1. Loss Harvesting**
   - Realize losses before year-end
   - Offset gains with losses
   - But: 90% cap if gambling treatment applies

**2. Holding Period Management**
   - Long-term gains (>1 year) taxed lower
   - Hard to achieve in Kalshi (most markets < 1 year)
   - Not useful for typical event markets

**3. Consider Entity Structure**
   - Individual account (simplest)
   - LLC or S-Corp (complicated, professional trader status)
   - Consult CPA before changing

**4. Estimated Tax Payments**
   - If profitable, pay quarterly estimated taxes
   - Avoid underpayment penalties
   - Especially critical if gambling treatment

**5. Professional Advice**
   - Consult tax professional
   - Mention CFTC regulation
   - Discuss 90% cap applicability
   - Keep professional's opinion documented

## Total Cost Analysis

### Example: $10,000 Trading Capital, 100 Round Trips

**Assumptions**:
- Average position: $100 (10 contracts @ $10 each)
- Average spread: 3%
- Trading fees: $0 (2026 promotional)
- Withdrawal: Once per year
- Profitable trading: +10% gross return

**Costs**:
1. **Slippage** (bid-ask spread):
   - 100 trades × $100 × 3% = $300

2. **Deposit fees**: $0 (ACH)

3. **Withdrawal fees**: $2

4. **Trading fees**: $0 (currently promotional)

5. **Total explicit costs**: $302

6. **Gross profit**: $10,000 × 10% = $1,000

7. **Net profit**: $1,000 - $302 = $698

8. **Net return**: 6.98%

**With Historical Trading Fees**:
- 100 round trips × 20 contracts avg × $0.03 fee = $60
- Total costs: $362
- Net profit: $638
- Net return: 6.38%

### Cost as Percentage of Returns

| Gross Return | Slippage Cost | Net Return (Current) | Net Return (With Fees) |
|--------------|---------------|---------------------|------------------------|
| 5% | 3% | 2% | 1.4% |
| 10% | 3% | 7% | 6.4% |
| 20% | 3% | 17% | 16.4% |
| -5% | 3% | -8% | -8.6% |

**Key Insight**: Slippage is the dominant cost, not fees.

## Cost Tracking Implementation

### Required Tracking System

**Per Trade**:
```python
{
    "trade_id": "uuid",
    "timestamp": "2026-01-15T10:30:00Z",
    "ticker": "MARKET-TICKER",
    "action": "buy",
    "side": "yes",
    "quantity": 10,
    "execution_price": 0.65,
    "expected_price": 0.635,  # Mid-price
    "slippage": 0.015,  # $0.015 per contract
    "trading_fee": 0.00,  # $0 per contract (2026)
    "total_cost": 6.50,
    "total_slippage": 0.15,
    "total_fee": 0.00
}
```

**Per Position**:
```python
{
    "position_id": "uuid",
    "ticker": "MARKET-TICKER",
    "entry_date": "2026-01-15",
    "exit_date": "2026-01-20",
    "quantity": 10,
    "entry_price": 0.65,
    "exit_price": 0.75,
    "gross_pnl": 1.00,
    "entry_slippage": 0.15,
    "exit_slippage": 0.12,
    "fees": 0.00,
    "net_pnl": 0.73,
    "holding_period_days": 5
}
```

### Cost Reports

**Daily Summary**:
- Total trading fees
- Total slippage
- Total withdrawal fees
- Net P&L

**Monthly Summary**:
- Cumulative costs by category
- Cost as % of volume
- Cost as % of profits
- Trend analysis

**Annual Summary**:
- Total costs for tax purposes
- Cost breakdown by type
- Efficiency metrics
- Tax report data

## Recommendations

1. **Minimize Trading Frequency**: Each trade costs slippage
2. **Focus on Liquid Markets**: Tighter spreads = lower slippage
3. **Use Limit Orders**: Control execution price
4. **Batch Withdrawals**: Minimize $2 withdrawal fee impact
5. **Track Every Cost**: Essential for strategy evaluation
6. **Plan for Tax Worst-Case**: Assume 90% cap may apply
7. **Keep Detailed Records**: Protect yourself in audits
8. **Consult Tax Professional**: Get personalized guidance

## Summary

**Current Cost Structure (2026)**:
- Trading fees: 0% (promotional)
- Withdrawal: $2 per withdrawal
- **Slippage: 1-10%+ depending on market liquidity** ← Most important
- Tax: Uncertain treatment, plan conservatively

**Critical Insight**: Slippage dominates trading costs. Strategy profitability must overcome bid-ask spreads, not just fees.

**Next**: Review trading best practices (docs/04_trading_best_practices.md)
