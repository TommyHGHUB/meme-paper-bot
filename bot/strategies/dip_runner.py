"""C: Dip on Runner. Buy a strong runner after a 30-50% pullback on fading volume, when it turns up."""
from .common import window, max_price, min_price, history_minutes, gain

NAME = "C Dip on Runner"
MAX_POSITIONS = 3


def should_enter(r, ctx):
    if not (r["liq"] >= 250_000 and r["pc_h24"] >= 80 and r["age_h"] >= 12):
        return None
    hist, now = ctx["hist"].get(r["pair"], []), ctx["now"]
    if history_minutes(hist, now) < 360:
        return None
    high = max_price(window(hist, 1440, 0, now))
    if not high or not (0.50 * high <= r["price"] <= 0.70 * high):
        return None
    if r["vol_h1"] >= r["vol_h6"] / 6:
        return None  # selling not drying up
    if r["s_m5"] > 1.3 * r["b_m5"]:
        return None
    prev = window(hist, 40, 10, now)
    if not prev or r["price"] <= max_price(prev):
        return None  # no turn up yet
    low = min_price(window(hist, 360, 0, now))
    return (f"{(1 - r['price'] / high):.0%} pullback from 24h high, volume fading, reclaimed 30m high",
            {"target": min(high * 0.95, r["price"] * 1.35), "stop": max(low * 0.95, r["price"] * 0.85)})


def should_exit(pos, r, ctx):
    g = gain(pos, r["price"])
    if r["price"] >= pos["meta"]["target"]:
        return f"target hit {g:+.0%}", 1.0
    if r["price"] <= pos["meta"]["stop"]:
        return f"stop {g:+.0%}", 1.0
    if ctx["now"] - pos["opened"] >= 6 * 3600:
        return f"time stop {g:+.0%}", 1.0
    return None
