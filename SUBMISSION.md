# Problem 5 — Autonomous Portfolio Management System

**Candidate Name:** Priyanshu Chauhan  
**Institution & Roll Identifier:** VIT Bhopal | 23BSA10025  
**GitHub Repository Link:** https://github.com/priyanshuc903-sys/yubi-portfolio-manager  
**Target Commit Hash:** [ADD FROZEN 7–40 CHARACTER COMMIT SHA]

## 1. Problem Definition

The system must continuously manage 50 distinct client accounts over a simulated two-year horizon while avoiding compliance breaches and unsuitable trades. The challenge is not simply to maximize returns: every allocation and order must respect the individual client's mandate and hard portfolio constraints.

## 2. Solution Approach with Use Case

A client is onboarded with a risk profile and starting capital. The orchestrator evolves market prices daily, values the account, and invokes the portfolio agent on scheduled rebalance dates. The portfolio agent proposes target allocations. The compliance agent evaluates each proposed order before the execution agent can see it. Approved orders are simulated, account balances are updated, and decisions are written to an audit log.

The allocation heuristic scores eligible assets using positive expected return divided by variance. It is deliberately transparent and reproducible. The system trades off model sophistication for explainability and deterministic testing; the interfaces allow a constrained optimizer to replace the heuristic without weakening the compliance boundary.

## 3. User Interface

The prototype exposes a command-line interface and produces machine-readable JSON, CSV, and JSONL outputs. This supports automated evaluation and makes each account's outcome and each compliance decision inspectable. A graphical dashboard is a future extension rather than a dependency of the core engine.

## 4. System Architecture & Technical Approach

The code is separated into market data, portfolio construction, compliance, execution, orchestration, and audit modules. Accounts are independent state objects. Daily prices and returns are generated from a seeded correlated-return process. Monthly target weights are formed from asset assumptions in `data/assets.csv`, risk-profile eligibility, asset caps, sector caps, and a cash reserve. Orders are dollar-denominated intents. Execution applies liquidity-dependent slippage and updates cash and positions.

The design uses deterministic simulation inputs and explicit interfaces so a reviewer can reproduce a run and replace one agent without rewriting the others.

## 5. Invariants, Concurrency & Edge Conditions

The execution path is fail-closed: only orders with a passing compliance decision can be filled. The system rejects unknown assets, unsuitable risk tiers, insufficient cash, low-liquidity orders, duplicate order IDs, and non-positive quantities. Account cash cannot become negative. The portfolio constructor enforces a minimum cash reserve and concentration limits. Tests exercise these boundaries.

The current simulator runs accounts sequentially for deterministic replay. Account-level parallelism is a safe future optimization because each account has isolated state; shared market snapshots should be immutable and order/audit writes should be partitioned or transactional.

## 6. Empirical Benchmarks & Performance Metrics

Run `make run` to generate measured account returns, annualized volatility, maximum drawdown, execution counts, and compliance rejections in `outputs/summary.json`. **Do not treat illustrative expected returns as realized performance.** Record the actual machine, Python version, account count, session count, seed, wall-clock runtime, and test output here after running the frozen commit. No benchmark numbers are fabricated in this submission.

## 7. Trade-Off Analysis & Scalability Limits

The transparent heuristic is easier to inspect than a complex optimizer but does not guarantee a globally optimal portfolio. Synthetic data enables reproducibility but cannot establish live-market performance. Sequential orchestration is simple and deterministic; at 10× account volume, independent account workers, immutable market snapshots, batched risk calculations, and a durable event stream would reduce processing and storage bottlenecks. The compliance service must remain a synchronous pre-trade gate even if portfolio construction is parallelized.

## 8. AI Assistance Audit Log

AI development assistance: OpenAI ChatGPT (GPT-6) was used to help scaffold modules, documentation, and tests. The candidate must review and understand all generated code. A safety issue explicitly guarded against in the design is allowing the execution component to process portfolio-agent intents directly: this would permit a malformed or unsuitable intent to bypass mandate checks. The implementation therefore requires a passing compliance decision before `ExecutionAgent.execute()` is called, and tests verify that rejected orders do not execute. The candidate should add any further AI-generated defects actually found during local review, with the failing case and corrective change.
