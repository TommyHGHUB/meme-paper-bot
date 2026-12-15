"""Helpers strategies use. Every helper only looks at history up to `now`."""


def window(hist, start_ago_min, end_ago_min, now):
    """Rows between start_ago and end_ago minutes before now (start > end)."""
    lo, hi = now - start_ago_min * 60, now - end_ago_min * 60
    return [r for r in hist if lo <= r["ts"] <= hi]


def history_minutes(hist, now):
    return (now - hist[0]["ts"]) / 60 if hist else 0


def max_price(rows):
    return max((r["price"] for r in rows), default=0)


def min_price(rows):
    return min((r["price"] for r in rows), default=0)


def row_ago(hist, minutes, now, tolerance=15):
    """Snapshot closest to `minutes` ago, within tolerance minutes."""
    target = now - minutes * 60
    best = None
    for r in hist:
        d = abs(r["ts"] - target)
        if d <= tolerance * 60 and (best is None or d < abs(best["ts"] - target)):
            best = r
    return best


def ratio(a, b):
    return a / b if b else (99.0 if a else 0.0)


def gain(pos, price):
    return price / pos["entry_price"] - 1


def standard_exits(pos, row, now, tp=None, sl=None, max_hold_min=None, trail_after=None, trail_pct=None):
    """Common take-profit / stop / trailing / time exits. Returns a reason or None."""
    g = gain(pos, row["price"])
    if sl is not None and g <= -sl:
        return f"stop loss {g:+.0%}"
    if tp is not None and g >= tp:
        return f"take profit {g:+.0%}"
    if trail_after is not None and pos["peak"] >= pos["entry_price"] * (1 + trail_after):
        if row["price"] <= pos["peak"] * (1 - trail_pct):
            return f"trailing stop {g:+.0%}"
    if max_hold_min is not None and now - pos["opened"] >= max_hold_min * 60:
        return f"time stop {g:+.0%}"
    return None
