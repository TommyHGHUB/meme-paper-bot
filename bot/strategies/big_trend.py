"""G: Big Coin Trend. Ride multi-day uptrends in large, liquid coins only, where research finds momentum actually holds. Rising market only."""
from .common import window, max_price, standard_exits

NAME = "G Big Coin Trend"
MAX_POSITIONS = 2


def should_enter(r, ctx):
    if not ctx["risk_on"] or not (r["mcap"] >= 30e6 and r["liq"] >= 300_000 and r["age_h"] >= 168):
        return None
    if not (r["pc_h24"] >= 8 and r["pc_h6"] >= 2 and r["pc_h1"] >= 0 and r["pc_h24"] <= 80):
        return None
    hi6 = max_price(window(ctx["hist"].get(r["pair"], []), 360, 0, ctx["now"]))
    if hi6 and r["price"] < hi6 * 0.97:
        return None  # not near its recent high: trend is stalling
    return (f"large coin trending: +{r['pc_h24']:.0f}% 24h, +{r['pc_h6']:.0f}% 6h, near 6h high", {})


def should_exit(pos, r, ctx):
    reason = standard_exits(pos, r, ctx["now"], sl=0.10, max_hold_min=48 * 60, trail_after=0.10, trail_pct=0.08)
    if reason:
        return reason, 1.0
    if r["pc_h6"] < -5:
        return f"trend broke (6h {r['pc_h6']:.0f}%)", 1.0
    return None
