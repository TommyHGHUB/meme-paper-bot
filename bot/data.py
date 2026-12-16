"""Snapshots: fetch, store as daily CSV files, load history."""
import csv
import gzip
import json
import os
import time
from datetime import datetime, timezone

from . import config, dex

DATA = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
SNAP_DIR = os.path.join(DATA, "snapshots")
UNIVERSE = os.path.join(DATA, "universe.json")

FIELDS = ["ts", "pair", "token", "sym", "price", "liq", "mcap", "age_h",
          "vol_m5", "vol_h1", "vol_h6", "vol_h24",
          "pc_m5", "pc_h1", "pc_h6", "pc_h24",
          "b_m5", "s_m5", "b_h1", "s_h1", "b_h24", "s_h24"]
NUM = FIELDS[4:]


def _day(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")


def _row_from_pair(p, now):
    def g(d, k):
        return (p.get(d) or {}).get(k) or 0
    created = p.get("pairCreatedAt") or 0
    age_h = round((now - created / 1000) / 3600, 2) if created else 9999
    return {
        "ts": now, "pair": p["pairAddress"], "token": p["baseToken"]["address"],
        "sym": (p["baseToken"].get("symbol") or "?")[:20],
        "price": float(p.get("priceUsd") or 0),
        "liq": round(g("liquidity", "usd")), "mcap": round(p.get("marketCap") or p.get("fdv") or 0),
        "age_h": age_h,
        "vol_m5": round(g("volume", "m5")), "vol_h1": round(g("volume", "h1")),
        "vol_h6": round(g("volume", "h6")), "vol_h24": round(g("volume", "h24")),
        "pc_m5": g("priceChange", "m5"), "pc_h1": g("priceChange", "h1"),
        "pc_h6": g("priceChange", "h6"), "pc_h24": g("priceChange", "h24"),
        "b_m5": (p.get("txns") or {}).get("m5", {}).get("buys", 0),
        "s_m5": (p.get("txns") or {}).get("m5", {}).get("sells", 0),
        "b_h1": (p.get("txns") or {}).get("h1", {}).get("buys", 0),
        "s_h1": (p.get("txns") or {}).get("h1", {}).get("sells", 0),
        "b_h24": (p.get("txns") or {}).get("h24", {}).get("buys", 0),
        "s_h24": (p.get("txns") or {}).get("h24", {}).get("sells", 0),
    }


def load_universe():
    if os.path.exists(UNIVERSE):
        with open(UNIVERSE) as f:
            return json.load(f)
    return {}


def save_universe(u):
    with open(UNIVERSE, "w") as f:
        json.dump(u, f, indent=0, sort_keys=True)


def take_snapshot(now=None):
    """Discover tokens, fetch pair data, append to today's CSV. Returns rows."""
    now = int(now or time.time())
    os.makedirs(DATA, exist_ok=True)
    u = load_universe()
    new = dex.discover_tokens()
    meta_path = os.path.join(DATA, "meta.json")
    meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
    hourly = now - meta.get("last_search", 0) >= 3600
    new |= dex.discover_active(hourly)
    if hourly:  # big-meme search about hourly
        new |= dex.search_big_memes(config.BIG_MEME_QUERIES, config.DISCOVERY_MIN_LIQ)
        meta["last_search"] = now
        with open(meta_path, "w") as f:
            json.dump(meta, f)
    for t in new:
        u.setdefault(t, {"first_seen": now, "last_ok": now})
    pairs = dex.pairs_for_tokens(u.keys())
    rows = []
    for token, p in pairs.items():
        if not p.get("priceUsd"):
            continue
        r = _row_from_pair(p, now)
        if r["liq"] >= config.MIN_LIQUIDITY and r["vol_h24"] >= config.REAL_MIN_VOL_24H:
            u[token]["last_ok"] = now
            u[token]["sym"] = r["sym"]
        rows.append(r)
    # prune dead tokens, then cap by 24h volume (fake pools have huge "liquidity" but no trades)
    fake = {r["token"] for r in rows if r["sym"].strip().upper() in config.QUOTE_SYMBOLS
            or (r["mcap"] > 0 and r["liq"] / r["mcap"] > config.REAL_MAX_LIQ_TO_MCAP)}
    u = {t: v for t, v in u.items() if t not in fake}  # fake/seeded pools: drop at once
    vol = {r["token"]: r["vol_h24"] if r["liq"] >= config.MIN_LIQUIDITY else 0 for r in rows}
    u = {t: v for t, v in u.items() if now - v.get("last_ok", now) < config.UNIVERSE_DROP_AFTER}
    if len(u) > config.UNIVERSE_CAP:
        keep = sorted(u, key=lambda t: vol.get(t, 0), reverse=True)[:config.UNIVERSE_CAP]
        u = {t: u[t] for t in keep}
    save_universe(u)
    write_rows(rows, now)
    print(f"[snapshot] {len(rows)} pairs, universe {len(u)}")
    return rows


def write_rows(rows, now):
    os.makedirs(SNAP_DIR, exist_ok=True)
    path = os.path.join(SNAP_DIR, _day(now) + ".csv")
    new_file = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            w.writeheader()
        for r in rows:
            w.writerow(r)
    # compress finished days to keep the repo small
    today = _day(now)
    for name in os.listdir(SNAP_DIR):
        if name.endswith(".csv") and name[:-4] < today:
            src = os.path.join(SNAP_DIR, name)
            with open(src, "rb") as fi, gzip.open(src + ".gz", "wb") as fo:
                fo.write(fi.read())
            os.remove(src)


def load_history(now, hours=config.HISTORY_HOURS):
    """{pair: [rows sorted by ts]} for the last `hours`."""
    since = now - hours * 3600
    hist = {}
    if not os.path.isdir(SNAP_DIR):
        return hist
    days = sorted(os.listdir(SNAP_DIR))
    for name in days:
        if name.split(".")[0] < _day(since):
            continue
        path = os.path.join(SNAP_DIR, name)
        opener = gzip.open if name.endswith(".gz") else open
        with opener(path, "rt", newline="") as f:
            for r in csv.DictReader(f):
                ts = int(r["ts"])
                if ts < since or ts > now:
                    continue
                r["ts"] = ts
                for k in NUM:
                    r[k] = float(r[k] or 0)
                hist.setdefault(r["pair"], []).append(r)
    for rows in hist.values():
        rows.sort(key=lambda r: r["ts"])
    return hist
