# AegisPM — Autonomous Portfolio Management System

**Yubi Engineering Campus Challenge · Problem 5**

AegisPM is a deterministic, multi-agent portfolio-management simulator that manages 50 distinct client accounts over a configurable two-year trading horizon. Its defining design choice is that **compliance is an execution boundary, not a reporting step**: every proposed order must pass suitability, concentration, cash, liquidity, and order-integrity checks before it can reach the simulated execution venue.

## What makes this project distinctive

- **Multi-agent separation of duties:** market-data, portfolio-construction, compliance, execution, account-orchestration, and audit/analytics components have narrow interfaces.
- **Pre-trade safety gate:** rejected orders never reach execution; compliance rules are deterministic and independently unit-tested.
- **Client suitability:** each account has a risk profile and a permitted asset-risk ceiling.
- **Portfolio controls:** cash reserve, per-asset cap, sector cap, liquidity floor, and turnover limit.
- **Deterministic replay:** fixed random seed, explicit assumptions, and machine-readable output make runs reproducible.
- **Audit trail:** every rebalance decision and every rejected order is recorded with a reason.
- **Adversarial tests:** invalid symbols, duplicate order IDs, negative cash, unsuitable assets, concentration breaches, and illiquid orders.

This is an educational simulation, not investment advice or a production trading system.

## Quick start

Requires Python 3.12.8.

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -e .
python -m aegispm.cli --days 504 --accounts 50
```

**One-command execution:** `make run` (sets `PYTHONPATH=src`)  
**Automated tests:** `make test`  
**Docker:** `docker build -t aegispm . && docker run --rm -v "$PWD/outputs:/app/outputs" aegispm`

The run writes `outputs/summary.json`, `outputs/account_results.csv`, and `outputs/audit_log.jsonl`. No external API keys or network access are required. A standard 504-session run should complete comfortably within the three-minute limit on a typical laptop; measure on the evaluation machine for the authoritative result.

## Architecture

```text
Synthetic Market Feed
        |
        v
MarketDataAgent ---- daily returns / reference data
        |
        v
AccountOrchestrator (50 independent client mandates)
        |
        +--> PortfolioAgent --> target weights / rebalance intent
        |                           |
        |                           v
        |                    ComplianceAgent
        |                     | pass / reject
        |                     v
        +---------------- ExecutionAgent --> fills --> Account Ledger
                                                |
                                                v
                                      Audit + Performance Report
```

### Agent responsibilities

| Component | Responsibility |
|---|---|
| `MarketDataAgent` | Creates deterministic correlated market returns and evolves prices. |
| `PortfolioAgent` | Converts asset assumptions and mandate risk limits into target weights. |
| `ComplianceAgent` | Validates each order against suitability and account-level hard constraints. |
| `ExecutionAgent` | Simulates fills with liquidity-aware slippage and prevents duplicate fills. |
| `AccountOrchestrator` | Runs the daily lifecycle and schedules monthly rebalances. |
| `AuditLogger` | Appends structured, timestamped decisions and invariant outcomes. |

## Model and assumptions

- 252 trading sessions per year; default horizon is 504 sessions.
- Asset return assumptions and risk tiers are illustrative and live in `data/assets.csv`.
- Correlated daily returns are generated with a fixed seed; this is a simulator, not a historical backtest.
- Target allocations use a transparent positive-return / variance score, then enforce mandate eligibility, per-asset and sector caps, and a minimum cash allocation.
- Monthly rebalancing is subject to a 20% one-way turnover budget.
- Execution uses a simple liquidity-based slippage model. Taxes, fees, corporate actions, market impact calibration, and real-world settlement are outside this prototype.

## Invariants

1. No order executes unless it passes the compliance gate.
2. An account's cash balance may never become negative.
3. No duplicate order ID can be filled.
4. A client cannot hold an asset above their suitability risk tier.
5. Post-trade asset and sector weights remain within configured caps.
6. The portfolio retains the mandated cash reserve.
7. Invalid, unknown, or non-positive orders are rejected with an auditable reason.

Run `make test` to verify the invariants. The tests are deterministic and use Python's standard `unittest` framework.

## Outputs

- `summary.json`: run configuration, aggregate performance, risk, and compliance counters.
- `account_results.csv`: ending value, return, volatility, drawdown, and profile by account.
- `audit_log.jsonl`: event-by-event audit trail, including order decisions.

## Reproducibility

The runtime is pinned to Python `3.12.8` in Docker. The project has no third-party runtime dependencies. The project metadata pins the build backend. For a frozen submission, commit the complete repository and record the exact commit SHA in `SUBMISSION.md`.

## Extension roadmap

1. Replace synthetic returns with versioned, point-in-time market data.
2. Replace the transparent heuristic with constrained mean-variance / risk-parity optimization and robust covariance estimation.
3. Add event sourcing, durable transactional storage, and idempotent order submission.
4. Add multi-period liquidity/market-impact models and settlement-aware cash.
5. Run walk-forward, stress, and out-of-sample calibration suites before any production use.
