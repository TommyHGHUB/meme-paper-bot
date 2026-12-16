# Meme coin paper-trading bot: live report

**FAKE MONEY ONLY.** No wallet, no exchange, no real trades. Prices are real (DexScreener).

Updated: Wed 16 Dec 2026 10:32 UTC · Phase: **Weeks 1-2: tuning allowed** · Tracking 137 pairs (154 tokens)

Costs counted on every trade: 1% fee each way, 0.5-6% slippage each way by liquidity, rugs = -100%.

## Bots now

| Bot | Balance | Return | Open | Closed trades | Win rate | Net P&L | P&L without best trade | Costs paid | Rugs | Max drawdown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A Volume Leader | $994.14 | -0.6% | 1 | 0 | 0% | $+0.00 | $+0.00 | $0.00 | 0 | 0.9% |
| B Survivor | $1,000.00 | +0.0% | 0 | 0 | 0% | $+0.00 | $+0.00 | $0.00 | 0 | 0.0% |
| C Dip on Runner | $1,000.00 | +0.0% | 0 | 0 | 0% | $+0.00 | $+0.00 | $0.00 | 0 | 0.0% |
| D Range Breakout | $1,000.00 | +0.0% | 0 | 0 | 0% | $+0.00 | $+0.00 | $0.00 | 0 | 0.0% |
| E Buy Pressure | $1,000.00 | +0.0% | 0 | 0 | 0% | $+0.00 | $+0.00 | $0.00 | 0 | 0.0% |
| F Bounce Back | $1,003.84 | +0.4% | 1 | 0 | 0% | $+0.00 | $+0.00 | $0.00 | 0 | 0.8% |
| X Random Control | $981.58 | -1.8% | 2 | 1 | 0% | $-5.76 | $-5.76 | $4.86 | 0 | 1.9% |

All 7 bots combined: $6,979.56 from $7,000 (-0.3%).

## Weekly P&L (closed trades)

| Bot | Wk 1 |
| --- | ---: |
| A Volume Leader | $+0.00 |
| B Survivor | $+0.00 |
| C Dip on Runner | $+0.00 |
| D Range Breakout | $+0.00 |
| E Buy Pressure | $+0.00 |
| F Bounce Back | $+0.00 |
| X Random Control | $-5.76 |

## Verdict (locked weeks 3-6 only)

Locked window: 30 Dec to 27 Jan 2027. A bot passes only if it meets every rule: 50+ trades, positive after costs, beats the control by 10% of starting balance, still positive without its best trade, profitable in 3 of 4 weeks, max drawdown under 35%.

Not judged yet. Results before the locked window don't count.

## Open positions

| Bot | Token | Opened (UTC) | Move | Stake | Why it bought |
| --- | --- | --- | ---: | ---: | --- |
| A Volume Leader | TWO | 16 Dec 08:22 | -4.4% | $50.00 | top-4 by 1h volume, +3% 1h, buys>sells · rug check ok (1/100 risk) |
| F Bounce Back | PENGUIN | 16 Dec 09:12 | +12.6% | $97.89 | -28% in 24h, selling has stopped, liquidity steady · rug check ok (1/100 risk) |
| X Random Control | Pnut  | 16 Dec 08:32 | -7.8% | $99.54 | random pick · rug check ok (34/100 risk) |
| X Random Control | USELESS | 16 Dec 09:02 | +0.8% | $99.07 | random pick · rug check ok (1/100 risk) |

## Last 25 closed trades

| Closed (UTC) | Bot | Token | P&L | Why in | Why out |
| --- | --- | --- | ---: | --- | --- |
| 16 Dec 09:52 | X Random Control | GIGA | $-5.76 (-6%) | random pick · rug check ok (1/100 risk) | random hold over |

Full trade log: `data/trades.csv`. Balance history: `data/equity.csv`.
