from . import volume_leader, survivor, dip_runner, range_breakout, buy_pressure, mean_reversion
from . import big_trend, liquidity_inflow, volume_shock, shallow_pullback, crowd, flash_dip, staircase
from . import noob

STRATEGIES = [volume_leader, survivor, dip_runner, range_breakout, buy_pressure, mean_reversion,
              big_trend, liquidity_inflow, volume_shock, shallow_pullback, crowd, flash_dip, staircase,
              noob]
NOOB = noob.NAME
