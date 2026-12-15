"""F: Big Meme Mean Reversion. Large liquid memes only: buy a sharp 24h drop that has paused."""
from .common import row_ago, standard_exits, gain

NAME = "F Big Meme Mean Reversion"
MAX_POSITIONS = 2


def should_enter(r, ctx):
    if not (r["liq"] >= 2e6 and r["mcap"] >= 100e6 and r["age_h"] >= 720):
        return None
    if not (r["pc_h24"] <= -15 and r["pc_h1"] >= 0):
        return None
    prev = row_ago(ctx["hist"].get(r["pair"], []), 60, ctx["now"])
    if prev and r["s_h1"] > prev["s_h1"]:
        return None  # selling still rising
    before = r["price"] / (1 + r["pc_h24"] / 100)
    return (f"{r['pc_h24']:.0f}% in 24h, drop paused", {"target": min(r["price"] + (before - r["price"]) / 2, r["price"] * 1.12)})


def should_exit(pos, r, ctx):
    if r["price"] >= pos["meta"]["target"]:
        return f"bounce target {gain(pos, r['price']):+.0%}", 1.0
    reason = standard_exits(pos, r, ctx["now"], sl=0.10, max_hold_min=48 * 60)
    return (reason, 1.0) if reason else None
