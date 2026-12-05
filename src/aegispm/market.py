import csv
import math
import random
from pathlib import Path
from .models import Asset

class MarketDataAgent:
    def __init__(self, asset_file: str | Path, seed: int = 42):
        self.rng = random.Random(seed)
        with open(asset_file, newline="", encoding="utf-8") as f:
            rows = csv.DictReader(f)
            self.assets = {
                r["symbol"]: Asset(r["symbol"], r["name"], r["sector"],
                    float(r["expected_return"]), float(r["volatility"]),
                    int(r["risk_tier"]), float(r["liquidity"]))
                for r in rows
            }
        self.prices = {s: 100.0 for s in self.assets}
        self.last_returns = {s: 0.0 for s in self.assets}

    def step(self, day: int) -> dict[str, float]:
        # A shared market factor creates non-zero cross-asset correlation.
        factor = self.rng.gauss(0.0, 0.008)
        for symbol, asset in self.assets.items():
            annual_mu = asset.expected_return
            daily_mu = annual_mu / 252.0
            idio = self.rng.gauss(0.0, asset.volatility / math.sqrt(252.0))
            shock = 0.55 * factor + 0.835 * idio
            ret = max(-0.95, daily_mu + shock)
            self.prices[symbol] *= (1.0 + ret)
            self.last_returns[symbol] = ret
        return dict(self.prices)
