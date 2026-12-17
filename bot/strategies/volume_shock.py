"""I: Volume Shock. Catch the first 5 minutes of a sudden burst: 3x normal volume, mostly buyers, price just starting to move. Quick in, quick out. Rising market only."""
from .common import window, standard_exits

NAME = "I Volume Shock"
MAX_POSITIONS = 3


def should_enter(r, ctx):
    if not ctx["risk_on"] or not (r["liq"] >= 250_000 and r["age_h"] >= 24):
        return None
    base = window(ctx["hist"].get(r["pair"], []), 120, 10, ctx["now"])
    if len(base) < 6:
        return None
    avg = sum(x["vol_m5"] for x in base) / len(base)
    if r["vol_m5"] >= max(3 * avg, 3_000) and 1.5 <= r["pc_m5"] <= 15 and r["s_m5"] >= 1 and r["b_m5"] >= 1.3 * r["s_m5"]:
        return (f"5m volume {r['vol_m5'] / max(avg, 1):.1f}x normal, +{r['pc_m5']:.0f}% in 5m, buyers {r['b_m5']:.0f} vs {r['s_m5']:.0f}", {})
    return None


def should_exit(pos, r, ctx):
    reason = standard_exits(pos, r, ctx["now"], tp=0.15, sl=0.07, max_hold_min=60, trail_after=0.08, trail_pct=0.05)
    return (reason, 1.0) if reason else None
