class ExecutionAgent:
    def __init__(self):
        self.filled_order_ids = set()
        self.fill_count = 0

    def execute(self, order, account, asset):
        if order.order_id in self.filled_order_ids:
            raise RuntimeError("duplicate fill invariant violated")
        # Simple liquidity-aware adverse slippage; lower liquidity => higher cost.
        slippage = 0.0005 + (1.0 - asset.liquidity) * 0.003
        fill_price = order.reference_price * (1 + slippage if order.side == "BUY" else 1 - slippage)
        notional = order.quantity * fill_price
        if order.side == "BUY":
            if notional > account.cash + 1e-8:
                raise RuntimeError("execution cash invariant violated")
            account.cash -= notional
            account.positions[order.symbol] = account.positions.get(order.symbol, 0.0) + order.quantity
        else:
            held = account.positions.get(order.symbol, 0.0)
            if order.quantity > held + 1e-9:
                raise RuntimeError("execution position invariant violated")
            account.cash += notional
            remaining = held - order.quantity
            if remaining <= 1e-9:
                account.positions.pop(order.symbol, None)
            else:
                account.positions[order.symbol] = remaining
        if account.cash < -1e-7:
            raise RuntimeError("negative cash invariant violated")
        account.cash = max(0.0, account.cash)
        self.filled_order_ids.add(order.order_id)
        self.fill_count += 1
        return {"order_id": order.order_id, "symbol": order.symbol, "side": order.side,
                "quantity": order.quantity, "fill_price": fill_price, "notional": notional}
