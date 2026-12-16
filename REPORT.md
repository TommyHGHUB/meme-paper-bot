# Meme coin paper-trading bot: live report

**FAKE MONEY ONLY.** No wallet, no exchange, no real trades. Prices are real (DexScreener).

Updated: Wed 16 Dec 2026 12:23 UTC · Phase: **Weeks 1-2: tuning allowed** · Tracking 143 pairs (164 tokens)

Costs counted on every trade: 1% fee each way, 0.5-6% slippage each way by liquidity, rugs = -100%.

## Bots now

| Bot | Balance | Return | Open | Closed trades | Win rate | Net P&L | P&L without best trade | Costs paid | Rugs | Max drawdown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A Volume Leader | $1,011.96 | +1.2% | 1 | 1 | 0% | $-6.71 | $-6.71 | $3.73 | 0 | 1.4% |
| B Survivor | $1,000.00 | +0.0% | 0 | 0 | 0% | $+0.00 | $+0.00 | $0.00 | 0 | 0.0% |
| C Dip on Runner | $1,000.00 | +0.0% | 0 | 0 | 0% | $+0.00 | $+0.00 | $0.00 | 0 | 0.0% |
| D Range Breakout | $1,006.08 | +0.6% | 2 | 0 | 0% | $+0.00 | $+0.00 | $0.00 | 0 | 1.2% |
| E Buy Pressure | $991.57 | -0.8% | 1 | 0 | 0% | $+0.00 | $+0.00 | $0.00 | 0 | 0.8% |
| F Bounce Back | $1,005.30 | +0.5% | 0 | 1 | 100% | $+5.30 | $+0.00 | $8.06 | 0 | 0.8% |
| X Random Control | $947.15 | -5.3% | 3 | 3 | 0% | $-28.50 | $-28.50 | $10.47 | 0 | 5.3% |

All 7 bots combined: $6,962.06 from $7,000 (-0.5%).

## Weekly P&L (closed trades)

| Bot | Wk 1 |
| --- | ---: |
| A Volume Leader | $-6.71 |
| B Survivor | $+0.00 |
| C Dip on Runner | $+0.00 |
| D Range Breakout | $+0.00 |
| E Buy Pressure | $+0.00 |
| F Bounce Back | $+5.30 |
| X Random Control | $-28.50 |

## Verdict (locked weeks 3-6 only)

Locked window: 30 Dec to 27 Jan 2027. A bot passes only if it meets every rule: 50+ trades, positive after costs, beats the control by 10% of starting balance, still positive without its best trade, profitable in 3 of 4 weeks, max drawdown under 35%.

Not judged yet. Results before the locked window don't count.

## Open positions

| Bot | Token | Opened (UTC) | Move | Stake | Why it bought |
| --- | --- | --- | ---: | ---: | --- |
| A Volume Leader | AgenC | 16 Dec 12:13 | +26.7% | $99.33 | top-4 by 1h volume, +3% 1h, buys>sells · rug check ok (1/100 risk) |
| D Range Breakout | PENGUIN | 16 Dec 12:03 | +19.7% | $100.00 | broke 2% above 3h range on 1.9x volume · rug check ok (1/100 risk) |
| D Range Breakout | HODL | 16 Dec 12:03 | -0.2% | $86.27 | broke 24% above 3h range on 302.1x volume · rug check ok (1/100 risk) |
| E Buy Pressure | mihao | 16 Dec 11:53 | -0.8% | $100.00 | buy/sell 2.6x (1h) 99.0x (5m), avg trade $84 · rug check ok (1/100 risk) |
| X Random Control | Punch | 16 Dec 11:23 | +2.9% | $96.57 | random pick · rug check ok (1/100 risk) |
| X Random Control | LOOKSMAX | 16 Dec 11:02 | -4.5% | $97.96 | random pick · rug check ok (1/100 risk) |
| X Random Control | mihao | 16 Dec 11:12 | -0.4% | $97.60 | random pick · rug check ok (1/100 risk) |

## Last 25 closed trades

| Closed (UTC) | Bot | Token | P&L | Why in | Why out |
| --- | --- | --- | ---: | --- | --- |
| 16 Dec 12:03 | F Bounce Back | PENGUIN | $+5.30 (+5%) | -28% in 24h, selling has stopped, liquidity steady · rug check ok (1/100 risk) | take profit +16% |
| 16 Dec 12:03 | A Volume Leader | TWO | $-6.71 (-13%) | top-4 by 1h volume, +3% 1h, buys>sells · rug check ok (1/100 risk) | dropped out of top 10 by volume |
| 16 Dec 11:53 | X Random Control | Pnut  | $-20.59 (-21%) | random pick · rug check ok (34/100 risk) | stop loss -22% |
| 16 Dec 11:02 | X Random Control | USELESS | $-2.15 (-2%) | random pick · rug check ok (1/100 risk) | random hold over |
| 16 Dec 09:52 | X Random Control | GIGA | $-5.76 (-6%) | random pick · rug check ok (1/100 risk) | random hold over |

Full trade log: `data/trades.csv`. Balance history: `data/equity.csv`.
