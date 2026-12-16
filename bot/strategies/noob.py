"""N: Noob Trader. A second benchmark: a beginner who learned from TikTok. Buys the dip with no plan, chases big green candles, sells winners too early, holds losers and panic-sells red candles."""
import random

NAME = "N Noob Trader"
MAX_POSITIONS = 3
BENCHMARK = True  # not a strategy under test: every bot should beat it


def should_enter(r, ctx):
    # Only looks at coins it has "heard of": busy coins that are moving
    if not (r["liq"] >= 50_000 and r["vol_h24"] >= 200_000):
        return None
    rng = random.Random(f"{ctx['now']}{r['pair']}")
    if rng.random() > 0.25:
        return None  # not on the app right now / scrolling past
    if -40 <= r["pc_h24"] <= -10:
        return (f"\"buy the dip\": down {-r['pc_h24']:.0f}% today, must be cheap", {})
    if r["pc_h1"] >= 20 or r["pc_h24"] >= 50:
        return (f"FOMO: +{max(r['pc_h1'], r['pc_h24']):.0f}%, everyone on TikTok is buying", {})
    return None


def should_exit(pos, r, ctx):
    g = r["price"] / pos["entry_price"] - 1
    if g >= 0.10:
        return f"\"secured the bag\" early {g:+.0%}", 1.0
    if g <= -0.12 and r["pc_m5"] <= -3:
        return f"panic-sold a red candle {g:+.0%}", 1.0
    if g <= -0.35:
        return f"finally gave up {g:+.0%}", 1.0
    if ctx["now"] - pos["opened"] >= 24 * 3600:
        return f"got bored {g:+.0%}", 1.0
    return None  # holding the loser: "it'll come back"
