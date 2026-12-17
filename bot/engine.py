"""Paper-trading engine. Fake money only: nothing here places a real order.

Each run: fill last run's orders at this snapshot's price (simulates delay),
apply the rug rule, ask strategies for exits and entries, save state.
"""
import csv
import json
import os
import random

from . import config, dex
from .data import DATA
from .strategies import STRATEGIES

STATE = os.path.join(DATA, "state.json")
TRADES = os.path.join(DATA, "trades.csv")
EQUITY = os.path.join(DATA, "equity.csv")
RUGCACHE = os.path.join(DATA, "rugcheck.json")
RUGCHECK = True  # set False in offline tests
CONTROL = "X Random Control"
TRADE_FIELDS = ["closed", "bot", "sym", "token", "pair", "opened", "hold_min", "fraction",
                "entry_price", "exit_price", "qty", "cost_usd", "proceeds_usd", "pnl_usd", "pnl_pct",
                "fees_usd", "slippage_usd", "costs_usd", "entry_liq", "exit_liq", "signal_price", "entry_mcap", "peak_pct",
                "entry_reason", "exit_reason"]


def bot_names():
    return [s.NAME for s in STRATEGIES] + [CONTROL]


def load_state():
    if os.path.exists(STATE):
        with open(STATE) as f:
            st = json.load(f)
    else:
        st = {"bots": {}}
    for name in bot_names():
        st["bots"].setdefault(name, {"cash": config.START_BALANCE, "positions": {}, "orders": [], "cooldown": {}})
    return st


def save_state(st):
    with open(STATE, "w") as f:
        json.dump(st, f, indent=1, sort_keys=True)


def _migrate_header(path, fields):
    """New bots added: rewrite the CSV with the new columns (old rows keep blanks for new bots)."""
    if not os.path.exists(path):
        return
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
        f.seek(0)
        header = next(csv.reader(f), [])
    if header == fields:
        return
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def _append(path, fields, row):
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if new:
            w.writeheader()
        w.writerow(row)


def sell_value(qty, price, liq):
    return qty * price * (1 - config.FEE_PER_SIDE - config.slippage(liq))


def equity(bot, latest):
    total = bot["cash"] + sum(o["usd"] for o in bot["orders"] if o["side"] == "buy")
    for pair, p in bot["positions"].items():
        r = latest.get(pair)
        price, liq = (r["price"], r["liq"]) if r else (p["last_price"], p["last_liq"])
        total += sell_value(p["qty"], price, liq)
    return total


_TOP_LIQ = {}


def _load_json(path):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {}


def real(r):
    """A coin people actually trade, not a fake or dead pool."""
    return (r["sym"].strip().upper() not in config.QUOTE_SYMBOLS and r["mcap"] > 0
            and r["vol_h24"] >= config.REAL_MIN_VOL_24H
            and r["b_h24"] + r["s_h24"] >= config.REAL_MIN_TXNS_24H
            and r["liq"] / r["mcap"] <= config.REAL_MAX_LIQ_TO_MCAP)


def safe(r):
    """Filters every bot shares: enough liquidity, not a fragile pool, not mid pump-and-dump, not a copycat."""
    return (r["liq"] >= config.MIN_LIQUIDITY and r["mcap"] > 0
            and r["liq"] / r["mcap"] >= config.MIN_LIQ_TO_MCAP and r["pc_h24"] < config.MAX_PUMP_24H
            and r["liq"] >= _TOP_LIQ.get(r["sym"].upper(), 0)
            and not (r["b_h1"] >= 20 and r["s_h1"] < 0.1 * r["b_h1"]))  # one-way buying, nobody selling: honeypot sign


def size_factor(hist):
    """Smaller positions in wilder coins (std dev of ~10-minute returns over the last 6 hours)."""
    px = [h["price"] for h in hist[-36:] if h["price"] > 0]
    if len(px) < 6:
        return 0.5
    rets = [px[i] / px[i - 1] - 1 for i in range(1, len(px))]
    m = sum(rets) / len(rets)
    vol = (sum((x - m) ** 2 for x in rets) / len(rets)) ** 0.5
    return max(config.MIN_SIZE_FACTOR, min(1.0, config.TARGET_VOL_10M / vol)) if vol else 1.0


def _close(name, bot, pair, fraction, r, reason, now, rug=False):
    p = bot["positions"][pair]
    qty = p["qty"] * fraction
    cost = p["cost"] * fraction
    if rug:
        price, proceeds, fee_out, slip_out, exit_liq = 0.0, 0.0, 0.0, 0.0, (r["liq"] if r else 0)
    else:
        price, exit_liq = r["price"], r["liq"]
        proceeds = sell_value(qty, price, r["liq"])
        fee_out = qty * price * config.FEE_PER_SIDE
        slip_out = qty * price * config.slippage(r["liq"])
    bot["cash"] += proceeds
    fee_in, slip_in = p.get("fee_in", 0) * fraction, p.get("slip_in", 0) * fraction
    fees, slips = fee_in + fee_out, slip_in + slip_out
    _append(TRADES, TRADE_FIELDS, {
        "closed": now, "bot": name, "sym": p["sym"], "token": p["token"], "pair": pair, "opened": p["opened"],
        "hold_min": round((now - p["opened"]) / 60), "fraction": round(fraction, 2),
        "entry_price": p["entry_price"], "exit_price": price, "qty": qty, "cost_usd": round(cost, 2),
        "proceeds_usd": round(proceeds, 2), "pnl_usd": round(proceeds - cost, 2),
        "pnl_pct": round((proceeds / cost - 1) * 100, 2) if cost else 0,
        "fees_usd": round(fees, 2), "slippage_usd": round(slips, 2), "costs_usd": round(fees + slips, 2),
        "entry_liq": p["entry_liq"], "exit_liq": exit_liq, "signal_price": p.get("signal_price") or "", "entry_mcap": p.get("entry_mcap", 0),
        "peak_pct": round((p["peak"] / p["entry_price"] - 1) * 100, 1),
        "entry_reason": p["reason"], "exit_reason": reason})
    if fraction >= 0.999:
        bot["streak"] = bot.get("streak", 0) + 1 if proceeds < cost else 0
        if bot["streak"] >= config.LOSS_STREAK:
            bot["pause_until"], bot["streak"] = now + config.LOSS_STREAK_PAUSE, 0
        del bot["positions"][pair]
        bot["cooldown"][p["token"]] = now
    else:
        p["qty"] -= qty
        p["cost"] -= cost
        p["fee_in"] = p.get("fee_in", 0) - fee_in
        p["slip_in"] = p.get("slip_in", 0) - slip_in


def run(rows, hist, now):
    st = load_state()
    latest = {r["pair"]: r for r in rows}
    rows = [r for r in rows if real(r)]  # strategies only ever see real coins
    liquid = sorted(rows, key=lambda r: r["liq"], reverse=True)[:40]
    h6 = sorted(r["pc_h6"] for r in liquid) or [0]
    breadth = h6[len(h6) // 2]  # median 6h move of the 40 most liquid memes
    ctx = {"now": now, "hist": hist, "rows": rows, "breadth": breadth, "risk_on": breadth > config.RISK_ON_BREADTH}
    top_liq = {}
    for r in rows:  # copycat filter: same ticker as a bigger coin
        top_liq[r["sym"].upper()] = max(top_liq.get(r["sym"].upper(), 0), r["liq"])
    global _TOP_LIQ
    _TOP_LIQ = top_liq
    rug_cache = _load_json(RUGCACHE)
    rug_cache = {k: v for k, v in rug_cache.items() if now - v["ts"] < 6 * 3600}
    rng = random.Random(now)
    strat = {s.NAME: s for s in STRATEGIES}

    for name, bot in st["bots"].items():
        # 1. fill last run's orders at this snapshot's price
        orders, bot["orders"] = bot["orders"], []
        for o in orders:
            r = latest.get(o["pair"])
            if o["side"] == "buy":
                if not r or r["liq"] < config.MIN_LIQUIDITY or r["price"] <= 0:
                    bot["cash"] += o["usd"]  # cancelled
                    continue
                slip = config.slippage(r["liq"])
                eff = r["price"] * (1 + config.FEE_PER_SIDE + slip)
                bot["positions"][o["pair"]] = {
                    "fee_in": o["usd"] * config.FEE_PER_SIDE / (1 + config.FEE_PER_SIDE + slip),
                    "slip_in": o["usd"] * slip / (1 + config.FEE_PER_SIDE + slip),
                    "entry_mcap": r["mcap"], "decided": o.get("decided", now), "signal_price": o.get("signal_price"),
                    "token": r["token"], "sym": r["sym"], "qty": o["usd"] / eff, "cost": o["usd"],
                    "entry_price": r["price"], "entry_liq": r["liq"], "opened": now, "peak": r["price"],
                    "last_price": r["price"], "last_liq": r["liq"], "last_seen": now,
                    "reason": o["reason"], "meta": o["meta"]}
            elif o["pair"] in bot["positions"] and r:
                _close(name, bot, o["pair"], o["fraction"], r, o["reason"], now)

        # 2. rug rule, then exits
        for pair in list(bot["positions"]):
            p = bot["positions"][pair]
            r = latest.get(pair)
            if r:
                p["last_seen"], p["last_price"], p["last_liq"] = now, r["price"], r["liq"]
                p["peak"] = max(p["peak"], r["price"])
            if (r and r["liq"] <= p["entry_liq"] * (1 - config.RUG_LIQUIDITY_DROP)) or \
                    (not r and now - p["last_seen"] >= config.RUG_MISSING_SECONDS):
                _close(name, bot, pair, 1.0, r, "RUG: liquidity gone, counted as -100%", now, rug=True)
                continue
            if not r:
                continue
            if name == CONTROL:
                g = r["price"] / p["entry_price"] - 1
                out = ("random hold over", 1.0) if now - p["opened"] >= p["meta"]["hold_min"] * 60 else \
                      ((f"stop loss {g:+.0%}", 1.0) if g <= -0.20 else None)
            else:
                out = strat[name].should_exit(p, r, ctx)
            if out:
                bot["orders"].append({"side": "sell", "pair": pair, "fraction": out[1], "reason": out[0]})

        # 3. entries
        selling = {o["pair"] for o in bot["orders"]}
        cap = config.MAX_OPEN_POSITIONS if name == CONTROL else min(config.MAX_OPEN_POSITIONS, strat[name].MAX_POSITIONS)
        eq_now = equity(bot, latest)
        day = now // 86400
        if bot.get("day") != day:
            bot["day"], bot["day_start"] = day, eq_now
        paused = eq_now < bot["day_start"] * (1 - config.DAILY_LOSS_LIMIT) or now < bot.get("pause_until", 0)
        size = eq_now * config.MAX_POSITION_PCT
        candidates = [] if paused else [r for r in rows if safe(r)]
        if name == CONTROL:
            # random picks from tokens the strategies could trade, about 1 in 6 checks
            pool = [r for r in candidates if r["liq"] >= 75_000 and r["age_h"] >= 6]
            candidates = [rng.choice(pool)] if pool and rng.random() < 0.17 else []
        for r in candidates:
            open_n = len(bot["positions"]) + sum(1 for o in bot["orders"] if o["side"] == "buy")
            if open_n >= cap or bot["cash"] < size * config.MIN_SIZE_FACTOR or size < 5:
                break
            if r["pair"] in bot["positions"] or r["pair"] in selling:
                continue
            if now - bot["cooldown"].get(r["token"], 0) < config.COOLDOWN_SECONDS:
                continue
            if name == CONTROL:
                sig = ("random pick", {"hold_min": rng.randint(15, 240)})
            else:
                sig = strat[name].should_enter(r, ctx)
            if sig:
                usd = size * size_factor(hist.get(r["pair"], []))
                if usd < 5 or bot["cash"] < usd:
                    continue
                if RUGCHECK:
                    ok, note = dex.rugcheck(r["token"], rug_cache, now)
                    if not ok:
                        print(f"[{name}] skipped {r['sym']}: {note}")
                        continue
                    sig = (sig[0] + " · " + note, sig[1])
                bot["cash"] -= usd
                bot["orders"].append({"side": "buy", "pair": r["pair"], "sym": r["sym"], "usd": usd, "reason": sig[0],
                                      "meta": sig[1], "decided": now, "signal_price": r["price"]})

        bot["cooldown"] = {t: ts for t, ts in bot["cooldown"].items() if now - ts < config.COOLDOWN_SECONDS}

    eq = {name: round(equity(bot, latest), 2) for name, bot in st["bots"].items()}
    _migrate_header(EQUITY, ["ts"] + bot_names())
    _append(EQUITY, ["ts"] + bot_names(), {"ts": now, **eq})
    with open(RUGCACHE, "w") as f:
        json.dump(rug_cache, f)
    st["last_run"] = now
    st["breadth"] = round(ctx["breadth"], 2)
    save_state(st)
    return st, eq
