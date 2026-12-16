# Meme coin paper-trading bot: live report

**FAKE MONEY ONLY.** No wallet, no exchange, no real trades. Prices are real (DexScreener).

Updated: Wed 16 Dec 2026 11:53 UTC · Phase: **Weeks 1-2: tuning allowed** · Tracking 140 pairs (159 tokens)

Costs counted on every trade: 1% fee each way, 0.5-6% slippage each way by liquidity, rugs = -100%.

## Bots now

| Bot | Balance | Return | Open | Closed trades | Win rate | Net P&L | P&L without best trade | Costs paid | Rugs | Max drawdown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A Volume Leader | $993.44 | -0.7% | 1 | 0 | 0% | $+0.00 | $+0.00 | $0.00 | 0 | 0.9% |
| B Survivor | $1,000.00 | +0.0% | 0 | 0 | 0% | $+0.00 | $+0.00 | $0.00 | 0 | 0.0% |
| C Dip on Runner | $1,000.00 | +0.0% | 0 | 0 | 0% | $+0.00 | $+0.00 | $0.00 | 0 | 0.0% |
| D Range Breakout | $1,000.00 | +0.0% | 0 | 0 | 0% | $+0.00 | $+0.00 | $0.00 | 0 | 0.0% |
| E Buy Pressure | $992.31 | -0.8% | 1 | 0 | 0% | $+0.00 | $+0.00 | $0.00 | 0 | 0.8% |
| F Bounce Back | $1,006.99 | +0.7% | 1 | 0 | 0% | $+0.00 | $+0.00 | $0.00 | 0 | 0.8% |
| X Random Control | $950.04 | -5.0% | 3 | 3 | 0% | $-28.50 | $-28.50 | $10.47 | 0 | 5.0% |

All 7 bots combined: $6,942.78 from $7,000 (-0.8%).

## Weekly P&L (closed trades)

| Bot | Wk 1 |
| --- | ---: |
| A Volume Leader | $+0.00 |
| B Survivor | $+0.00 |
| C Dip on Runner | $+0.00 |
| D Range Breakout | $+0.00 |
| E Buy Pressure | $+0.00 |
| F Bounce Back | $+0.00 |
| X Random Control | $-28.50 |

## Verdict (locked weeks 3-6 only)

Locked window: 30 Dec to 27 Jan 2027. A bot passes only if it meets every rule: 50+ trades, positive after costs, beats the control by 10% of starting balance, still positive without its best trade, profitable in 3 of 4 weeks, max drawdown under 35%.

Not judged yet. Results before the locked window don't count.

## Open positions

| Bot | Token | Opened (UTC) | Move | Stake | Why it bought |
| --- | --- | --- | ---: | ---: | --- |
| A Volume Leader | TWO | 16 Dec 08:22 | -5.9% | $50.00 | top-4 by 1h volume, +3% 1h, buys>sells · rug check ok (1/100 risk) |
| E Buy Pressure | mihao | 16 Dec 11:53 | +0.0% | $100.00 | buy/sell 2.6x (1h) 99.0x (5m), avg trade $84 · rug check ok (1/100 risk) |
| F Bounce Back | PENGUIN | 16 Dec 09:12 | +16.1% | $97.89 | -28% in 24h, selling has stopped, liquidity steady · rug check ok (1/100 risk) |
| X Random Control | Punch | 16 Dec 11:23 | +5.8% | $96.57 | random pick · rug check ok (1/100 risk) |
| X Random Control | LOOKSMAX | 16 Dec 11:02 | -5.0% | $97.96 | random pick · rug check ok (1/100 risk) |
| X Random Control | mihao | 16 Dec 11:12 | +0.4% | $97.60 | random pick · rug check ok (1/100 risk) |

## Last 25 closed trades

| Closed (UTC) | Bot | Token | P&L | Why in | Why out |
| --- | --- | --- | ---: | --- | --- |
| 16 Dec 11:53 | X Random Control | Pnut  | $-20.59 (-21%) | random pick · rug check ok (34/100 risk) | stop loss -22% |
| 16 Dec 11:02 | X Random Control | USELESS | $-2.15 (-2%) | random pick · rug check ok (1/100 risk) | random hold over |
| 16 Dec 09:52 | X Random Control | GIGA | $-5.76 (-6%) | random pick · rug check ok (1/100 risk) | random hold over |

Full trade log: `data/trades.csv`. Balance history: `data/equity.csv`.
