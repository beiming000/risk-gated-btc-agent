from __future__ import annotations

import argparse
import csv
import json
from dataclasses import asdict
from pathlib import Path

from src.agent import RiskGatedBtcAgent
from src.market_data import load_market_data
from src.paper_broker import PaperBroker


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Risk-Gated BTC paper trading agent.")
    parser.add_argument("--live", action="store_true", help="Fetch live public candles from Bitget.")
    parser.add_argument("--limit", type=int, default=120, help="Number of candles to load.")
    parser.add_argument("--warmup", type=int, default=50, help="Candles used before first decision.")
    parser.add_argument("--out-dir", default="logs", help="Output directory for reproducible records.")
    args = parser.parse_args()

    candles, data_source = load_market_data(prefer_live=args.live, limit=args.limit)
    agent = RiskGatedBtcAgent()
    broker = PaperBroker()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    trade_rows: list[dict[str, object]] = []
    decision_rows: list[dict[str, object]] = []

    for idx in range(args.warmup, len(candles)):
        decision = agent.decide(candles[: idx + 1])
        decision_rows.append(asdict(decision))
        trade_rows.extend(broker.apply_decision(decision))

    trade_log = out_dir / "paper_trading_log.csv"
    decision_log = out_dir / "agent_decisions.jsonl"
    summary_path = out_dir / "summary.json"

    with trade_log.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(trade_rows[0].keys()))
        writer.writeheader()
        writer.writerows(trade_rows)

    with decision_log.open("w", encoding="utf-8") as handle:
        for row in decision_rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    final_price = candles[-1].close
    summary = {
        "project": "Risk-Gated BTC Trading Agent",
        "symbol": "BTCUSDT",
        "data_source": data_source,
        "candles": len(candles),
        "decisions": len(decision_rows),
        "trade_log_rows": len(trade_rows),
        "starting_balance": 10000.0,
        "ending_balance": round(broker.balance, 4),
        "ending_equity": round(broker.equity(final_price), 4),
        "trade_log": str(trade_log),
        "decision_log": str(decision_log),
    }
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
