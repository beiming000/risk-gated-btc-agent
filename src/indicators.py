from __future__ import annotations

from src.market_data import Candle


def sma(values: list[float], period: int) -> float:
    if len(values) < period:
        raise ValueError(f"Need at least {period} values for SMA")
    return sum(values[-period:]) / period


def rsi(values: list[float], period: int = 14) -> float:
    if len(values) <= period:
        raise ValueError(f"Need more than {period} values for RSI")

    gains = 0.0
    losses = 0.0
    window = values[-period - 1 :]
    for previous, current in zip(window, window[1:]):
        change = current - previous
        if change >= 0:
            gains += change
        else:
            losses -= change

    if losses == 0:
        return 100.0
    relative_strength = gains / losses
    return 100 - (100 / (1 + relative_strength))


def atr(candles: list[Candle], period: int = 14) -> float:
    if len(candles) <= period:
        raise ValueError(f"Need more than {period} candles for ATR")

    true_ranges: list[float] = []
    window = candles[-period - 1 :]
    for previous, current in zip(window, window[1:]):
        true_range = max(
            current.high - current.low,
            abs(current.high - previous.close),
            abs(current.low - previous.close),
        )
        true_ranges.append(true_range)
    return sum(true_ranges) / len(true_ranges)
