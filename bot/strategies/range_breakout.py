"""D: Range Breakout. Buy a break above a tight 2-3h range on 1.7x volume. Rising market only."""
from .common import window, max_price, min_price, standard_exits, gain

NAME = "D Range Breakout"
MAX_POSITIONS = 3


def should_enter(r, ctx):
    if not ctx["risk_on"] or not (r["liq"] >= 100_000 and r["age_h"] >= 24):
        return None
    hist, now = ctx["hist"].get(r["pair"], []), ctx["now"]
    rng = window(hist, 180, 10, now)
    if len(rng) < 6:
        return None
    hi, lo = max_price(rng), min_price(rng)
    if not lo or (hi - lo) / hi > 0.20:
        return None
    avg_m5 = sum(x["vol_m5"] for x in rng) / len(rng)
    if hi * 1.01 <= r["price"] <= hi * 1.12 and r["vol_m5"] >= 1.7 * avg_m5 and r["b_m5"] >= r["s_m5"]:
        return (f"broke {((r['price'] / hi) - 1):.0%} above 3h range on {r['vol_m5'] / max(avg_m5, 1):.1f}x volume",
                {"range_hi": hi, "target": r["price"] + 2 * (hi - lo)})
    return None


def should_exit(pos, r, ctx):
    g = gain(pos, r["price"])
    if r["price"] < pos["meta"]["range_hi"] * 0.97:
        return f"fell back into range {g:+.0%}", 1.0
    if r["price"] >= pos["meta"]["target"]:
        return f"target hit {g:+.0%}", 1.0
    reason = standard_exits(pos, r, ctx["now"], sl=0.10, max_hold_min=180, trail_after=0.15, trail_pct=0.10)
    return (reason, 1.0) if reason else None
