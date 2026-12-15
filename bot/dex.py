"""Read-only client for the free public DexScreener API. No keys, no trading."""
import json
import time
import urllib.parse
import urllib.request

BASE = "https://api.dexscreener.com"
_last_call = [0.0]


def get(path: str, retries: int = 3):
    url = BASE + path
    for attempt in range(retries):
        wait = 1.1 - (time.time() - _last_call[0])  # stay well under rate limits
        if wait > 0:
            time.sleep(wait)
        _last_call[0] = time.time()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "paper-sim/1.0", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # noqa: BLE001
            print(f"[dex] {path} failed ({e}), attempt {attempt + 1}")
            time.sleep(2 * (attempt + 1))
    return None


def discover_tokens():
    """Token addresses on Solana from the boosts and profiles feeds."""
    found = set()
    for path in ("/token-boosts/top/v1", "/token-boosts/latest/v1", "/token-profiles/latest/v1"):
        data = get(path) or []
        if isinstance(data, dict):
            data = [data]
        for item in data:
            if item.get("chainId") == "solana" and item.get("tokenAddress"):
                found.add(item["tokenAddress"])
    return found


def search_big_memes(queries, min_liq):
    found = set()
    for q in queries:
        data = get("/latest/dex/search?q=" + urllib.parse.quote(q)) or {}
        for p in data.get("pairs") or []:
            liq = (p.get("liquidity") or {}).get("usd") or 0
            if p.get("chainId") == "solana" and liq >= min_liq:
                found.add(p["baseToken"]["address"])
    return found


def pairs_for_tokens(addresses):
    """Best (most liquid) Solana pair for each token, 30 tokens per call."""
    addresses = list(addresses)
    best = {}
    for i in range(0, len(addresses), 30):
        chunk = addresses[i:i + 30]
        data = get("/tokens/v1/solana/" + ",".join(chunk)) or []
        for p in data:
            if p.get("chainId") != "solana":
                continue
            token = p["baseToken"]["address"]
            if token not in chunk:
                continue  # token is the quote side of this pair
            if (p.get("quoteToken") or {}).get("symbol") not in ("SOL", "WSOL", "USDC", "USDT"):
                continue
            liq = (p.get("liquidity") or {}).get("usd") or 0
            if token not in best or liq > ((best[token].get("liquidity") or {}).get("usd") or 0):
                best[token] = p
    return best


RUG_DANGER_WORDS = ("mint authority", "freeze authority", "top 10 holders", "single holder", "copycat", "rugged")


def rugcheck(token: str, cache: dict, now: int):
    """Free public RugCheck summary. Returns (ok, note). Cached 6h. Fails open if the API is down."""
    hit = cache.get(token)
    if hit and now - hit["ts"] < 6 * 3600:
        return hit["ok"], hit["note"]
    url = f"https://api.rugcheck.xyz/v1/tokens/{token}/report/summary"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "paper-sim/1.0", "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=15) as r:
            data = json.loads(r.read().decode("utf-8"))
    except Exception as e:  # noqa: BLE001
        print(f"[rugcheck] {token[:8]} failed ({e})")
        return True, "rug check unavailable"
    bad = [x.get("name", "") for x in data.get("risks") or []
           if x.get("level") == "danger" or any(w in x.get("name", "").lower() for w in RUG_DANGER_WORDS)]
    ok, note = (False, "rug check: " + ", ".join(bad)[:80]) if bad else (True, f"rug check ok ({data.get('score_normalised', '?')}/100 risk)")
    cache[token] = {"ts": now, "ok": ok, "note": note}
    return ok, note
