# meme-paper-bot

A **paper-trading** simulator for Solana meme coin strategies. **Fake money only**: no wallet, no exchange, no keys, no real orders. Prices come from the free public DexScreener API.

**Live results: [REPORT.md](REPORT.md)** (refreshes about every 10 minutes).

## How it works

Every 10 minutes GitHub Actions runs `run.py`:

1. Takes a snapshot of ~250 Solana meme coin pairs (price, liquidity, volume, buys/sells) into `data/snapshots/`.
2. Fills the orders the bots placed last run at *this* run's price (simulates delay).
3. Applies costs: 1% fee each way, 0.5–6% slippage each way by liquidity. A token whose liquidity drops 80%+ (or vanishes for 30+ min) is a **rug: -100%**.
4. Asks each strategy for exits and entries. Each bot starts with $1,000 fake, max 20% per position (scaled down to 6% for the wildest coins), at most 2-4 positions at once.
5. Writes `REPORT.md`, `data/trades.csv` (every trade with reasons) and `data/equity.csv`.

## The bots

| Bot | Idea |
| --- | --- |
| A Volume Leader | Top-5 by 1h volume and still rising (rising market only) |
| B Survivor | 6h–14 day old coins that survived a 25%+ dump and are making higher lows |
| C Dip on Runner | Runner (+25% in 24h), 15–50% pullback on fading volume, turns back up |
| D Range Breakout | Breaks a tight 3h range on 1.7x volume (rising market only) |
| E Buy Pressure | Buyers outnumber sellers 1.2x on real trade size (rising market only) |
| F Bounce Back | Mid-size coins down 12–50% in 24h, once selling stops |
| G Big Coin Trend | Large coins ($30M+) trending up for a day+, ride up to 48h (rising market only) |
| H Liquidity Inflow | Pool liquidity up 20%+ in 6h with price rising |
| I Volume Shock | 5m volume 3x normal, mostly buyers, price just moving; out within 1h (rising market only) |
| J Uptrend Pullback | Up 6%+ on the day, 2-12% dip in the last hour, turning up |
| K Crowd Arriving | Trade count 2.5x normal, small average trade, buyers 1.2x (rising market only) |
| L Flash Dip | Big coin drops 5%+ in an hour while the day is not a crash; quick bounce |
| M Steady Climber | Higher every hour for 4h, +8-50% total, no single jump over 15% |
| N Noob Trader (benchmark) | TikTok beginner: buys any dip or big green candle, sells winners at +10%, panic-sells red candles, holds losers |
| X Random Control | Random picks: the luck baseline every bot must beat |

Rules live in `bot/strategies/`. Settings and the pass bar live in `bot/config.py`.

## Change log

- 16 Dec 2026 (tuning window): zero trades overnight. Causes: (1) fake pools (fake "SOL"/"PEPE" with $2bn "liquidity", no trades) froze the market-mood reading at 0% so A/D/E never switched on, and beat real coins in the copycat check; (2) GitHub ran the job every 45-90 min, not every 10, so history-based rules (B/C/D/F) never had data; (3) only ~15 tradeable coins. Fixes: real-coin filter, mood switch at -2%, each job loops a cycle every 10 min, GeckoTerminal discovery of actively traded coins, entry thresholds loosened (same strategy logic), re-entry cooldown 6h -> 3h. 11:00: after 3h of 10-min data, A and F traded but B/C/D/E had 0 entries; loosened those four again (B age to 14 days + 25% dump, C runner +25%, D 1.7x volume, E 1.2x buy/sell).
- 16 Dec 17:10 (Tommy asked for bigger bets): max position 10% -> 20% of balance for every bot including control; control max positions 5 -> 4; daily stop 6% -> 10% so one normal loss at the new size does not freeze a bot. Loss-streak pause, rug and fake-pool filters unchanged.
- 16 Dec 17:30 (Tommy asked to double the bots): added G-M, 7 new strategies built on the overnight research (momentum only in big coins, real money flowing into pools, buying-crowd breadth over wash volume, short reversals in big coins). Same $1,000, 20% sizing and shared safety rules. They start 16 Dec, so they have 2 weeks of tuning like the rest.
- 16 Dec 17:40 (Tommy): added N Noob Trader as a second benchmark next to the random control. The 13 strategy bots must now beat both; the verdict adds "beats the noob". Same sizing as everyone so the comparison is fair.
- 16 Dec 21:00 (night tuning, 22 trades): costs were the main drag. Pools under $250k cost ~7.5% round trip, so quick small-target bots lost before they started. J and I need $250k+ liquidity, L needs $1M+ (target 6% -> 8%), J target 10% -> 12%, E needs $150k+ and exits on sellers only after 3 checks and 30 min held (it was selling at -10% after 20 min of noise), D won't chase breaks more than 12% above the range (bought AgenC +31% and HODL +24% at the top) and allows a 3% wobble back into range, K needs $100k+.
- 17 Dec 02:15 (night tuning, 42 trades): STONK rugged and took -100% on both HEATSEEKER and TRIPWIRE ($394). Its sign was 98 buys and 0 sells, a honeypot. New shared safety rule for every bot: skip coins where sellers are under 10% of buyers in the last hour. E and I also need at least one seller in 5m. E and H gave back +26% and +15% peaks, so both now have trailing stops. H skips coins already up 40%+ in 6h. F was filling ~3% below its signal (catching falling knives), so it now needs the last hour up 1%+.

## Test plan

- Weeks 1–2 (from 16 Dec 2026): tuning allowed once, at the end of week 2. Write every change down.
- Weeks 3–6: **locked**. Only these weeks count.
- Pass bar: 50+ trades, positive after costs, beats control by 10% of starting balance, positive without its best trade, profitable in 3 of 4 weeks, max drawdown under 35%.

A pass means more paper testing. It never means real money.
