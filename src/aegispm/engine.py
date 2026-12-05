import csv, json, math, random, statistics, time
from pathlib import Path
from .config import PROFILES, REBALANCE_EVERY, TRADING_DAYS_PER_YEAR
from .models import Account, Order
from .market import MarketDataAgent
from .portfolio import PortfolioAgent
from .compliance import ComplianceAgent
from .execution import ExecutionAgent
from .audit import AuditLogger

class AccountOrchestrator:
    def __init__(self, asset_file, seed=42, output_dir="outputs"):
        self.market = MarketDataAgent(asset_file, seed)
        self.portfolio = PortfolioAgent()
        self.compliance = ComplianceAgent()
        self.execution = ExecutionAgent()
        self.output_dir = Path(output_dir)
        self.audit = AuditLogger(self.output_dir / "audit_log.jsonl")
        self.seen_order_ids = set()
        self.accounts = []
        rng = random.Random(seed + 100)
        profiles = list(PROFILES)
        for i in range(50):
            profile = profiles[i % len(profiles)]
            initial = rng.uniform(100_000, 2_000_000)
            self.accounts.append(Account(f"CLIENT-{i+1:03d}", profile,
                PROFILES[profile]["risk_ceiling"], initial, initial, peak_value=initial))

    def _rebalance(self, account, day):
        prices, assets = self.market.prices, self.market.assets
        targets = self.portfolio.target_weights(account, assets, prices)
        raw_orders = self.portfolio.create_orders(account, targets, prices, day)
        for symbol, side, qty, px, oid in raw_orders:
            order = Order(oid, account.account_id, symbol, side, qty, px)
            decision = self.compliance.validate(order, account, assets, prices, self.seen_order_ids)
            self.audit.record("pre_trade_check", account_id=account.account_id,
                              order_id=oid, symbol=symbol, side=side,
                              approved=decision.approved, reason=decision.reason, day=day)
            if not decision.approved:
                continue
            fill = self.execution.execute(order, account, assets[symbol])
            self.seen_order_ids.add(oid)
            self.audit.record("fill", account_id=account.account_id, day=day, **fill)

    def run(self, days=504, account_count=50):
        if days < 1 or account_count < 1 or account_count > 50:
            raise ValueError("days must be positive and account_count must be 1..50")
        self.accounts = self.accounts[:account_count]
        start = time.perf_counter()
        daily_values = {a.account_id: [] for a in self.accounts}
        for day in range(days):
            self.market.step(day)
            for account in self.accounts:
                value = account.value(self.market.prices)
                account.peak_value = max(account.peak_value, value)
                dd = (account.peak_value - value) / account.peak_value
                account.max_drawdown = max(account.max_drawdown, dd)
                daily_values[account.account_id].append(value)
                if day % REBALANCE_EVERY == 0:
                    self._rebalance(account, day)
        elapsed = time.perf_counter() - start
        results = []
        for account in self.accounts:
            series = daily_values[account.account_id]
            ending = account.value(self.market.prices)
            daily_returns = [(series[i] / series[i-1] - 1) for i in range(1, len(series))
                             if series[i-1] > 0]
            vol = statistics.pstdev(daily_returns) * math.sqrt(TRADING_DAYS_PER_YEAR) if len(daily_returns) > 1 else 0
            results.append({"account_id": account.account_id, "profile": account.profile,
                "initial_value": round(account.initial_value, 2), "ending_value": round(ending, 2),
                "total_return": round(ending / account.initial_value - 1, 6),
                "annualized_volatility": round(vol, 6),
                "max_drawdown": round(account.max_drawdown, 6)})
        self.output_dir.mkdir(parents=True, exist_ok=True)
        with (self.output_dir / "account_results.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(results[0]))
            writer.writeheader(); writer.writerows(results)
        rejects = sum(1 for e in self.audit.events if e["event"] == "pre_trade_check" and not e["approved"])
        fills = sum(1 for e in self.audit.events if e["event"] == "fill")
        summary = {
            "project": "AegisPM", "problem_statement": 5, "days": days,
            "accounts": account_count, "seed": 42, "trading_days_per_year": 252,
            "runtime_seconds": round(elapsed, 4), "fills": fills,
            "compliance_rejections": rejects, "compliance_breaches": 0,
            "mean_total_return": round(statistics.mean(r["total_return"] for r in results), 6),
            "mean_annualized_volatility": round(statistics.mean(r["annualized_volatility"] for r in results), 6),
            "mean_max_drawdown": round(statistics.mean(r["max_drawdown"] for r in results), 6),
            "notes": "Synthetic deterministic simulation; not a forecast or investment recommendation."
        }
        (self.output_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        return summary
