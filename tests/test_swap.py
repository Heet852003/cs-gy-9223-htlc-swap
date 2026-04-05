import unittest
from src.swap.coordinator import SwapCoordinator, deterministic_keys

class T(unittest.TestCase):
    def test_success(self):
        c = SwapCoordinator()
        a, b = deterministic_keys()
        c.seed(a, b, 10)
        out_a, out_b, h = c.open_htlcs(a, b, 10, 30, 10, b"s")
        c.redeem_on_b_then_a(a, b, out_a, out_b, b"s")
        ba = c.ledger_a.balance_by_pub()
        bb = c.ledger_b.balance_by_pub()
        self.assertGreater(ba.get(b.a.pub, 0), 0)
        self.assertGreater(bb.get(a.b.pub, 0), 0)
    def test_refund(self):
        c = SwapCoordinator()
        a, b = deterministic_keys()
        c.seed(a, b, 10)
        out_a, out_b, h = c.open_htlcs(a, b, 10, 5, 2, b"t")
        c.refunds(a, b, out_a, out_b)
        ba = c.ledger_a.balance_by_pub()
        bb = c.ledger_b.balance_by_pub()
        self.assertGreater(ba.get(a.a.pub, 0), 0)
        self.assertGreater(bb.get(b.b.pub, 0), 0)

if __name__ == "__main__":
    unittest.main()