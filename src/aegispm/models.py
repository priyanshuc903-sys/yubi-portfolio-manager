from dataclasses import dataclass, field
from typing import Dict

@dataclass(frozen=True)
class Asset:
    symbol: str
    name: str
    sector: str
    expected_return: float
    volatility: float
    risk_tier: int
    liquidity: float

@dataclass
class Account:
    account_id: str
    profile: str
    risk_ceiling: int
    initial_value: float
    cash: float
    positions: Dict[str, float] = field(default_factory=dict)
    peak_value: float = 0.0
    max_drawdown: float = 0.0

    def value(self, prices: dict[str, float]) -> float:
        return self.cash + sum(qty * prices[s] for s, qty in self.positions.items())

@dataclass(frozen=True)
class Order:
    order_id: str
    account_id: str
    symbol: str
    side: str
    quantity: float
    reference_price: float
    reason: str = "scheduled_rebalance"

@dataclass(frozen=True)
class ComplianceDecision:
    approved: bool
    reason: str
