"""F: Rubber Band. Buy mid-size coins after a hard down day once selling stops, for a bounce. Works in falling markets too."""
from .common import row_ago, standard_exits, gain

NAME = "F Bounce Back"
MAX_POSITIONS = 3

# Research: in crypto, smaller and less liquid coins tend to reverse after big daily moves
# (yesterday's losers beat yesterday's winners), while the largest coins show momentum.


def should_enter(r, ctx):
    if not (100_000 <= r["liq"] <= 1_500_000 and r["age_h"] >= 48 and r["mcap"] >= 1e6):
        return None
    if not (-45 <= r["pc_h24"] <= -20 and r["pc_h1"] >= 0 and r["pc_m5"] >= 0):
        return None
    prev = row_ago(ctx["hist"].get(r["pair"], []), 60, ctx["now"])
    if prev and r["s_h1"] > prev["s_h1"]:
        return None  # selling still rising
    if prev and r["liq"] < prev["liq"] * 0.9:
        return None  # liquidity leaving: could be a slow rug
    return (f"{r['pc_h24']:.0f}% in 24h, selling has stopped, liquidity steady", {})


def should_exit(pos, r, ctx):
    if r["liq"] < pos["entry_liq"] * 0.8:
        return f"liquidity leaving {gain(pos, r['price']):+.0%}", 1.0
    reason = standard_exits(pos, r, ctx["now"], tp=0.15, sl=0.12, max_hold_min=24 * 60)
    return (reason, 1.0) if reason else None
