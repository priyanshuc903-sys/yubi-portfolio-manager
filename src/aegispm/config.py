CASH_RESERVE = 0.05
MAX_ASSET_WEIGHT = 0.30
MAX_SECTOR_WEIGHT = 0.45
MAX_TURNOVER = 0.20
MIN_LIQUIDITY = 0.70
MIN_ORDER_VALUE = 1.00
REBALANCE_EVERY = 21
TRADING_DAYS_PER_YEAR = 252
PROFILES = {
    "conservative": {"risk_ceiling": 2, "risk_scale": 0.65},
    "balanced": {"risk_ceiling": 3, "risk_scale": 1.00},
    "growth": {"risk_ceiling": 4, "risk_scale": 1.25},
}
