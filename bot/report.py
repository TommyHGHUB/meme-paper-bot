"""Writes REPORT.md: live status, every bot including losers, and the pass/fail verdict."""
import csv
import os
from datetime import datetime, timezone, timedelta

from . import config
from .data import DATA
from .engine import TRADES, EQUITY, CONTROL, bot_names
from .strategies import NOOB

ROOT = os.path.dirname(DATA)
START = datetime.strptime(config.TEST_START, "%Y-%m-%d").replace(tzinfo=timezone.utc)
LOCK_FROM = START + timedelta(days=config.TUNING_DAYS)
LOCK_TO = LOCK_FROM + timedelta(days=config.LOCKED_DAYS)


def _t(ts):
    return datetime.fromtimestamp(int(float(ts)), timezone.utc)


def _read(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def _dd(values):
    peak, worst = 0, 0
    for v in values:
        peak = max(peak, v)
        if peak:
            worst = max(worst, (peak - v) / peak * 100)
    return worst


def stats(trades, curve):
    pnl = [float(t["pnl_usd"]) for t in trades]
    wins = [p for p in pnl if p > 0]
    losses = [p for p in pnl if p <= 0]
    return {
        "trades": len(pnl), "pnl": sum(pnl),
        "win": len(wins) / len(pnl) * 100 if pnl else 0,
        "avg_win": sum(wins) / len(wins) if wins else 0,
        "avg_loss": sum(losses) / len(losses) if losses else 0,
        "worst": min(pnl) if pnl else 0,
        "no_best": sum(pnl) - max(max(pnl), 0) if pnl else 0,
        "costs": sum(float(t["costs_usd"]) for t in trades),
        "rugs": sum(1 for t in trades if t["exit_reason"].startswith("RUG")),
        "dd": _dd(curve),
    }


def write(st, now, n_pairs, universe_size):
    trades = _read(TRADES)
    eq = _read(EQUITY)
    names = bot_names()
    nowdt = _t(now)
    phase = ("Not started" if nowdt < START else "Weeks 1-2: tuning allowed" if nowdt < LOCK_FROM
             else "Weeks 3-6: LOCKED, no changes" if nowdt < LOCK_TO else "Test finished")

    L = ["# Meme coin paper-trading bot: live report", "",
         "**FAKE MONEY ONLY.** No wallet, no exchange, no real trades. Prices are real (DexScreener).", "",
         f"Updated: {nowdt:%a %d %b %Y %H:%M} UTC · Phase: **{phase}** · Tracking {n_pairs} pairs ({universe_size} tokens)",
         "", "Costs counted on every trade: 1% fee each way, 0.5-6% slippage each way by liquidity, rugs = -100%.", "",
         "## Bots now", "",
         "| Bot | Balance | Return | Open | Closed trades | Win rate | Net P&L | P&L without best trade | Costs paid | Rugs | Max drawdown |",
         "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    all_stats = {}
    for n in names:
        tr = [t for t in trades if t["bot"] == n]
        curve = [float(r[n]) for r in eq if r.get(n)]
        s = stats(tr, curve)
        all_stats[n] = s
        bal = float(eq[-1][n]) if eq else config.START_BALANCE
        ret = (bal / config.START_BALANCE - 1) * 100
        L.append(f"| {n} | ${bal:,.2f} | {ret:+.1f}% | {len(st['bots'][n]['positions'])} | {s['trades']} | "
                 f"{s['win']:.0f}% | ${s['pnl']:+,.2f} | ${s['no_best']:+,.2f} | ${s['costs']:,.2f} | {s['rugs']} | {s['dd']:.1f}% |")
    total = sum(float(eq[-1][n]) for n in names) if eq else config.START_BALANCE * len(names)
    L += ["", f"All {len(names)} bots combined: ${total:,.2f} from ${config.START_BALANCE * len(names):,.0f} "
          f"({(total / (config.START_BALANCE * len(names)) - 1) * 100:+.1f}%).", ""]

    # weekly P&L
    L += ["## Weekly P&L (closed trades)", ""]
    weeks = sorted({(_t(t["closed"]) - START).days // 7 + 1 for t in trades})
    if weeks:
        L += ["| Bot | " + " | ".join(f"Wk {w}" for w in weeks) + " |", "| --- |" + " ---: |" * len(weeks)]
        for n in names:
            cells = []
            for w in weeks:
                v = sum(float(t["pnl_usd"]) for t in trades if t["bot"] == n and (_t(t["closed"]) - START).days // 7 + 1 == w)
                cells.append(f"${v:+,.2f}")
            L.append(f"| {n} | " + " | ".join(cells) + " |")
    else:
        L.append("No closed trades yet.")
    L.append("")

    # verdict on the locked window
    L += ["## Verdict (locked weeks 3-6 only)", "",
          f"Locked window: {LOCK_FROM:%d %b} to {LOCK_TO:%d %b %Y}. A bot passes only if it meets every rule: "
          f"{config.PASS_MIN_TRADES}+ trades, positive after costs, beats the control by {config.PASS_BEAT_CONTROL_PCT:.0f}% of "
          f"starting balance, beats the TikTok noob benchmark, still positive without its best trade, profitable in {config.PASS_MIN_PROFITABLE_WEEKS} of 4 weeks, "
          f"max drawdown under {config.PASS_MAX_DRAWDOWN_PCT:.0f}%.", ""]
    locked = [t for t in trades if LOCK_FROM <= _t(t["closed"]) < LOCK_TO]
    if nowdt < LOCK_FROM:
        L.append("Not judged yet. Results before the locked window don't count.")
    else:
        ctrl = sum(float(t["pnl_usd"]) for t in locked if t["bot"] == CONTROL)
        noob = sum(float(t["pnl_usd"]) for t in locked if t["bot"] == NOOB)
        L += ["| Bot | Verdict | Why |", "| --- | --- | --- |"]
        for n in [x for x in names if x not in (CONTROL, NOOB)]:
            tr = [t for t in locked if t["bot"] == n]
            curve = [float(r[n]) for r in eq if LOCK_FROM <= _t(r["ts"]) < LOCK_TO]
            s = stats(tr, curve)
            wk = [sum(float(t["pnl_usd"]) for t in tr if (_t(t["closed"]) - LOCK_FROM).days // 7 == i) for i in range(4)]
            fails = []
            if s["trades"] < config.PASS_MIN_TRADES: fails.append(f"only {s['trades']} trades")
            if s["pnl"] <= 0: fails.append("lost money after costs")
            if s["pnl"] - ctrl < config.START_BALANCE * config.PASS_BEAT_CONTROL_PCT / 100: fails.append("didn't beat control by enough")
            if s["pnl"] <= noob: fails.append("didn't beat the noob trader")
            if s["no_best"] <= 0: fails.append("negative without its best trade")
            if sum(1 for v in wk if v > 0) < config.PASS_MIN_PROFITABLE_WEEKS: fails.append("not profitable in 3 of 4 weeks")
            if s["dd"] >= config.PASS_MAX_DRAWDOWN_PCT: fails.append(f"drawdown {s['dd']:.0f}%")
            done = nowdt >= LOCK_TO
            verdict = "PASS" if not fails and done else ("FAIL" if fails and done else "In progress")
            L.append(f"| {n} | {verdict} | {'; '.join(fails) or 'meeting every rule so far'} |")
        L += ["", f"Warning: with {len(names) - 2} strategies tested, one can look good by luck. A pass means more paper testing, never real money."]
    L.append("")

    # open positions
    L += ["## Open positions", ""]
    rows = []
    for n in names:
        for pair, p in st["bots"][n]["positions"].items():
            g = (p["last_price"] / p["entry_price"] - 1) * 100
            rows.append(f"| {n} | {p['sym']} | {_t(p['opened']):%d %b %H:%M} | {g:+.1f}% | ${p['cost']:.2f} | {p['reason']} |")
    L += (["| Bot | Token | Opened (UTC) | Move | Stake | Why it bought |", "| --- | --- | --- | ---: | ---: | --- |"] + rows) if rows else ["None."]
    L.append("")

    # latest trades
    L += ["## Last 25 closed trades", ""]
    if trades:
        L += ["| Closed (UTC) | Bot | Token | P&L | Why in | Why out |", "| --- | --- | --- | ---: | --- | --- |"]
        for t in reversed(trades[-25:]):
            L.append(f"| {_t(t['closed']):%d %b %H:%M} | {t['bot']} | {t['sym']} | ${float(t['pnl_usd']):+.2f} ({float(t['pnl_pct']):+.0f}%) | "
                     f"{t['entry_reason']} | {t['exit_reason']} |")
    else:
        L.append("None yet.")
    L += ["", "Full trade log: `data/trades.csv`. Balance history: `data/equity.csv`."]

    with open(os.path.join(ROOT, "REPORT.md"), "w") as f:
        f.write("\n".join(L) + "\n")


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return v


def _downsample(points, n=300):
    if len(points) <= n:
        return points
    step = len(points) / n
    out = [points[int(i * step)] for i in range(n)]
    out[-1] = points[-1]
    return out


def write_live(st, now, n_pairs, universe_size):
    """docs/live.json: everything the dashboard shows."""
    import json
    from . import config as C
    from .engine import sell_value
    from .strategies import STRATEGIES
    trades = [{k: _num(v) for k, v in t.items()} for t in _read(TRADES)]
    eq = _read(EQUITY)
    names = bot_names()
    desc = {s.NAME: (s.__doc__ or "").strip().split(". ", 1)[-1] for s in STRATEGIES}
    desc[CONTROL] = "Random picks with the same sizing and costs. The luck baseline every bot must beat."
    bots = []
    for n in names:
        tr = [t for t in trades if t["bot"] == n]
        curve = [float(r[n]) for r in eq if r.get(n)]
        s = stats([{k: str(v) for k, v in t.items()} for t in tr], curve)
        b = st["bots"][n]
        bal = curve[-1] if curve else C.START_BALANCE
        bots.append({"name": n, "id": n[0], "desc": desc.get(n, ""), "balance": bal, "cash": b["cash"],
                     "ret": (bal / C.START_BALANCE - 1) * 100, "open": len(b["positions"]),
                     "pending": len(b["orders"]), **s,
                     "curve": _downsample([[int(r["ts"]), float(r[n])] for r in eq if r.get(n)])})
    positions = []
    for n in names:
        for pair, p in st["bots"][n]["positions"].items():
            value = sell_value(p["qty"], p["last_price"], p["last_liq"])
            positions.append({"bot": n, "sym": p["sym"], "token": p["token"], "pair": pair, "opened": p["opened"],
                              "entry_price": p["entry_price"], "last_price": p["last_price"],
                              "move_pct": (p["last_price"] / p["entry_price"] - 1) * 100,
                              "peak_pct": (p["peak"] / p["entry_price"] - 1) * 100,
                              "stake": p["cost"], "value": value, "upnl": value - p["cost"],
                              "entry_liq": p["entry_liq"], "liq": p["last_liq"], "entry_mcap": p.get("entry_mcap", 0),
                              "fees_in": p.get("fee_in", 0), "slip_in": p.get("slip_in", 0),
                              "reason": p["reason"], "meta": {k: v for k, v in p["meta"].items() if isinstance(v, (int, float))}})
    orders = [{"bot": n, **{k: o.get(k) for k in ("side", "pair", "sym", "usd", "reason", "fraction")}}
              for n in names for o in st["bots"][n]["orders"]]
    nowdt = _t(now)
    phase = ("Pre-start" if nowdt < START else "Tuning (wk 1-2)" if nowdt < LOCK_FROM
             else "Locked (wk 3-6)" if nowdt < LOCK_TO else "Finished")
    live = {"updated": now, "phase": phase, "pairs": n_pairs, "universe": universe_size,
            "start": config.TEST_START, "lock_from": LOCK_FROM.strftime("%Y-%m-%d"), "lock_to": LOCK_TO.strftime("%Y-%m-%d"),
            "start_balance": C.START_BALANCE, "breadth": st.get("breadth", 0), "fee": C.FEE_PER_SIDE, "bots": bots, "positions": positions,
            "orders": orders, "trades": trades[-500:], "total_trades": len(trades)}
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    with open(os.path.join(ROOT, "docs", "live.json"), "w") as f:
        json.dump(live, f, separators=(",", ":"))
