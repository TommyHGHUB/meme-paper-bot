"""M: Steady Climber. Buy coins that rose every hour for 4 hours in a row without any wild jump: slow, steady buying tends to last longer than spikes."""
from .common import row_ago, standard_exits, gain

NAME = "M Steady Climber"
MAX_POSITIONS = 3


def should_enter(r, ctx):
    if not (r["liq"] >= 100_000 and r["mcap"] >= 1e6 and r["age_h"] >= 48):
        return None
    hist, now = ctx["hist"].get(r["pair"], []), ctx["now"]
    steps = [row_ago(hist, m, now) for m in (240, 180, 120, 60)]
    if None in steps:
        return None
    px = [s["price"] for s in steps] + [r["price"]]
    if 0 in px or any(b <= a or b > a * 1.15 for a, b in zip(px, px[1:])):
        return None
    total = px[-1] / px[0] - 1
    if 0.08 <= total <= 0.50:
        return (f"higher every hour for 4h, +{total:.0%} total, no jump over 15%", {})
    return None


def should_exit(pos, r, ctx):
    reason = standard_exits(pos, r, ctx["now"], sl=0.08, max_hold_min=24 * 60, trail_after=0.08, trail_pct=0.08)
    if reason:
        return reason, 1.0
    prev = row_ago(ctx["hist"].get(r["pair"], []), 60, ctx["now"])
    if prev and r["price"] < prev["price"] * 0.95 and ctx["now"] - pos["opened"] >= 3600:
        return f"broke the staircase {gain(pos, r['price']):+.0%}", 1.0
    return None
