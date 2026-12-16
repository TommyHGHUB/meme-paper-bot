"""L: Flash Dip. Buy a big, established coin after a sudden 5%+ drop in an hour that has just stopped, when the day overall is not a crash. Works in falling markets too."""
from .common import row_ago, standard_exits

NAME = "L Flash Dip"
MAX_POSITIONS = 3


def should_enter(r, ctx):
    if not (r["mcap"] >= 10e6 and r["liq"] >= 1_000_000 and r["age_h"] >= 72):
        return None
    if not (r["pc_h1"] <= -5 and r["pc_h24"] >= -15 and r["pc_m5"] >= 0):
        return None
    prev = row_ago(ctx["hist"].get(r["pair"], []), 60, ctx["now"])
    if prev and r["liq"] < prev["liq"] * 0.9:
        return None  # liquidity leaving with the drop
    return (f"{r['pc_h1']:.0f}% in 1h on a big coin, selling stopped", {})


def should_exit(pos, r, ctx):
    reason = standard_exits(pos, r, ctx["now"], tp=0.08, sl=0.07, max_hold_min=4 * 60)
    return (reason, 1.0) if reason else None
