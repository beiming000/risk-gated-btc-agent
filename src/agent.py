from __future__ import annotations

from dataclasses import dataclass

from src.indicators import atr, rsi, sma
from src.market_data import Candle


@dataclass(frozen=True)
class AgentDecision:
    timestamp: str
    symbol: str
    action: str
    confidence: float
    risk_score: int
    regime: str
    thesis: str
    reason: str
    close: float
    sma_fast: float
    sma_slow: float
    rsi_14: float
    atr_pct: float


class RiskGatedBtcAgent:
    def __init__(self, symbol: str = "BTCUSDT") -> None:
        self.symbol = symbol
        self.thesis = (
            "Trade only when trend, momentum, and volatility agree; otherwise stay flat. "
            "The risk gate is allowed to veto every signal."
        )

    def decide(self, candles: list[Candle]) -> AgentDecision:
        if len(candles) < 50:
            raise ValueError("Need at least 50 candles before making an agent decision")

        closes = [candle.close for candle in candles]
        last = candles[-1]
        fast = sma(closes, 12)
        slow = sma(closes, 36)
        momentum = rsi(closes, 14)
        average_true_range = atr(candles, 14)
        atr_pct = average_true_range / last.close

        trend_gap = (fast - slow) / slow
        risk_score = self._risk_score(momentum, atr_pct, abs(trend_gap))
        regime = self._regime(trend_gap, momentum, atr_pct)

        if risk_score >= 70:
            action = "flat"
            confidence = 0.77
            reason = "Risk gate vetoed trading because volatility or momentum is abnormal."
        elif trend_gap > 0.0018 and 45 <= momentum <= 76:
            action = "long"
            confidence = min(0.92, 0.58 + abs(trend_gap) * 80 + (70 - risk_score) / 250)
            reason = "Fast SMA is above slow SMA and RSI confirms upward momentum."
        elif trend_gap < -0.0018 and 24 <= momentum <= 58:
            action = "short"
            confidence = min(0.92, 0.58 + abs(trend_gap) * 80 + (70 - risk_score) / 250)
            reason = "Fast SMA is below slow SMA and RSI confirms downward momentum."
        else:
            action = "flat"
            confidence = 0.61
            reason = "Signals are mixed or too weak, so the agent preserves capital."

        return AgentDecision(
            timestamp=last.iso_time,
            symbol=self.symbol,
            action=action,
            confidence=round(confidence, 4),
            risk_score=risk_score,
            regime=regime,
            thesis=self.thesis,
            reason=reason,
            close=round(last.close, 2),
            sma_fast=round(fast, 2),
            sma_slow=round(slow, 2),
            rsi_14=round(momentum, 2),
            atr_pct=round(atr_pct, 6),
        )

    def _risk_score(self, momentum: float, atr_pct: float, trend_strength: float) -> int:
        score = 20
        if atr_pct > 0.012:
            score += 20
        if atr_pct > 0.02:
            score += 25
        if momentum > 78 or momentum < 22:
            score += 25
        if trend_strength < 0.0008:
            score += 12
        return min(score, 100)

    def _regime(self, trend_gap: float, momentum: float, atr_pct: float) -> str:
        if atr_pct > 0.02:
            return "volatile"
        if trend_gap > 0.0018 and momentum >= 45:
            return "trend_up"
        if trend_gap < -0.0018 and momentum <= 58:
            return "trend_down"
        return "range_or_unclear"
