"""J: Uptrend Pullback. In a coin that is up on the day, buy a short 2-12% dip once it stops falling. Smaller target, tighter stop."""
from .common import standard_exits

NAME = "J Uptrend Pullback"
MAX_POSITIONS = 3


def should_enter(r, ctx):
    if not (r["liq"] >= 250_000 and r["mcap"] >= 2e6 and r["age_h"] >= 48):
        return None
    if 6 <= r["pc_h24"] <= 150 and r["pc_h6"] >= -3 and -12 <= r["pc_h1"] <= -2 and r["pc_m5"] >= 0:
        return (f"+{r['pc_h24']:.0f}% on the day, dipped {r['pc_h1']:.0f}% in 1h, turning up", {})
    return None


def should_exit(pos, r, ctx):
    reason = standard_exits(pos, r, ctx["now"], tp=0.12, sl=0.08, max_hold_min=6 * 60)
    return (reason, 1.0) if reason else None
