"""E: Buy Pressure. Buy when buyers clearly outnumber sellers on real size and rising volume. Skips likely wash trading. Rising market only."""
from .common import ratio, standard_exits

NAME = "E Buy Pressure"
MAX_POSITIONS = 3


def should_enter(r, ctx):
    if not (r["liq"] >= 150_000 and 500e3 <= r["mcap"] <= 200e6 and r["age_h"] >= 12):
        return None
    if not ctx["risk_on"]:
        return None
    if r["vol_h1"] > 5 * r["vol_h6"] / 6 and abs(r["pc_h1"]) < 5:
        return None  # huge volume but price barely moving: classic wash-trading sign
    if not r["s_m5"]:
        return None  # zero sellers is not pressure, it is a warning sign
    h1, m5 = ratio(r["b_h1"], r["s_h1"]), ratio(r["b_m5"], r["s_m5"])
    txns = r["b_h1"] + r["s_h1"]
    if h1 >= 1.2 and m5 >= 1.2 and r["vol_h1"] >= 1.2 * r["vol_h6"] / 6 \
            and txns and r["vol_h1"] / txns >= 75 and 2 <= r["pc_h1"] <= 40:
        return (f"buy/sell {h1:.1f}x (1h) {m5:.1f}x (5m), avg trade ${r['vol_h1'] / txns:.0f}", {"weak": 0})
    return None


def should_exit(pos, r, ctx):
    reason = standard_exits(pos, r, ctx["now"], tp=0.30, sl=0.12, max_hold_min=120, trail_after=0.12, trail_pct=0.08)
    if reason:
        return reason, 1.0
    if ratio(r["b_m5"], r["s_m5"]) < 1.0:
        pos["meta"]["weak"] = pos["meta"].get("weak", 0) + 1
        if pos["meta"]["weak"] >= 3 and ctx["now"] - pos["opened"] >= 1800:
            return "sellers took over (3 checks)", 1.0
    else:
        pos["meta"]["weak"] = 0
    return None
