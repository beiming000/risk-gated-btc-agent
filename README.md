# Risk-Gated BTC Trading Agent

赛道：Bitget AI Base Camp Hackathon S1 / Track 1 Trading Agent

一个可复现的 BTCUSDT paper trading Agent。它会读取行情、计算趋势和风险特征，先通过风险闸门，再决定 `long`、`short` 或 `flat`。重点不是让 Agent 每根 K 线都交易，而是把“不交易”也变成明确、可解释、可审计的交易决策。

## Core Thesis

Crypto trading Agents should not be judged only by how often they trade. A safer autonomous loop should first decide whether the market is tradable.

This Agent follows four rules:

1. Trade with trend only when fast/slow moving averages and RSI agree.
2. Stay flat when the market is noisy, unclear, or overextended.
3. Let the risk gate veto every signal when volatility or momentum is abnormal.
4. Produce a verifiable paper trading log for every decision.

## What It Does

- Loads BTCUSDT candles from Bitget public spot market data when `--live` is enabled.
- Falls back to deterministic sample candles if live data is unavailable.
- Calculates SMA, RSI, ATR, volatility regime, confidence, and risk score.
- Runs a paper broker with long/short/flat decisions.
- Writes two reproducible records:
  - `logs/paper_trading_log.csv`
  - `logs/agent_decisions.jsonl`

The trade log includes the fields required by the hackathon: timestamp, trading pair, direction, price, quantity, and account balance change.

## Quick Start

```bash
python run_demo.py
```

If your shell has no `python` command, use the Python executable available in your environment.

To fetch public Bitget candles:

```bash
python run_demo.py --live
```

No Bitget API key is required for the default demo because it only uses public market data and paper trading.

## Web Demo

Open `demo.html` locally, or deploy the repository with GitHub Pages from the `main` branch root. The repository root includes `index.html`, which redirects to the Chinese demo dashboard.

## Example Output

```json
{
  "project": "Risk-Gated BTC Trading Agent",
  "symbol": "BTCUSDT",
  "data_source": "deterministic_sample_candles",
  "candles": 120,
  "decisions": 70,
  "trade_log_rows": 70,
  "starting_balance": 10000.0,
  "ending_balance": 10008.2512,
  "ending_equity": 10008.2512
}
```

## Project Structure

```text
risk-gated-btc-agent/
  run_demo.py
  src/
    agent.py          # Risk-gated Agent decision logic
    indicators.py     # SMA, RSI, ATR
    market_data.py    # Bitget public candles + deterministic fallback
    paper_broker.py   # Paper execution and trade logs
  docs/
    submission_package.md
  examples/
    paper_trading_log.csv
    agent_decisions.jsonl
    summary.json
```

## Agent Loop

1. Perceive: load BTCUSDT candles.
2. Analyze: compute trend gap, RSI, ATR percentage, and market regime.
3. Gate: assign a risk score. If risk is too high, force `flat`.
4. Decide: choose `long`, `short`, or `flat` with confidence and rationale.
5. Execute: update a paper position and write the audit log.

## Agent Hub Integration Path

This MVP is intentionally safe: it uses public market data and paper trading. For a stronger hackathon version, the execution layer can be swapped to Bitget Agent Hub:

- Use Agent Hub MCP tools such as `spot_get_candles`, `spot_get_ticker`, `futures_get_funding_rate`, and `futures_get_positions` for perception.
- Keep `RiskGatedBtcAgent.decide()` as the strategy brain.
- Keep paper trading for submission evidence, or add explicit-confirmation live trading through Agent Hub after API keys are configured.

Official Agent Hub repository: https://github.com/BitgetLimited/agent_hub

## Risk Notes

This project is a hackathon demo and does not provide financial advice. The default mode is paper trading only. Do not enable real order placement without API permission scoping, position limits, explicit confirmations, and separate kill-switch controls.
