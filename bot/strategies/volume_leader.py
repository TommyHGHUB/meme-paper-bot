"""A: Volume Leader. Money follows volume: buy a top-5 token by 1h volume that is still rising. Liquid coins only, rising market only."""
from .common import standard_exits, window, min_price

NAME = "A Volume Leader"
MAX_POSITIONS = 2


def eligible(r):
    return r["liq"] >= 150_000 and r["age_h"] >= 24 and 500e3 <= r["mcap"] <= 500e6


def ranks(ctx):
    """Rank this bot's own universe by 1h volume (cached per run)."""
    if "vl_rank" not in ctx:
        el = sorted((x for x in ctx["rows"] if eligible(x)), key=lambda x: x["vol_h1"], reverse=True)
        ctx["vl_rank"] = {x["pair"]: i + 1 for i, x in enumerate(el)}
    return ctx["vl_rank"]


def should_enter(r, ctx):
    if not ctx["risk_on"]:
        return None  # momentum only works when the meme market is rising
    if not eligible(r) or ranks(ctx).get(r["pair"], 99) > 5:
        return None
    if not (r["pc_h1"] > 2 and r["pc_m5"] >= 0 and r["b_h1"] > r["s_h1"]):
        return None
    low6 = min_price(window(ctx["hist"].get(r["pair"], []), 360, 0, ctx["now"]))
    if low6 and r["price"] > low6 * 1.6:
        return None  # already 60%+ above its 6h low: too late
    return (f"top-{ranks(ctx)[r['pair']]} by 1h volume, +{r['pc_h1']:.0f}% 1h, buys>sells", {})


def should_exit(pos, r, ctx):
    reason = standard_exits(pos, r, ctx["now"], tp=0.40, sl=0.15, max_hold_min=240, trail_after=0.20, trail_pct=0.12)
    if reason:
        return reason, 1.0
    if ranks(ctx).get(r["pair"], 99) > 10:
        return "dropped out of top 10 by volume", 1.0
    return None
