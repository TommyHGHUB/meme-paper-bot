"""K: Crowd Arriving. Buy when the number of trades jumps 2.5x above normal, mostly small buyers (real people, not one whale or a wash bot). Rising market only."""
from .common import ratio, standard_exits

NAME = "K Crowd Arriving"
MAX_POSITIONS = 3


def should_enter(r, ctx):
    if not ctx["risk_on"] or not (r["liq"] >= 100_000 and 300e3 <= r["mcap"] <= 50e6 and r["age_h"] >= 12):
        return None
    tx1, tx24 = r["b_h1"] + r["s_h1"], r["b_h24"] + r["s_h24"]
    if tx1 < 150 or tx1 < 2.5 * tx24 / 24:
        return None
    avg = r["vol_h1"] / tx1
    if not 30 <= avg <= 600:
        return None  # tiny = bot spam, huge = a few whales
    if r["vol_h1"] > 5 * r["vol_h6"] / 6 and abs(r["pc_h1"]) < 5:
        return None  # wash-trading sign
    if ratio(r["b_h1"], r["s_h1"]) >= 1.2 and 0 <= r["pc_h1"] <= 25:
        return (f"{tx1:.0f} trades in 1h ({tx1 / max(tx24 / 24, 1):.1f}x normal), avg ${avg:.0f}, buyers {ratio(r['b_h1'], r['s_h1']):.1f}x", {})
    return None


def should_exit(pos, r, ctx):
    reason = standard_exits(pos, r, ctx["now"], tp=0.25, sl=0.12, max_hold_min=180)
    if reason:
        return reason, 1.0
    if (r["b_m5"] + r["s_m5"]) * 12 < (r["b_h24"] + r["s_h24"]) / 24 and ctx["now"] - pos["opened"] >= 1800:
        return "crowd left", 1.0
    return None
