"""H: Liquidity Inflow. Buy when real money is being added to a coin's pool (liquidity up 20%+ in 6h) and price is rising with it, not just traded volume, which can be faked."""
from .common import row_ago, standard_exits, ratio, gain

NAME = "H Liquidity Inflow"
MAX_POSITIONS = 3


def should_enter(r, ctx):
    if not (r["liq"] >= 75_000 and r["age_h"] >= 24 and 500e3 <= r["mcap"] <= 100e6):
        return None
    old = row_ago(ctx["hist"].get(r["pair"], []), 360, ctx["now"], tolerance=30)
    if not old or not old["liq"] or not old["price"]:
        return None
    lg, pg = r["liq"] / old["liq"] - 1, r["price"] / old["price"] - 1
    if lg >= 0.20 and 0.05 <= pg <= 0.40 and ratio(r["b_h1"], r["s_h1"]) >= 1.0:
        return (f"pool liquidity +{lg:.0%} in 6h, price +{pg:.0%}", {})
    return None


def should_exit(pos, r, ctx):
    if r["liq"] < pos["entry_liq"] * 0.85:
        return f"liquidity leaving {gain(pos, r['price']):+.0%}", 1.0
    reason = standard_exits(pos, r, ctx["now"], tp=0.25, sl=0.12, max_hold_min=12 * 60, trail_after=0.10, trail_pct=0.08)
    return (reason, 1.0) if reason else None
