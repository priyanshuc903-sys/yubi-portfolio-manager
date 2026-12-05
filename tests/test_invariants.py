import sys, unittest, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from aegispm.models import Account, Order, Asset
from aegispm.compliance import ComplianceAgent
from aegispm.execution import ExecutionAgent
from aegispm.market import MarketDataAgent
from aegispm.portfolio import PortfolioAgent

ASSETS = {
    "BOND": Asset("BOND","Bond","Fixed Income",.05,.05,1,.99),
    "SMALL": Asset("SMALL","Small cap","Equity",.12,.3,4,.5),
}
class InvariantTests(unittest.TestCase):
    def setUp(self):
        self.agent = ComplianceAgent()
        self.account = Account("A1","conservative",2,10000,10000)
        self.prices = {"BOND":100.0,"SMALL":100.0}
        self.seen = set()

    def order(self, **kw):
        base = dict(order_id="O1",account_id="A1",symbol="BOND",side="BUY",
                    quantity=10,reference_price=100)
        base.update(kw)
        return Order(**base)

    def test_valid_order_passes(self):
        self.assertTrue(self.agent.validate(self.order(),self.account,ASSETS,self.prices,self.seen).approved)

    def test_unsuitable_asset_rejected(self):
        d = self.agent.validate(self.order(symbol="SMALL"),self.account,ASSETS,self.prices,self.seen)
        self.assertFalse(d.approved); self.assertEqual(d.reason,"unsuitable_asset_risk_tier")

    def test_duplicate_order_rejected(self):
        self.seen.add("O1")
        self.assertEqual(self.agent.validate(self.order(),self.account,ASSETS,self.prices,self.seen).reason,
                         "duplicate_order_id")

    def test_negative_quantity_rejected(self):
        self.assertFalse(self.agent.validate(self.order(quantity=-1),self.account,ASSETS,self.prices,self.seen).approved)

    def test_unknown_asset_rejected(self):
        self.assertFalse(self.agent.validate(self.order(symbol="NOPE"),self.account,ASSETS,self.prices,self.seen).approved)

    def test_insufficient_cash_rejected(self):
        self.assertEqual(self.agent.validate(self.order(quantity=200),self.account,ASSETS,self.prices,self.seen).reason,
                         "insufficient_cash")

    def test_execution_cannot_double_fill(self):
        ex = ExecutionAgent()
        o = self.order(quantity=2)
        ex.execute(o,self.account,ASSETS["BOND"])
        with self.assertRaises(RuntimeError):
            ex.execute(o,self.account,ASSETS["BOND"])

    def test_execution_never_creates_negative_cash(self):
        ex = ExecutionAgent()
        with self.assertRaises(RuntimeError):
            ex.execute(self.order(quantity=1000),self.account,ASSETS["BOND"])
        self.assertGreaterEqual(self.account.cash,0)

    def test_target_weights_respect_cash_reserve_and_sum(self):
        market = MarketDataAgent(Path(__file__).resolve().parents[1]/"data"/"assets.csv")
        acct = Account("B","balanced",3,10000,10000)
        weights = PortfolioAgent().target_weights(acct,market.assets,market.prices)
        self.assertAlmostEqual(sum(weights.values()),1.0,places=6)
        self.assertGreaterEqual(weights["CASH"],0.05)

if __name__ == "__main__":
    unittest.main()
