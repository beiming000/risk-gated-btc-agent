from __future__ import annotations

from dataclasses import dataclass
import json
import math
import time
from typing import Iterable
from urllib.parse import urlencode
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class Candle:
    timestamp_ms: int
    open: float
    high: float
    low: float
    close: float
    volume: float

    @property
    def iso_time(self) -> str:
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(self.timestamp_ms / 1000))


def fetch_bitget_spot_candles(
    symbol: str = "BTCUSDT",
    granularity: str = "15min",
    limit: int = 120,
    timeout: int = 8,
) -> list[Candle]:
    params = urlencode({"symbol": symbol, "granularity": granularity, "limit": limit})
    url = f"https://api.bitget.com/api/v2/spot/market/candles?{params}"
    request = Request(url, headers={"User-Agent": "risk-gated-btc-agent/0.1"})

    with urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))

    if payload.get("code") != "00000":
        raise RuntimeError(f"Bitget API returned {payload.get('code')}: {payload.get('msg')}")

    candles = [_parse_bitget_candle(row) for row in payload.get("data", [])]
    candles = sorted(candles, key=lambda item: item.timestamp_ms)
    if len(candles) < 50:
        raise RuntimeError(f"Not enough candles returned: {len(candles)}")
    return candles


def sample_candles(limit: int = 120) -> list[Candle]:
    """Deterministic fallback data: range -> uptrend -> volatility spike -> downtrend."""
    now = int(time.time() // 900 * 900 * 1000)
    start = now - limit * 15 * 60 * 1000
    price = 64250.0
    rows: list[Candle] = []

    for i in range(limit):
        if i < 30:
            drift = math.sin(i / 3.0) * 18
        elif i < 72:
            drift = 54 + math.sin(i / 4.0) * 22
        elif i < 92:
            drift = math.sin(i) * 155
        else:
            drift = -68 + math.sin(i / 3.0) * 28

        open_price = price
        close = max(1000.0, open_price + drift)
        high = max(open_price, close) + 45 + abs(math.sin(i)) * 30
        low = min(open_price, close) - 45 - abs(math.cos(i)) * 30
        volume = 85 + abs(math.sin(i / 5.0)) * 45
        rows.append(
            Candle(
                timestamp_ms=start + i * 15 * 60 * 1000,
                open=round(open_price, 2),
                high=round(high, 2),
                low=round(low, 2),
                close=round(close, 2),
                volume=round(volume, 4),
            )
        )
        price = close

    return rows


def load_market_data(prefer_live: bool, limit: int) -> tuple[list[Candle], str]:
    if prefer_live:
        try:
            return fetch_bitget_spot_candles(limit=limit), "bitget_public_spot_candles"
        except Exception as exc:
            print(f"[market-data] live fetch failed, using deterministic sample: {exc}")
    return sample_candles(limit=limit), "deterministic_sample_candles"


def _parse_bitget_candle(row: Iterable[str]) -> Candle:
    values = list(row)
    return Candle(
        timestamp_ms=int(values[0]),
        open=float(values[1]),
        high=float(values[2]),
        low=float(values[3]),
        close=float(values[4]),
        volume=float(values[5]) if len(values) > 5 else 0.0,
    )
