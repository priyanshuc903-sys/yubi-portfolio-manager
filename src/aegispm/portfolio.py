from .config import CASH_RESERVE, MAX_ASSET_WEIGHT, MAX_SECTOR_WEIGHT, MAX_TURNOVER
from .models import Account

class PortfolioAgent:
    """Transparent score-based constructor with deterministic constraint projection."""
    def target_weights(self, account: Account, assets: dict, current_prices: dict) -> dict[str, float]:
        eligible = [a for a in assets.values()
                    if a.symbol != "CASH" and a.risk_tier <= account.risk_ceiling]
        scores = {}
        for a in eligible:
            # Positive-return/variance score; floor prevents division instability.
            scores[a.symbol] = max(a.expected_return, 0.001) / max(a.volatility ** 2, 1e-6)
        total = sum(scores.values())
        investable = 1.0 - CASH_RESERVE
        weights = {s: investable * v / total for s, v in scores.items()} if total else {}
        # Iterative cap-and-redistribute projection, respecting sector and asset limits.
        for _ in range(20):
            changed = False
            for s in list(weights):
                if weights[s] > MAX_ASSET_WEIGHT:
                    excess = weights[s] - MAX_ASSET_WEIGHT
                    weights[s] = MAX_ASSET_WEIGHT
                    receivers = [x for x in weights if x != s and weights[x] < MAX_ASSET_WEIGHT]
                    denom = sum(weights[x] for x in receivers)
                    for x in receivers:
                        weights[x] += excess * (weights[x] / denom) if denom else 0
                    changed = True
            for sector in {assets[s].sector for s in weights}:
                members = [s for s in weights if assets[s].sector == sector]
                sector_total = sum(weights[s] for s in members)
                if sector_total > MAX_SECTOR_WEIGHT:
                    scale = MAX_SECTOR_WEIGHT / sector_total
                    for s in members:
                        weights[s] *= scale
                    changed = True
            if not changed:
                break
        # Normalize only downward; leftover remains as cash, never violates reserve.
        total = sum(weights.values())
        if total > investable:
            weights = {s: w * investable / total for s, w in weights.items()}
        weights["CASH"] = 1.0 - sum(weights.values())
        # Bound one-way turnover by blending target and current weights.
        value = account.value(current_prices)
        current = {s: account.positions.get(s, 0.0) * current_prices[s] / value
                   for s in account.positions} if value > 0 else {}
        turnover = sum(abs(weights.get(s, 0.0) - current.get(s, 0.0))
                       for s in set(weights) | set(current)) / 2.0
        if turnover > MAX_TURNOVER:
            alpha = MAX_TURNOVER / turnover
            weights = {s: current.get(s, 0.0) + alpha *
                       (weights.get(s, 0.0) - current.get(s, 0.0))
                       for s in set(weights) | set(current)}
            weights["CASH"] = max(0.0, 1.0 - sum(w for s, w in weights.items() if s != "CASH"))
        return weights

    def create_orders(self, account: Account, targets: dict, prices: dict, day: int):
        value = account.value(prices)
        orders = []
        for symbol in sorted(set(account.positions) | set(targets)):
            if symbol == "CASH":
                continue
            current_value = account.positions.get(symbol, 0.0) * prices[symbol]
            target_value = value * targets.get(symbol, 0.0)
            delta = target_value - current_value
            if abs(delta) < 1.0:
                continue
            side = "BUY" if delta > 0 else "SELL"
            orders.append((symbol, side, abs(delta) / prices[symbol],
                           prices[symbol], f"{account.account_id}-{day}-{symbol}-{side}"))
        return orders
