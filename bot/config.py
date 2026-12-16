"""Settings for the paper-trading simulator. Fake money only."""

START_BALANCE = 1000.0       # fake USD per bot
MAX_POSITION_PCT = 0.20      # max 20% of equity per position (raised from 10% on 16 Dec, Tommy)
MAX_OPEN_POSITIONS = 4       # per bot (strategies set 2-3); 4 x 20% keeps 20%+ in cash
COOLDOWN_SECONDS = 3 * 3600  # no re-entry on the same token for 3 hours
MIN_LIQUIDITY = 20_000       # never trade below this

FEE_PER_SIDE = 0.01          # 1% per buy and per sell


def slippage(liquidity_usd: float) -> float:
    """Slippage per side, by pool liquidity."""
    if liquidity_usd > 1_000_000:
        return 0.005
    if liquidity_usd > 250_000:
        return 0.015
    if liquidity_usd > 50_000:
        return 0.03
    return 0.06


RUG_LIQUIDITY_DROP = 0.80    # liquidity down 80%+ from entry = rug, position worth 0
RUG_MISSING_SECONDS = 30 * 60  # token missing from the feed 30+ minutes = rug

HISTORY_HOURS = 80           # how much snapshot history strategies can see
UNIVERSE_CAP = 300           # max tokens tracked
UNIVERSE_DROP_AFTER = 24 * 3600  # drop tokens that stayed below MIN_LIQUIDITY this long

# Test calendar (UTC dates). Weeks 1-2 tuning allowed, weeks 3-6 locked.
TEST_START = "2026-12-16"
TUNING_DAYS = 14
LOCKED_DAYS = 28

# Pass bar, judged on trades closed in the locked window only.
PASS_MIN_TRADES = 50
PASS_BEAT_CONTROL_PCT = 10.0   # must beat control by 10% of starting balance
PASS_MIN_PROFITABLE_WEEKS = 3  # out of the 4 locked weeks
PASS_MAX_DRAWDOWN_PCT = 35.0

# Big, liquid meme coins found via search (for the mean-reversion bot).
BIG_MEME_QUERIES = ["bonk", "wif", "popcat", "fartcoin", "pengu", "trump",
                    "mew", "giga", "moodeng", "pnut", "spx", "useless",
                    "dog", "cat", "pepe", "frog", "inu", "ai", "moon", "elon",
                    "meme", "pump", "sol", "baby", "chill", "goat", "hippo", "penguin"]
DISCOVERY_MIN_LIQ = 100_000   # search finds coins with at least this much liquidity

# Risk rules shared by every bot (control included, so the comparison stays fair)
MIN_LIQ_TO_MCAP = 0.02        # pool must hold 2%+ of market cap, else too easy to dump on
MAX_PUMP_24H = 300            # skip coins up 300%+ in 24h: pump-and-dump territory
TARGET_VOL_10M = 0.04         # volatility-scaled sizing: full size only for calmer coins
MIN_SIZE_FACTOR = 0.3
DAILY_LOSS_LIMIT = 0.10       # bot stops opening trades for the day after -10% from day start (was 6% at 10% sizing)
LOSS_STREAK = 4               # after 4 losses in a row ...
LOSS_STREAK_PAUSE = 2 * 3600  # ... pause new entries for 2 hours

# "Real coin" filter (16 Dec fix): the hourly search pulled in dozens of fake pools
# (e.g. fake "SOL"/"PEPE" tokens with $2bn "liquidity" and zero trades). They froze the
# market-mood reading at 0% and beat real coins in the copycat check. Ignore them.
QUOTE_SYMBOLS = {"SOL", "WSOL", "SOLANA", "USDC", "USDT", "USD1", "PYUSD", "CASH"}
REAL_MIN_VOL_24H = 25_000     # at least $25k traded in 24h
REAL_MIN_TXNS_24H = 100       # at least 100 trades in 24h
REAL_MAX_LIQ_TO_MCAP = 0.6    # pool bigger than 60% of market cap = fake/seeded pool
RISK_ON_BREADTH = -2.0        # market mood: "rising" unless the median liquid meme is down 2%+ over 6h
