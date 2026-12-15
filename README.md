# meme-paper-bot

A **paper-trading** simulator for Solana meme coin strategies. **Fake money only**: no wallet, no exchange, no keys, no real orders. Prices come from the free public DexScreener API.

**Live results: [REPORT.md](REPORT.md)** (refreshes about every 10 minutes).

## How it works

Every 10 minutes GitHub Actions runs `run.py`:

1. Takes a snapshot of ~250 Solana meme coin pairs (price, liquidity, volume, buys/sells) into `data/snapshots/`.
2. Fills the orders the bots placed last run at *this* run's price (simulates delay).
3. Applies costs: 1% fee each way, 0.5–6% slippage each way by liquidity. A token whose liquidity drops 80%+ (or vanishes for 30+ min) is a **rug: -100%**.
4. Asks each strategy for exits and entries. Each bot starts with $1,000 fake, max 10% per position.
5. Writes `REPORT.md`, `data/trades.csv` (every trade with reasons) and `data/equity.csv`.

## The bots

| Bot | Idea |
| --- | --- |
| A Volume Leader | Top-3 by 1h volume and still rising |
| B Survivor | 6–72h old coins that survived a 40%+ dump and are making higher lows |
| C Dip on Runner | Strong runner, 30–50% pullback on fading volume, turns back up |
| D Range Breakout | Breaks a tight 3h range on 3x volume |
| E Buy Pressure | Buyers outnumber sellers 1.5x on real trade size |
| F Big Meme Mean Reversion | Large liquid memes after a 15%+ daily drop |
| X Random Control | Random picks: the luck baseline every bot must beat |

Rules live in `bot/strategies/`. Settings and the pass bar live in `bot/config.py`.

## Test plan

- Weeks 1–2 (from 16 Dec 2026): tuning allowed once, at the end of week 2. Write every change down.
- Weeks 3–6: **locked**. Only these weeks count.
- Pass bar: 50+ trades, positive after costs, beats control by 10% of starting balance, positive without its best trade, profitable in 3 of 4 weeks, max drawdown under 35%.

A pass means more paper testing. It never means real money.
