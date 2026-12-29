"""SL behind the previous swing within a fixed band, TP at twice the SL."""
import logging
import os
from dataclasses import replace
from typing import Optional

from live_trading.risk.capital_manager import CapitalOutput, _calc_lot_size

PIVOT_BARS = 3           # candles on each side that confirm a swing
SL_BUFFER_ATR = 0.25     # room beyond the SL swing
PULLBACK_BARS = 3        # how long to wait for a better price
SL_MIN_USD = 6.0         # price distance; at 0.01 lot this is also the loss
SL_MAX_USD = 12.0        # farther than this waits for a pullback
TP_RR = 2.0              # so TP is 12 to 24
MAX_TRADE_RISK_PCT = float(os.environ.get("MAX_TRADE_RISK_PERCENT", "6"))
USD_PER_LOT = 100        # XAUUSD: 1 lot = 100 oz
log = logging.getLogger(__name__)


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


def swing_stop(direction: str, candles, atr: float,
               bid: float, ask: float) -> Optional[float]:
    """SL price behind the previous swing, or None if there is none."""
    if atr <= 0 or bid <= 0 or ask < bid:
        return None
    buy = direction == "BUY"
    sign = 1 if buy else -1
    entry = ask if buy else bid
    # previous swing: the most recent one on the losing side of the price
    stop = next((p for p in reversed(_swings(candles, high=not buy))
                 if (entry - p) * sign > 0), None)
    if stop is None:
        return None
    sl = stop - sign * SL_BUFFER_ATR * atr + (0 if buy else ask - bid)
    return round(sl, 2)


def pullback_state(direction: str, sl: float, bid: float, ask: float) -> str:
    """'enter', 'wait' for a better price, or 'cancel' once the SL is passed."""
    dist = ask - sl if direction == "BUY" else sl - bid
    if dist <= 0:
        return "cancel"
    return "enter" if round(dist, 2) <= SL_MAX_USD else "wait"


def swing_trade_params(base: CapitalOutput, direction: str, candles, atr: float,
                       bid: float, ask: float, balance: float,
                       risk_pct: float) -> Optional[CapitalOutput]:
    """Rebuild SL/TP/lot from the live quote. None means: do not trade now."""
    stop_loss = swing_stop(direction, candles, atr, bid, ask)
    if stop_loss is None or pullback_state(direction, stop_loss, bid, ask) != "enter":
        return None
    sign = 1 if direction == "BUY" else -1
    entry = ask if direction == "BUY" else bid
    # a very near swing is widened to the minimum; TP is 2x the SL
    risk = round(max((entry - stop_loss) * sign, SL_MIN_USD), 2)
    reward = round(risk * TP_RR, 2)
    sl = round(entry - sign * risk, 2)
    tp = round(entry + sign * reward, 2)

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
