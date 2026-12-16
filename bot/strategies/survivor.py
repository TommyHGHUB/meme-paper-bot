"""B: Survivor. Buy young coins that survived the first dump and are making higher lows."""
from .common import window, max_price, min_price, row_ago, ratio, gain

NAME = "B Survivor"
MAX_POSITIONS = 3


def should_enter(r, ctx):
    if not (6 <= r["age_h"] <= 336 and r["liq"] >= 40_000 and 100e3 <= r["mcap"] <= 50e6):
        return None
    hist, now = ctx["hist"].get(r["pair"], []), ctx["now"]
    old = row_ago(hist, 360, now, tolerance=30)
    if old and r["liq"] < old["liq"] * 0.7:
        return None  # liquidity being pulled
    peak = max_price(hist)
    if not peak or r["price"] > peak * 0.75:
        return None  # has not dumped 25%+ from its high
    lows = [min_price(window(hist, a, b, now)) for a, b in ((90, 60), (60, 30), (30, 0))]
    if 0 in lows or not (lows[0] <= lows[1] <= lows[2]) or lows[0] == lows[2]:
        return None
    if ratio(r["b_h1"], r["s_h1"]) < 1.1 or r["vol_h1"] < 1.3 * r["vol_h24"] / 24:
        return None
    return (f"{(1 - r['price'] / peak):.0%} below high, two higher lows, volume picking up",
            {"stop": max(lows[2], 0), "entry_liq_check": r["liq"]})


def should_exit(pos, r, ctx):
    g = gain(pos, r["price"])
    stop = max(pos["meta"].get("stop", 0), pos["entry_price"] * 0.80)
    if r["price"] <= stop:
        return f"stop {g:+.0%}", 1.0
    if r["liq"] < pos["entry_liq"] * 0.75:
        return f"liquidity down 25% {g:+.0%}", 1.0
    if not pos["meta"].get("half_sold") and g >= 0.60:
        pos["meta"]["half_sold"] = True
        return f"take half profit {g:+.0%}", 0.5
    if pos["meta"].get("half_sold") and r["price"] <= pos["peak"] * 0.80:
        return f"trailing stop on runner {g:+.0%}", 1.0
    if ctx["now"] - pos["opened"] >= 12 * 3600:
        return f"time stop {g:+.0%}", 1.0
    return None
