# Submission Package Draft

## Track

Track 1: Trading Agent

## Project Name

Risk-Gated BTC Trading Agent

## Short Description

An autonomous BTCUSDT paper trading Agent that reads market candles, classifies the regime, applies a risk gate, and decides whether to go long, short, or stay flat. Every decision produces an auditable trading record.

## Four-Part Project Description

### 1. Problem

Most trading bots focus on entry signals, but autonomous trading Agents also need to know when not to trade. In crypto markets, false confidence during high-volatility or mixed-signal regimes can be more dangerous than missing a trade.

### 2. Core Thesis

The Agent should trade only when trend, momentum, and volatility agree. A risk gate must be able to veto every trading signal. `flat` is treated as a first-class decision, not as a missing output.

### 3. Agent Flow

1. Load BTCUSDT candles from Bitget public market data or deterministic fallback data.
2. Calculate SMA fast/slow, RSI, ATR percentage, trend gap, and regime.
3. Score risk from volatility, momentum extremes, and weak trend structure.
4. Decide `long`, `short`, or `flat`.
5. Execute in a paper broker and write `paper_trading_log.csv`.

### 4. AI Trading Takeaway

The useful part of an AI trading Agent is not only generating signals. It is creating a transparent decision process that can explain why it traded, why it stayed flat, and what risk conditions would stop it from acting.

## Verifiable Usage Record

Run:

```bash
python run_demo.py
```

Generated files:

- `logs/paper_trading_log.csv`
- `logs/agent_decisions.jsonl`
- `logs/summary.json`

Committed example files:

- `examples/paper_trading_log.csv`
- `examples/agent_decisions.jsonl`
- `examples/summary.json`

## Demo Video Script Under 3 Minutes

1. Show the README and explain the thesis: risk gate before trading.
2. Run `python run_demo.py`.
3. Open `logs/summary.json` and show decisions/trade rows.
4. Open `logs/paper_trading_log.csv` and point out timestamp, symbol, direction, price, quantity, and balance change.
5. Open `logs/agent_decisions.jsonl` and show rationale, confidence, risk score, and regime.
6. Explain the Agent Hub extension path: replace public data/paper broker with Agent Hub MCP tools for market perception and explicit-confirmation execution.

## Social Post Draft

I am joining the Bitget AI Base Camp Hackathon S1 with a Track 1 Trading Agent: Risk-Gated BTC Trading Agent.

The core idea: an autonomous trading Agent should know when not to trade. This demo reads BTCUSDT market data, scores regime risk, chooses long/short/flat, and writes a reproducible paper trading log for every decision.

#BitgetHackathon @Bitget_AI

Participant handbook:
https://bitget-ai.gitbook.io/hackathon/

Agent Hub:
https://github.com/BitgetLimited/agent_hub
