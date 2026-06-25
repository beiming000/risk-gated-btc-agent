from __future__ import annotations

from dataclasses import dataclass

from src.agent import AgentDecision


@dataclass
class Position:
    side: str
    quantity: float
    entry_price: float


class PaperBroker:
    def __init__(self, starting_balance: float = 10_000.0, notional_fraction: float = 0.25) -> None:
        self.balance = starting_balance
        self.notional_fraction = notional_fraction
        self.position: Position | None = None

    def apply_decision(self, decision: AgentDecision) -> list[dict[str, object]]:
        rows: list[dict[str, object]] = []
        price = decision.close

        if decision.action == "flat":
            if self.position is not None:
                rows.append(self._close_position(decision, price, "risk_exit_or_flat_signal"))
            else:
                rows.append(self._record(decision, "flat", 0.0, 0.0, "no_position"))
            return rows

        if self.position is not None and self.position.side != decision.action:
            rows.append(self._close_position(decision, price, "reverse_signal"))

        if self.position is None:
            quantity = round((self.balance * self.notional_fraction) / price, 6)
            self.position = Position(decision.action, quantity, price)
            rows.append(self._record(decision, f"open_{decision.action}", quantity, 0.0, "new_position"))
        else:
            rows.append(self._record(decision, f"hold_{self.position.side}", self.position.quantity, 0.0, "hold"))

        return rows

    def equity(self, mark_price: float) -> float:
        if self.position is None:
            return self.balance
        pnl = self._unrealized_pnl(mark_price)
        return self.balance + pnl

    def _close_position(self, decision: AgentDecision, price: float, note: str) -> dict[str, object]:
        if self.position is None:
            return self._record(decision, "flat", 0.0, 0.0, "no_position")

        pnl = self._unrealized_pnl(price)
        quantity = self.position.quantity
        side = self.position.side
        self.balance += pnl
        self.position = None
        return self._record(decision, f"close_{side}", quantity, pnl, note)

    def _unrealized_pnl(self, mark_price: float) -> float:
        if self.position is None:
            return 0.0
        direction = 1 if self.position.side == "long" else -1
        return (mark_price - self.position.entry_price) * self.position.quantity * direction

    def _record(
        self,
        decision: AgentDecision,
        direction: str,
        quantity: float,
        balance_change: float,
        note: str,
    ) -> dict[str, object]:
        return {
            "timestamp": decision.timestamp,
            "symbol": decision.symbol,
            "direction": direction,
            "price": round(decision.close, 2),
            "quantity": quantity,
            "balance_change": round(balance_change, 4),
            "balance_after": round(self.balance, 4),
            "equity": round(self.equity(decision.close), 4),
            "risk_score": decision.risk_score,
            "confidence": decision.confidence,
            "regime": decision.regime,
            "note": note,
            "reason": decision.reason,
        }
