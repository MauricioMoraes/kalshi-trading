# Kalshi Platform Overview

## What is Kalshi?

Kalshi is the first CFTC-regulated prediction market exchange in the United States, allowing users to trade on the outcomes of real-world events. Founded in 2018 and launched in 2021, Kalshi enables traders to buy and sell binary contracts on various event outcomes.

## Key Concepts

### Binary Contracts
- Each contract is a yes/no question about a future event
- Contracts settle to either $1 (if event occurs) or $0 (if it doesn't)
- Prices range from $0.01 to $0.99, representing implied probability
- Example: "Will the Fed raise rates in March?" trading at $0.65 = 65% implied probability

### Market Types
Kalshi offers markets across multiple categories:

1. **Economic Events**
   - Federal Reserve decisions (interest rates)
   - Employment reports (jobs numbers, unemployment rate)
   - Inflation data (CPI, PCE)
   - GDP growth
   - Retail sales

2. **Political Events**
   - Elections (presidential, congressional, gubernatorial)
   - Legislative outcomes
   - Supreme Court decisions
   - Approval ratings

3. **Weather Events**
   - Temperature ranges
   - Precipitation amounts
   - Natural disasters
   - Climate records

4. **Sports & Entertainment**
   - Award shows (Oscars, Grammys)
   - Championship outcomes
   - Record-breaking performances

5. **Business & Technology**
   - Company earnings
   - Product launches
   - Merger approvals
   - Tech metrics

### Contract Lifecycle

1. **Creation**: Kalshi creates markets based on upcoming events
2. **Trading**: Users can buy/sell contracts until market close
3. **Close**: Trading halts before event outcome is determined
4. **Settlement**: Kalshi determines outcome and settles contracts
5. **Payout**: Winners receive $1 per contract, losers receive $0

### Market Mechanics

**Orderbook Structure**
- Central limit order book (CLOB) matching engine
- Continuous trading during market hours
- Bid-ask spread represents trading friction
- Example orderbook:
  ```
  BID: $0.60 (1000 contracts)
  ASK: $0.62 (800 contracts)
  Spread: $0.02
  ```

**Order Types**
- Market orders: Execute immediately at best available price
- Limit orders: Execute only at specified price or better
- No stop-loss or stop-limit orders (must implement in strategy layer)

**Position Limits**
- Exchange-imposed limits per market (varies by market)
- Typically 5,000 to 50,000 contracts per market
- Designed to prevent market manipulation

**Settlement Process**
- Automatic settlement based on official data sources
- Most markets settle within 24 hours of event
- Some complex markets may take longer for verification
- Settled funds immediately available for withdrawal

## Account Structure

### Account Types
- **Individual**: Personal trading account
- **Subaccounts**: Up to 32 subaccounts per user for organization/strategies

### Funding
**Deposits:**
- ACH transfer (free, 1-3 business days)
- Wire transfer (free, same day)
- Debit card (2.9% + $0.30, instant)

**Withdrawals:**
- ACH withdrawal ($2 fee, 1-3 business days)
- Minimum withdrawal: $20
- No withdrawal limits beyond account balance

### Account Balances
- **Available Balance**: Funds available for trading or withdrawal
- **Total Balance**: Available + value of open positions
- **Buying Power**: Maximum you can spend on new positions

## Regulatory Framework

### CFTC Oversight
- Kalshi holds Designated Contract Market (DCM) license
- Subject to CFTC regulations and oversight
- Markets must be based on events of public interest
- Prohibition on gaming, terrorism, assassination markets

### Legal Status
- Fully legal in U.S. (federal regulation supersedes state laws)
- Contracts are derivatives, not gambling (legally distinct)
- 2024 court ruling affirmed Kalshi's right to offer political markets

### Compliance Requirements
- KYC (Know Your Customer) verification required
- Pattern Day Trader rules do NOT apply
- Market manipulation prohibited
- Insider trading rules apply where relevant

## Tax Treatment (2026 Update)

**Historical Treatment (pre-2026):**
- Typically treated as capital gains
- Short-term (<1 year) vs long-term (>1 year) distinction
- Could offset gains with losses

**"One Big Beautiful Bill Act" (2026):**
- New law caps gambling loss deductions at 90% of gains
- Unclear if Kalshi counts as "gambling" or "financial derivatives"
- CFTC regulation suggests financial instrument treatment
- **IMPORTANT**: Consult tax professional for your situation

**Tax Reporting:**
- Kalshi provides 1099 forms
- Uses FIFO (First In, First Out) accounting
- Reports both realized and unrealized gains
- Keep detailed records of all trades

## Comparison to Traditional Markets

| Feature | Kalshi | Stock Market | Crypto |
|---------|--------|--------------|--------|
| Regulation | CFTC | SEC | Varies |
| Asset Type | Event contracts | Equities | Tokens |
| Settlement | $0 or $1 | Cash/shares | Tokens |
| Trading Hours | Market-dependent | 9:30-4 ET | 24/7 |
| Leverage | None (cash only) | Up to 4x margin | Varies |
| Short Selling | Built-in (sell contract) | Requires borrowing | Varies |
| Tax Treatment | Capital gains* | Capital gains | Capital gains |

*Subject to 2026 tax law changes

## Key Advantages

1. **Defined Risk**: Maximum loss = purchase price (no margin calls)
2. **No Shorting Complexity**: Selling = shorting, no borrowing needed
3. **Event-Driven**: Trade on knowledge of specific events vs. broad market
4. **Rapid Settlement**: Days vs. T+2 for stocks
5. **Lower Capital Requirements**: Can trade with small amounts ($5-10)

## Key Challenges

1. **Limited Liquidity**: Many markets have thin orderbooks
2. **Wide Spreads**: Bid-ask spreads can be 5-10% of contract value
3. **Market Selection**: Limited number of markets vs. thousands of stocks
4. **Binary Outcomes**: No partial gains (all or nothing)
5. **Event Uncertainty**: Unlike stocks, events happen once and are gone

## Best Use Cases

**Strong Use Cases:**
- Trading specific event knowledge (e.g., weather, economics)
- Hedging real-world risks (farmers hedging weather)
- Short-term speculation on known events
- Portfolio diversification (uncorrelated to stocks)

**Weak Use Cases:**
- Long-term investing (markets close quickly)
- High-frequency trading (limited liquidity)
- Passive income strategies (no dividends)
- Large capital deployment (position limits)

## Additional Resources

- Official Website: https://kalshi.com
- API Documentation: https://trading-api.readme.io/reference/getting-started
- Python SDK: https://github.com/Kalshi/kalshi-python
- Market Browse: https://kalshi.com/markets
- Learn: https://kalshi.com/learn

## Summary

Kalshi represents a new asset class in U.S. markets: regulated prediction markets. It offers unique opportunities for traders with specific event knowledge but comes with challenges around liquidity and market structure. Understanding these fundamentals is critical before developing trading strategies.

**Next Steps:**
- Review API documentation (docs/02_api_reference.md)
- Understand fees and costs (docs/03_fees_and_costs.md)
- Learn trading best practices (docs/04_trading_best_practices.md)
