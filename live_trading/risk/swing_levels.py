"""SL behind the previous swing, TP just before the second swing ahead."""
import logging
import os
from dataclasses import replace
from typing import Optional

from live_trading.risk.capital_manager import CapitalOutput, _calc_lot_size

PIVOT_BARS = 3           # candles on each side that confirm a swing
SL_BUFFER_ATR = 0.25     # room beyond the SL swing
MIN_SL_ATR = 1.0         # never place the SL closer than this
MAX_TRADE_RISK_PCT = float(os.environ.get("MAX_TRADE_RISK_PERCENT", "5"))
USD_PER_LOT = 100        # XAUUSD: 1 lot = 100 oz
log = logging.getLogger(__name__)
TP_BUFFER_ATR = 0.10     # stop short of the TP swing
MIN_SWING_GAP_ATR = 0.50  # closer levels count as one swing


def _swings(candles, high: bool) -> list:
    """Confirmed swing prices, oldest first."""
    out = []
    for i in range(PIVOT_BARS, len(candles) - PIVOT_BARS):
        window = candles[i - PIVOT_BARS:i + PIVOT_BARS + 1]
        if high and candles[i].high == max(c.high for c in window):
            out.append(candles[i].high)
        elif not high and candles[i].low == min(c.low for c in window):
            out.append(candles[i].low)
    return out


def swing_trade_params(base: CapitalOutput, direction: str, candles, atr: float,
                       bid: float, ask: float, balance: float,
                       risk_pct: float) -> Optional[CapitalOutput]:
    """Rebuild SL/TP/lot from the live quote. None means: do not trade."""
    if atr <= 0 or bid <= 0 or ask < bid:
        return None
    buy = direction == "BUY"
    sign = 1 if buy else -1
    entry = ask if buy else bid
    spread = ask - bid

    # previous swing: the most recent one on the losing side of the price
    stop = next((p for p in reversed(_swings(candles, high=not buy))
                 if (entry - p) * sign > 0), None)
    if stop is None:
        return None

    # swings ahead, nearest first
    levels = []
    for p in sorted(_swings(candles, high=buy), reverse=not buy):
        if (p - entry) * sign > 0 and (
                not levels or abs(p - levels[-1]) >= MIN_SWING_GAP_ATR * atr):
            levels.append(p)
    if len(levels) < 2:
        return None

    # a SELL closes at the ask, so both of its levels must allow for spread
    sl = stop - sign * SL_BUFFER_ATR * atr + (0 if buy else spread)
    tp = levels[1] - sign * TP_BUFFER_ATR * atr + (0 if buy else spread)
    if (entry - sl) * sign < MIN_SL_ATR * atr:
        sl = entry - sign * MIN_SL_ATR * atr
    sl, tp = round(sl, 2), round(tp, 2)
    risk = (entry - sl) * sign
    reward = (tp - entry) * sign
    if risk <= 0 or reward <= 0:
        return None

    lot, _ = _calc_lot_size(risk, balance, risk_pct)
    # the minimum lot can risk far more than risk_pct, so check the real amount
    real_risk = lot * risk * USD_PER_LOT
    if balance <= 0 or real_risk > balance * MAX_TRADE_RISK_PCT / 100:
        log.info(f"No trade: SL would risk ${real_risk:.2f}, above "
                 f"{MAX_TRADE_RISK_PCT:g}% of ${balance:.2f}")
        return None
    one_r = round(entry + sign * risk, 2)
    return replace(
        base, entry_price=round(entry, 2), stop_loss=sl, take_profit=tp,
        risk_reward_ratio=round(reward / risk, 2), lot_size=lot,
        risk_amount=round(real_risk, 2), sl_distance_usd=round(risk, 2),
        sl_distance_pips=round(risk * 100, 2), trailing_activation_at=one_r,
        break_even_at=one_r, break_even_sl=round(entry, 2),
        trailing_stop_distance=round(risk * 0.5, 2),
    )
