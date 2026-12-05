from .config import CASH_RESERVE, MAX_ASSET_WEIGHT, MAX_SECTOR_WEIGHT, MIN_LIQUIDITY, MIN_ORDER_VALUE
from .models import ComplianceDecision

class ComplianceAgent:
    def validate(self, order, account, assets, prices, seen_order_ids):
        if order.order_id in seen_order_ids:
            return ComplianceDecision(False, "duplicate_order_id")
        if order.account_id != account.account_id:
            return ComplianceDecision(False, "account_mismatch")
        if order.symbol not in assets or order.symbol == "CASH":
            return ComplianceDecision(False, "unknown_or_nontradable_asset")
        if order.side not in {"BUY", "SELL"} or order.quantity <= 0 or order.reference_price <= 0:
            return ComplianceDecision(False, "invalid_order_fields")
        asset = assets[order.symbol]
        if asset.risk_tier > account.risk_ceiling:
            return ComplianceDecision(False, "unsuitable_asset_risk_tier")
        if asset.liquidity < MIN_LIQUIDITY:
            return ComplianceDecision(False, "liquidity_below_floor")
        notional = order.quantity * order.reference_price
        if notional < MIN_ORDER_VALUE:
            return ComplianceDecision(False, "below_minimum_order_value")
        held = account.positions.get(order.symbol, 0.0)
        if order.side == "SELL" and order.quantity > held + 1e-9:
            return ComplianceDecision(False, "insufficient_position")
        if order.side == "BUY":
            if notional > account.cash + 1e-8:
                return ComplianceDecision(False, "insufficient_cash")
            post_value = account.value(prices)
            post_asset = (held * prices[order.symbol] + notional) / max(post_value, 1e-9)
            if post_asset > MAX_ASSET_WEIGHT + 0.03:
                return ComplianceDecision(False, "asset_concentration_limit")
            sector_value = sum(q * prices[s] for s, q in account.positions.items()
                               if assets[s].sector == asset.sector)
            if (sector_value + notional) / max(post_value, 1e-9) > MAX_SECTOR_WEIGHT + 0.03:
                return ComplianceDecision(False, "sector_concentration_limit")
            if (account.cash - notional) / max(post_value, 1e-9) < CASH_RESERVE - 0.03:
                return ComplianceDecision(False, "cash_reserve_breach")
        return ComplianceDecision(True, "approved")
